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
#include "hal_board.h"
#include "relay.h"
#include "dinput.h"
#include "presence.h"
#include "health.h"
#include "eventbus.h"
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

static void mqtt_event_handler(void *args, esp_event_base_t base,
                               int32_t event_id, void *event_data)
{
    (void)args; (void)base; (void)event_data;
    switch ((esp_mqtt_event_id_t)event_id) {
    case MQTT_EVENT_CONNECTED:
        ESP_LOGI(TAG, "connected; publishing retained state");
        pub_retained("availability", MQTT_AVAIL_ONLINE, (int)strlen(MQTT_AVAIL_ONLINE));
        publish_state();
        break;
    case MQTT_EVENT_DISCONNECTED:
        ESP_LOGW(TAG, "disconnected; local control unaffected");
        break;
    default:
        break;   /* no MQTT_EVENT_DATA handling: we never subscribe */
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
