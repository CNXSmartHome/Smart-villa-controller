/**
 * @file svc100din_arm.h
 * @brief Relay coil-supply keep-alive policy for SVC-100 DIN EVT (pure, host-tested).
 *
 * The coil supply RLY_5V is switched by a retriggerable monostable that must see
 * rising edges on RLY_ARM; without them it times out (~100 ms) and every relay
 * de-energizes in hardware, independent of the gate drives. The firmware keeps
 * it alive ONLY when all of the following hold:
 *   - the safe state is not latched (apply_safe_state clears arming),
 *   - at least one relay is commanded ON (no coil power while idle),
 *   - the control loop heartbeat is fresh (<= SVC100DIN_ARM_MAX_BEAT_AGE_MS).
 */
#ifndef SVC100DIN_ARM_H
#define SVC100DIN_ARM_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/** Toggle period of RLY_ARM: one rising edge every 2 periods = 30 ms << ~100 ms. */
#define SVC100DIN_ARM_TOGGLE_MS        15u
/** Control loop runs every <= 250 ms (CONTROL_TICK_MS); allow 3 ticks. */
#define SVC100DIN_ARM_MAX_BEAT_AGE_MS 750u

/**
 * @brief Decide whether the keep-alive may produce edges now.
 * @param safe_latched       true after apply_safe_state until the next ON command.
 * @param relay_on_mask      commanded energized relays (shadow).
 * @param beat_age_ms        hal_board_control_heartbeat_age_ms() (UINT32_MAX if never).
 * @return true to keep toggling RLY_ARM; false to hold it LOW (disarm).
 */
bool svc100din_arm_should_kick(bool safe_latched, uint32_t relay_on_mask,
                               uint32_t beat_age_ms);

#ifdef __cplusplus
}
#endif

#endif /* SVC100DIN_ARM_H */
