/**
 * @file mqtt_payloads.h
 * @brief Pure, bounded, escaped JSON builders for MQTT telemetry (SVC-015 P1).
 *
 * NO ESP-IDF / no MQTT client dependency — these are host-unit-tested. Every
 * builder writes a bounded JSON document and returns the byte length, or -1 if
 * the output would not fit @p cap (the caller must drop the message rather than
 * publish truncated JSON). All strings are escaped via svc_json_escape_n.
 *
 * Publish-only telemetry (Phase 1): status / io / presence / health, plus a
 * non-secret config/public view. There is NO command parsing here.
 *
 * SECURITY: mqtt_payload_config_public() NEVER emits secrets (mqtt_pass,
 * wifi_pass, setup_password) — see the SECRET-exclusion note in the .c.
 */
#ifndef MQTT_PAYLOADS_H
#define MQTT_PAYLOADS_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include "svc_config.h"

#ifdef __cplusplus
extern "C" {
#endif

#define MQTT_PAYLOAD_SCHEMA 1

/** availability payloads (plain strings, not JSON) for the LWT + online notice. */
#define MQTT_AVAIL_ONLINE  "online"
#define MQTT_AVAIL_OFFLINE "offline"

/** @return bytes written (excluding NUL), or -1 if it would not fit @p cap. */
int mqtt_payload_status(char *buf, size_t cap,
                        const char *board_id, const char *device_name,
                        const char *fw, uint32_t uptime_ms, int presence,
                        const char *health, bool fault, bool provisioned);

int mqtt_payload_io(char *buf, size_t cap,
                    uint8_t relay_count, uint8_t input_count,
                    uint32_t relays, uint32_t inputs,
                    const char *const *relay_labels,
                    const char *const *input_labels);

/** @param fused 0 = empty, 1 = occupied, 2 = unknown. */
int mqtt_payload_presence(char *buf, size_t cap, int fused);

int mqtt_payload_health(char *buf, size_t cap, const char *status,
                        bool fault, uint32_t events_dropped);

/**
 * @brief Non-secret config view for `<base>/config/public`. Emits device/net/MQTT
 *        installer fields but NEVER any secret (mqtt_pass/wifi_pass/setup_password).
 */
int mqtt_payload_config_public(char *buf, size_t cap, const svc_config_t *cfg);

#ifdef __cplusplus
}
#endif

#endif /* MQTT_PAYLOADS_H */
