/**
 * @file relay.h
 * @brief Dry-contact relay output driver (policy layer over the HAL).
 *
 * Tracks logical channel state, serializes writes, and provides an atomic
 * safe-state application used at boot and on failsafe. Since SVC-024 the physical
 * write + polarity live in the HAL (board profile) — this layer commands LOGICAL
 * on/off and keeps the lock-free shadow mask. No blocking, no allocation after init.
 */
#ifndef RELAY_H
#define RELAY_H

#include "svc_common.h"
#include "hal_board.h"   /* HAL_MAX_RELAY, hal_relay_set/get, apply_safe_state */

#ifdef __cplusplus
extern "C" {
#endif

/** @brief Per-channel configuration.
 *  @note Since SVC-024 polarity is owned by the HAL (board profile); @ref
 *  active_high is retained for API compatibility but no longer drives the write.
 *  @ref safe_on is normalized to de-energized by svc_config_sanitize. */
typedef struct {
    bool active_high;   /**< retained for compat; polarity now from board profile */
    bool safe_on;       /**< sanitized to 0 (de-energized) — safe state.          */
} relay_channel_cfg_t;

/** @brief Driver configuration (sized to the HAL maximum across targets). */
typedef struct {
    relay_channel_cfg_t channel[HAL_MAX_RELAY];
} relay_cfg_t;

/**
 * @brief Initialize the relay driver and drive all channels to their safe state.
 * @param cfg Polarity/safe-state config (copied internally). Must be non-NULL.
 * @return SVC_OK or an error from the GPIO layer.
 */
svc_err_t relay_init(const relay_cfg_t *cfg);

/**
 * @brief Set one relay channel.
 * @param channel Index in [0, BOARD_RELAY_COUNT).
 * @param on      true = energized (logical), polarity applied internally.
 * @return SVC_OK or SVC_ERR_OUT_OF_RANGE.
 */
svc_err_t relay_set(uint8_t channel, bool on);

/**
 * @brief Read back the last commanded logical state of a channel.
 * @param channel Index in [0, BOARD_RELAY_COUNT).
 * @param out_on  Receives the logical state.
 * @return SVC_OK or SVC_ERR_OUT_OF_RANGE.
 */
svc_err_t relay_get(uint8_t channel, bool *out_on);

/** @brief Drive every channel to its configured safe state (failsafe entry). */
svc_err_t relay_apply_safe(void);

/** @brief Bitmask snapshot of current logical states (bit i = channel i). */
uint32_t relay_state_mask(void);

#ifdef __cplusplus
}
#endif

#endif /* RELAY_H */
