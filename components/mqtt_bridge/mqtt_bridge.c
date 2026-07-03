/**
 * @file mqtt_bridge.c
 * @brief Optional MQTT telemetry publisher (see header). Publish-only.
 *
 * Thin glue over ESP-IDF esp-mqtt: builds bounded/escaped payloads (mqtt_payloads)
 * and publishes RETAINED state topics on connect and on a periodic timer. Uses an
 * MQTT LWT so the broker marks the device `offline` if it drops. NO subscription,
 * NO command handling — remote control is a later, separately-gated phase.
 */
#include "mqtt_bridge.h"
#include "mqtt_payloads.h"
#include "mqtt_command.h"
#include "hal_board.h"
#include "relay.h"
#include "dinput.h"
#include "presence.h"
#include "health.h"
#include "eventbus.h"
#include "control.h"
#include "svc_version.h"

#include "mqtt_client.h"
#include "esp_timer.h"
#include "esp_app_desc.h"
#include "esp_log.h"
#include <string.h>
#include <stdio.h>

static const char *TAG = "mqtt_bridge";

#define TOPIC_MAX      (SVC_MQTT_PREFIX_MAX + 24)
#define URI_MAX        (SVC_MQTT_HOST_MAX + 24)
#define REPUBLISH_US   (10 * 1000 * 1000)   /* republish state every 10 s */

static esp_mqtt_client_handle_t s_client;
static esp_timer_handle_t       s_timer;
static svc_config_t             s_cfg;      /* snapshot (no secrets published) */
static char                     s_base[SVC_MQTT_PREFIX_MAX];
static char                     s_cmd_topic[SVC_MQTT_PREFIX_MAX + 24];

static void topic(char *out, size_t cap, const char *leaf)
{
    snprintf(out, cap, "%s/%s", s_base, leaf);
}

static void pub_retained(const char *leaf, const char *data, int len)
{
    if (s_client == NULL || len < 0) {
        return;   /* never publish truncated JSON (len == -1) */
    }
    char t[TOPIC_MAX];
    topic(t, sizeof(t), leaf);
    esp_mqtt_client_publish(s_client, t, data, len, /*qos*/ 0, /*retain*/ 1);
}

/* Build + publish the periodic state topics (all retained). */
static void publish_state(void)
{
    const esp_app_desc_t *app = esp_app_get_description();
    const board_profile_t *bp = hal_board_get_info();
    char buf[1024];
    int n;

    /* Read health ONCE so status and health agree (never publish status "ok"
       while a fault is latched). */
    health_report_t hr;
    health_get(&hr);

    n = mqtt_payload_status(buf, sizeof(buf),
            bp ? bp->board_id : "", s_cfg.device_name,
            app ? app->version : SVC_FW_VERSION,
            (uint32_t)svc_now_ms(), (int)presence_get(),
            health_status_str(hr.status), hr.fault_latched, s_cfg.provisioned);
    pub_retained("status", buf, n);

    n = mqtt_payload_io(buf, sizeof(buf),
            bp ? bp->relay_count : 0, bp ? bp->din_count : 0,
            relay_state_mask(), dinput_state_mask(),
            bp ? bp->relay_labels : NULL, bp ? bp->din_labels : NULL);
    pub_retained("io", buf, n);

    n = mqtt_payload_presence(buf, sizeof(buf), (int)presence_get());
    pub_retained("presence", buf, n);

    n = mqtt_payload_health(buf, sizeof(buf), health_status_str(hr.status),
                            hr.fault_latched, (uint32_t)eventbus_dropped_count());
    pub_retained("health", buf, n);

    n = mqtt_payload_config_public(buf, sizeof(buf), &s_cfg);
    pub_retained("config/public", buf, n);
}

static void timer_cb(void *arg)
{
    (void)arg;
    publish_state();
}

/* Publish an ACK (never retained — commands and their acks are ephemeral). */
static void pub_ack(const char *data, int len)
{
    if (s_client == NULL || len < 0) {
        return;
    }
    char t[TOPIC_MAX];
    topic(t, sizeof(t), "cmd_ack");
    esp_mqtt_client_publish(s_client, t, data, len, /*qos*/ 0, /*retain*/ 0);
}

/**
 * @brief Handle one inbound command payload from <base>/cmd.
 *
 * Parse (bounded) -> gate (mqtt_cmd_gate: all output gates for relay_set) ->
 * only if OK act via the SAME service path the Web UI uses (relay_set). Always
 * publishes a bounded ACK. Never drives GPIO/HAL directly; never partly applies.
 */
static void handle_cmd(const char *data, int data_len)
{
    char ack[256];
    mqtt_cmd_t cmd;

    if (data_len <= 0 ||
        mqtt_cmd_parse(data, (size_t)data_len, &cmd) != SVC_OK) {
        int n = mqtt_cmd_build_ack(ack, sizeof(ack), "", false, "bad json",
                                   relay_state_mask());
        pub_ack(ack, n);
        return;
    }

    const board_profile_t *bp = hal_board_get_info();
    health_report_t hr;
    health_get(&hr);
    mqtt_gate_ctx_t g = {
        .provisioned           = s_cfg.provisioned,
        .connected             = true,      /* only called from MQTT_EVENT_DATA */
        .allow_remote_control  = s_cfg.mqtt_allow_remote_control,
        .fault_latched         = hr.fault_latched,
        .control_allows_output = control_remote_output_allowed(),  /* gate #10 */
        .relay_count           = bp ? bp->relay_count : 0,
        .now_ms                = (uint64_t)svc_now_ms(),
        .command_timeout_ms    = s_cfg.mqtt_command_timeout_ms,
    };

    mqtt_gate_result_t r = mqtt_cmd_gate(&cmd, &g);
    bool ok = false;
    if (r == MQTT_GATE_OK) {
        switch (cmd.type) {
        case MQTT_CMD_TYPE_RELAY_SET:
            ok = (relay_set((uint8_t)cmd.relay, cmd.on) == SVC_OK);
            /* Gate #10 TOCTOU close-out: the control task publishes its
               failsafe lock BEFORE dropping outputs, so if it entered failsafe
               between our gate check above and the write we just made, the
               lock is guaranteed visible here. Re-check and undo an energize
               immediately instead of leaving the relay ON until the next
               control tick. */
            if (ok && cmd.on && !control_remote_output_allowed()) {
                (void)relay_set((uint8_t)cmd.relay, false);
                ok = false;
                r  = MQTT_GATE_REJ_FAILSAFE;
                ESP_LOGW(TAG, "remote relay %d energize undone: failsafe raced in",
                         cmd.relay);
                break;
            }
            ESP_LOGW(TAG, "remote relay %d -> %d (id=%s src=%s)",
                     cmd.relay, cmd.on, cmd.id, cmd.source);
            break;
        case MQTT_CMD_TYPE_CONFIG_RELOAD:
            publish_state();
            ok = true;
            break;
        case MQTT_CMD_TYPE_PING:
            ok = true;
            break;
        default:
            break;
        }
    }
    const char *err = ok ? "" : mqtt_gate_result_str(r);
    int n = mqtt_cmd_build_ack(ack, sizeof(ack), cmd.id, ok, err, relay_state_mask());
    pub_ack(ack, n);
}

static void mqtt_event_handler(void *args, esp_event_base_t base,
                               int32_t event_id, void *event_data)
{
    (void)args; (void)base; (void)event_data;
    switch ((esp_mqtt_event_id_t)event_id) {
    case MQTT_EVENT_CONNECTED:
        ESP_LOGI(TAG, "connected; publishing retained state");
        pub_retained("availability", MQTT_AVAIL_ONLINE, (int)strlen(MQTT_AVAIL_ONLINE));
        publish_state();
        /* Subscribe to the command topic ONLY (no wildcards). Commands are gated
           in handle_cmd; remote control stays off unless explicitly enabled. */
        esp_mqtt_client_subscribe(s_client, s_cmd_topic, /*qos*/ 0);
        break;
    case MQTT_EVENT_DISCONNECTED:
        ESP_LOGW(TAG, "disconnected; local control unaffected");
        break;
    case MQTT_EVENT_DATA: {
        esp_mqtt_event_handle_t e = (esp_mqtt_event_handle_t)event_data;
        /* Reject retained commands (a broker must not replay a stored command) and
           accept ONLY a single complete, non-chunked event (offset 0 and the whole
           payload in this event). Then require our exact command topic. */
        if (e->retain != 0) break;
        if (e->current_data_offset != 0 || e->data_len != e->total_data_len) break;
        if (e->topic && e->topic_len == (int)strlen(s_cmd_topic) &&
            strncmp(e->topic, s_cmd_topic, (size_t)e->topic_len) == 0) {
            handle_cmd(e->data, e->data_len);
        }
        break;
    }
    default:
        break;
    }
}

svc_err_t mqtt_bridge_start(const svc_config_t *cfg)
{
    if (cfg == NULL) {
        return SVC_ERR_OUT_OF_RANGE;
    }
    if (!cfg->mqtt_enabled || cfg->mqtt_host[0] == '\0') {
        ESP_LOGI(TAG, "MQTT disabled or no broker host; telemetry off");
        return SVC_OK;    /* inert: standalone unaffected */
    }
    /* Installer config is privileged (Project Bible): only publish once the device
       is actually provisioned. An un-provisioned unit stays silent even if a stray
       mqtt_enabled flag is present. */
    if (!cfg->provisioned || cfg->setup_password[0] == '\0') {
        ESP_LOGW(TAG, "MQTT enabled but device un-provisioned; telemetry off");
        return SVC_OK;
    }
    /* Snapshot the config at start. NOTE (Phase 1): MQTT settings are read once
       here; changing them via the Web UI requires a reboot to take effect. A live
       reload path is deferred to a later phase. */
    s_cfg = *cfg;
    strncpy(s_base, cfg->mqtt_topic_prefix, sizeof(s_base) - 1);
    s_base[sizeof(s_base) - 1] = '\0';
    topic(s_cmd_topic, sizeof(s_cmd_topic), "cmd");

    char uri[URI_MAX];
    snprintf(uri, sizeof(uri), "%s://%s:%u",
             cfg->mqtt_tls ? "mqtts" : "mqtt", cfg->mqtt_host, cfg->mqtt_port);

    char lwt[TOPIC_MAX];
    topic(lwt, sizeof(lwt), "availability");

    esp_mqtt_client_config_t mc = {0};
    mc.broker.address.uri = uri;
    mc.credentials.username = cfg->mqtt_user[0] ? cfg->mqtt_user : NULL;
    mc.credentials.authentication.password = cfg->mqtt_pass[0] ? cfg->mqtt_pass : NULL;
    mc.session.last_will.topic = lwt;
    mc.session.last_will.msg = MQTT_AVAIL_OFFLINE;
    mc.session.last_will.msg_len = (int)strlen(MQTT_AVAIL_OFFLINE);
    mc.session.last_will.qos = 0;
    mc.session.last_will.retain = 1;

    s_client = esp_mqtt_client_init(&mc);
    if (s_client == NULL) {
        ESP_LOGE(TAG, "client init failed");
        return ESP_FAIL;
    }
    esp_mqtt_client_register_event(s_client, MQTT_EVENT_ANY, mqtt_event_handler, NULL);
    if (esp_mqtt_client_start(s_client) != ESP_OK) {
        ESP_LOGE(TAG, "client start failed");
        esp_mqtt_client_destroy(s_client);
        s_client = NULL;
        return ESP_FAIL;
    }

    const esp_timer_create_args_t ta = { .callback = timer_cb, .name = "mqtt_pub" };
    if (esp_timer_create(&ta, &s_timer) == ESP_OK) {
        esp_timer_start_periodic(s_timer, REPUBLISH_US);
    }
    ESP_LOGW(TAG, "telemetry publisher started (publish-only) -> %s", uri);
    return SVC_OK;
}

void mqtt_bridge_stop(void)
{
    if (s_timer) {
        esp_timer_stop(s_timer);
        esp_timer_delete(s_timer);
        s_timer = NULL;
    }
    if (s_client) {
        esp_mqtt_client_stop(s_client);
        esp_mqtt_client_destroy(s_client);
        s_client = NULL;
    }
}
