/**
 * @file mqtt_bridge.h
 * @brief Optional MQTT telemetry publisher (SVC-015 Phase 1).
 *
 * PUBLISH-ONLY: availability (LWT), status, io, presence, health, config/public.
 * There is NO command subscriber and NO relay control in this phase — the device
 * stays fully standalone and safe whether or not the broker is reachable.
 *
 * Gated: mqtt_bridge_start() is a no-op (returns SVC_OK) unless the config has
 * mqtt_enabled == 1 and a broker host. Remote control is not implemented here
 * regardless of mqtt_allow_remote_control.
 */
#ifndef MQTT_BRIDGE_H
#define MQTT_BRIDGE_H

#include "svc_common.h"
#include "svc_config.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Start the telemetry publisher if MQTT is enabled in @p cfg.
 * @return SVC_OK on success or when MQTT is disabled (inert). A broker that is
 *         down is not an error — the client retries in the background while local
 *         control keeps running.
 */
svc_err_t mqtt_bridge_start(const svc_config_t *cfg);

/** @brief Stop publishing and tear down the client (idempotent). */
void mqtt_bridge_stop(void);

#ifdef __cplusplus
}
#endif

#endif /* MQTT_BRIDGE_H */
