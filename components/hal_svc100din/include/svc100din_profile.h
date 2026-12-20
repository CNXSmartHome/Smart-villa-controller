/**
 * @file svc100din_profile.h
 * @brief Board profile for SVC-100 DIN EVT (pure data).
 *
 * RTC is NOT advertised: U5/C25/BT1 are DNP in EVT-1 (RD-170). Ethernet is
 * advertised only when the LAN option is fitted (CONFIG_SVC_DIN_LAN_FITTED).
 * Presence / health policy is kept at parity with SVC-100 Rev A (CTO decision
 * point recorded in RD-176).
 */
#ifndef SVC100DIN_PROFILE_H
#define SVC100DIN_PROFILE_H

#include "hal_board.h"
#include "sdkconfig.h"

#ifdef __cplusplus
extern "C" {
#endif

#if defined(CONFIG_SVC_DIN_LAN_FITTED) && CONFIG_SVC_DIN_LAN_FITTED
#define SVC100DIN_CAP_ETH HAL_CAP_ETHERNET
#define SVC100DIN_BOARD_NAME "SVC-100 DIN EVT (Wi-Fi + LAN)"
#else
#define SVC100DIN_CAP_ETH 0u
#define SVC100DIN_BOARD_NAME "SVC-100 DIN EVT (Wi-Fi)"
#endif

static const char *const SVC100DIN_RELAY_LABELS[4] = {
    "Relay 1", "Relay 2", "Relay 3", "Relay 4" };
static const char *const SVC100DIN_DIN_LABELS[5] = {
    "DI 1", "DI 2", "DI 3", "DI 4", "PLS" };

static const board_profile_t SVC100DIN_EVT_PROFILE = {
    .board_id = "svc100_din_evt",
    .board_name = SVC100DIN_BOARD_NAME,
    .relay_count = 4, .din_count = 5, .rs485_count = 1,
    .has_presence_modbus = true,
    .has_physical_provision_button = true,
    .relay_labels = SVC100DIN_RELAY_LABELS,
    .din_labels = SVC100DIN_DIN_LABELS,
    .relay_polarity = RELAY_ACTIVE_HIGH,
    .safe_state = SAFE_STATE_DEENERGIZED,
    .health = { .require_presence_modbus = true, .allow_presence_degraded = false,
                .require_relay_safe = true, .boot_window_ms = 30000 },
    .caps = HAL_CAP_PRESENCE_485 | HAL_CAP_PROV_BUTTON | SVC100DIN_CAP_ETH,
};

#ifdef __cplusplus
}
#endif

#endif /* SVC100DIN_PROFILE_H */
