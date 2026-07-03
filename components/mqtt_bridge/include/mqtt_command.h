/**
 * @file mqtt_command.h
 * @brief Pure MQTT command parser + remote-control gate + ACK builder (SVC-015 P2).
 *
 * NO ESP-IDF / no MQTT client dependency — host-unit-tested. This module ONLY
 * parses and decides; it never touches GPIO/HAL. The bridge calls the same
 * service-level relay path as the Web UI, and ONLY after mqtt_cmd_gate() returns
 * MQTT_CMD_OK. Bounded string ops only (§12): no dynamic/unbounded parsing.
 *
 * Security posture (spec §7): remote output commands must pass every gate. Remote
 * control is OFF by default; ping/config_reload never drive outputs.
 */
#ifndef MQTT_COMMAND_H
#define MQTT_COMMAND_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include "svc_common.h"

#ifdef __cplusplus
extern "C" {
#endif

#define MQTT_CMD_ID_MAX     40
#define MQTT_CMD_SOURCE_MAX  24

typedef enum {
    MQTT_CMD_TYPE_UNKNOWN = 0,
    MQTT_CMD_TYPE_RELAY_SET,
    MQTT_CMD_TYPE_SCENE,
    MQTT_CMD_TYPE_CONFIG_RELOAD,
    MQTT_CMD_TYPE_PING,
} mqtt_cmd_type_t;

/** @brief A parsed, bounded command. */
typedef struct {
    char            id[MQTT_CMD_ID_MAX];
    char            source[MQTT_CMD_SOURCE_MAX];
    mqtt_cmd_type_t type;
    int             relay;     /**< relay_set target (else -1)                  */
    bool            on;        /**< relay_set desired state                     */
    bool            has_ts;    /**< true if ts_ms present                       */
    uint64_t        ts_ms;     /**< command timestamp (staleness check)         */
} mqtt_cmd_t;

/**
 * @brief Parse a bounded JSON command payload.
 * @return SVC_OK if structurally valid (bounded id + known-ish type + source);
 *         SVC_ERR_OUT_OF_RANGE on malformed/oversized/empty JSON. type may be
 *         MQTT_CMD_TYPE_UNKNOWN for an unrecognized "type" (gate rejects it).
 */
svc_err_t mqtt_cmd_parse(const char *json, size_t len, mqtt_cmd_t *out);

/** @brief Context for the remote-control gate (all supplied by the caller). */
typedef struct {
    bool     provisioned;
    bool     connected;          /**< broker connected (implies auth passed)    */
    bool     allow_remote_control;
    bool     fault_latched;
    bool     control_allows_output; /**< control_remote_output_allowed() — gate #10 */
    uint8_t  relay_count;        /**< from the active HAL profile               */
    uint64_t now_ms;
    uint16_t command_timeout_ms; /**< 0 disables the staleness check            */
} mqtt_gate_ctx_t;

typedef enum {
    MQTT_GATE_OK = 0,
    MQTT_GATE_REJ_UNPROVISIONED,
    MQTT_GATE_REJ_DISCONNECTED,
    MQTT_GATE_REJ_REMOTE_DISABLED,
    MQTT_GATE_REJ_UNKNOWN_TYPE,
    MQTT_GATE_REJ_RANGE,
    MQTT_GATE_REJ_FAULT,
    MQTT_GATE_REJ_FAILSAFE,      /**< local failsafe safe-off active (gate #10)   */
    MQTT_GATE_REJ_STALE,
    MQTT_GATE_UNSUPPORTED,       /**< known but not implemented (scene, phase 2) */
} mqtt_gate_result_t;

/**
 * @brief Decide whether @p cmd may execute. relay_set requires ALL gates
 *        (provisioned, connected, remote-control allowed, in-range, no fault, not
 *        stale). ping/config_reload only require a live connection (they never
 *        drive outputs). scene -> UNSUPPORTED in Phase 2.
 */
mqtt_gate_result_t mqtt_cmd_gate(const mqtt_cmd_t *cmd, const mqtt_gate_ctx_t *ctx);

/** @brief Short reason string for an ACK error field ("" when MQTT_GATE_OK). */
const char *mqtt_gate_result_str(mqtt_gate_result_t r);

/**
 * @brief Build a bounded, escaped ACK JSON document for `<base>/cmd_ack`.
 * @return byte length, or -1 if it would not fit @p cap.
 */
int mqtt_cmd_build_ack(char *buf, size_t cap, const char *id, bool ok,
                       const char *error, uint32_t relay_state);

#ifdef __cplusplus
}
#endif

#endif /* MQTT_COMMAND_H */
