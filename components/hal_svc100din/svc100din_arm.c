/**
 * @file svc100din_arm.c
 * @brief Relay coil-supply keep-alive policy (see svc100din_arm.h). Pure C.
 */
#include "svc100din_arm.h"

bool svc100din_arm_should_kick(bool safe_latched, uint32_t relay_on_mask,
                               uint32_t beat_age_ms)
{
    if (safe_latched) {
        return false;                       /* safe state wins */
    }
    if ((relay_on_mask & 0x0Fu) == 0u) {
        return false;                       /* nothing to power: disarm */
    }
    if (beat_age_ms > SVC100DIN_ARM_MAX_BEAT_AGE_MS) {
        return false;                       /* control loop stale or never ran */
    }
    return true;
}
