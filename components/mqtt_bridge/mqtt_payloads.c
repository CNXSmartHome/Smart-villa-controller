/**
 * @file mqtt_payloads.c
 * @brief Pure bounded/escaped JSON builders for MQTT telemetry (see header).
 */
#include "mqtt_payloads.h"
#include "svc_json.h"
#include <string.h>
#include <stdio.h>
#include <stdarg.h>
#include <inttypes.h>

/* Longest escaped string we ever append at once: a 64-char config field can
   expand to 6x under \uXXXX escaping. One scratch buffer, reused per field. */
#define ESC_SCRATCH (64 * 6 + 1)

/* Bounded appender: saturates *pos to cap on truncation and returns false so the
   caller stops. Never computes an out-of-bounds pointer or underflowing size. */
static bool ap(char *buf, size_t cap, size_t *pos, const char *fmt, ...)
{
    if (*pos >= cap) {
        return false;
    }
    va_list a;
    va_start(a, fmt);
    int w = vsnprintf(buf + *pos, cap - *pos, fmt, a);
    va_end(a);
    if (w < 0 || (size_t)w >= cap - *pos) {
        *pos = cap;
        return false;
    }
    *pos += (size_t)w;
    return true;
}

/* Append `"<escaped value>"` (quotes included). Bounds the escape read with
   strnlen over a caller-declared max so an un-terminated field can't over-read. */
static bool ap_qstr(char *buf, size_t cap, size_t *pos, const char *val, size_t maxlen)
{
    char esc[ESC_SCRATCH];
    size_t n = val ? strnlen(val, maxlen) : 0;
    if (svc_json_escape_n(val ? val : "", n, esc, sizeof(esc)) != SVC_OK) {
        esc[0] = '\0';
    }
    return ap(buf, cap, pos, "\"%s\"", esc);
}

int mqtt_payload_status(char *buf, size_t cap,
                        const char *board_id, const char *device_name,
                        const char *fw, uint32_t uptime_ms, int presence,
                        const char *health, bool fault, bool provisioned)
{
    size_t p = 0;
    bool ok = ap(buf, cap, &p, "{\"schema\":%d,\"board_id\":", MQTT_PAYLOAD_SCHEMA);
    ok &= ap_qstr(buf, cap, &p, board_id, 32);
    ok &= ap(buf, cap, &p, ",\"device_name\":");
    ok &= ap_qstr(buf, cap, &p, device_name, 32);
    ok &= ap(buf, cap, &p, ",\"fw\":");
    ok &= ap_qstr(buf, cap, &p, fw, 32);
    ok &= ap(buf, cap, &p, ",\"uptime_ms\":%" PRIu32 ",\"presence\":%d,\"health\":",
             uptime_ms, presence);
    ok &= ap_qstr(buf, cap, &p, health, 16);
    ok &= ap(buf, cap, &p, ",\"fault\":%s,\"provisioned\":%s}",
             fault ? "true" : "false", provisioned ? "true" : "false");
    return ok ? (int)p : -1;
}

static bool ap_label_array(char *buf, size_t cap, size_t *pos, uint8_t count,
                           const char *const *labels)
{
    bool ok = ap(buf, cap, pos, "[");
    for (uint8_t i = 0; i < count && ok; ++i) {
        const char *lbl = (labels && labels[i]) ? labels[i] : "";
        ok &= ap(buf, cap, pos, i ? "," : "");
        ok &= ap_qstr(buf, cap, pos, lbl, 32);
    }
    ok &= ap(buf, cap, pos, "]");
    return ok;
}

int mqtt_payload_io(char *buf, size_t cap,
                    uint8_t relay_count, uint8_t input_count,
                    uint32_t relays, uint32_t inputs,
                    const char *const *relay_labels,
                    const char *const *input_labels)
{
    size_t p = 0;
    bool ok = ap(buf, cap, &p,
                 "{\"schema\":%d,\"relay_count\":%u,\"input_count\":%u,"
                 "\"relays\":%" PRIu32 ",\"inputs\":%" PRIu32 ",\"relay_labels\":",
                 MQTT_PAYLOAD_SCHEMA, relay_count, input_count, relays, inputs);
    ok &= ap_label_array(buf, cap, &p, relay_count, relay_labels);
    ok &= ap(buf, cap, &p, ",\"input_labels\":");
    ok &= ap_label_array(buf, cap, &p, input_count, input_labels);
    ok &= ap(buf, cap, &p, "}");
    return ok ? (int)p : -1;
}

int mqtt_payload_presence(char *buf, size_t cap, int fused)
{
    const char *s = (fused == 1) ? "occupied" : (fused == 2) ? "unknown" : "empty";
    size_t p = 0;
    bool ok = ap(buf, cap, &p, "{\"schema\":%d,\"state\":\"%s\",\"raw\":%d}",
                 MQTT_PAYLOAD_SCHEMA, s, fused);
    return ok ? (int)p : -1;
}

int mqtt_payload_health(char *buf, size_t cap, const char *status,
                        bool fault, uint32_t events_dropped)
{
    size_t p = 0;
    bool ok = ap(buf, cap, &p, "{\"schema\":%d,\"status\":", MQTT_PAYLOAD_SCHEMA);
    ok &= ap_qstr(buf, cap, &p, status, 16);
    ok &= ap(buf, cap, &p, ",\"fault\":%s,\"events_dropped\":%" PRIu32 "}",
             fault ? "true" : "false", events_dropped);
    return ok ? (int)p : -1;
}

int mqtt_payload_config_public(char *buf, size_t cap, const svc_config_t *cfg)
{
    if (cfg == NULL) {
        return -1;
    }
    /* SECRET EXCLUSION: this function reads ONLY non-secret fields. It must never
       reference cfg->mqtt_pass, cfg->wifi_pass, or cfg->setup_password. */
    size_t p = 0;
    bool ok = ap(buf, cap, &p, "{\"schema\":%d,\"board_id\":", MQTT_PAYLOAD_SCHEMA);
    ok &= ap_qstr(buf, cap, &p, cfg->board_id, sizeof(cfg->board_id));
    ok &= ap(buf, cap, &p, ",\"device_name\":");
    ok &= ap_qstr(buf, cap, &p, cfg->device_name, sizeof(cfg->device_name));
    ok &= ap(buf, cap, &p, ",\"wifi_enabled\":%u,\"wifi_ssid\":", cfg->wifi_enabled);
    ok &= ap_qstr(buf, cap, &p, cfg->wifi_ssid, sizeof(cfg->wifi_ssid));
    ok &= ap(buf, cap, &p, ",\"eth_enabled\":%u,\"mqtt_enabled\":%u,\"mqtt_host\":",
             cfg->eth_enabled, cfg->mqtt_enabled);
    ok &= ap_qstr(buf, cap, &p, cfg->mqtt_host, sizeof(cfg->mqtt_host));
    ok &= ap(buf, cap, &p, ",\"mqtt_port\":%u,\"mqtt_tls\":%u,\"mqtt_topic_prefix\":",
             cfg->mqtt_port, cfg->mqtt_tls);
    ok &= ap_qstr(buf, cap, &p, cfg->mqtt_topic_prefix, sizeof(cfg->mqtt_topic_prefix));
    ok &= ap(buf, cap, &p, ",\"mqtt_allow_remote_control\":%u}",
             cfg->mqtt_allow_remote_control);
    return ok ? (int)p : -1;
}
