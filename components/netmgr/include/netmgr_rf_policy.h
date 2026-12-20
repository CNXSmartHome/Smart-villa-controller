/**
 * @file netmgr_rf_policy.h
 * @brief Wi-Fi regulatory policy: country and TX-power ceiling (RD-177). Pure C.
 *
 * Thailand (NBTC): 2.4 GHz WLAN limit 100 mW e.i.r.p. (20 dBm).
 * Assuming a 3.0 dBi peak antenna and ~0.3 dB cable loss (to be confirmed from
 * the BOM antenna datasheet) the engineering conducted target of 15 dBm gives
 * ~17.7 dBm e.i.r.p. (2.3 dB margin). Not measured.
 *
 * Three layers keep the ceiling:
 *   1. CONFIG_ESP_PHY_MAX_WIFI_TX_POWER (PHY init cap, compiled into the image),
 *   2. CONFIG_SVC_WIFI_MAX_TX_POWER_DBM (range-limited, _Static_assert <= 15),
 *   3. netmgr_rf_tx_power_qdbm(): every runtime request is clamped to the ceiling,
 *      and must be applied after EVERY esp_wifi_start()/mode change.
 * No configuration field can raise it (none exists); an OTA image is checked by
 * tools/check_rf_ceiling.sh (release gate RG-RF1).
 */
#ifndef NETMGR_RF_POLICY_H
#define NETMGR_RF_POLICY_H

#include <stdint.h>
#include "sdkconfig.h"

#ifdef __cplusplus
extern "C" {
#endif

#ifndef CONFIG_SVC_WIFI_MAX_TX_POWER_DBM
#define CONFIG_SVC_WIFI_MAX_TX_POWER_DBM 15
#endif
#ifndef CONFIG_SVC_WIFI_COUNTRY
#define CONFIG_SVC_WIFI_COUNTRY "TH"
#endif

#define NETMGR_RF_HARD_CEILING_DBM   15        /* engineering ceiling (RD-177) */
#define NETMGR_RF_MIN_DBM             2        /* esp_wifi floor (8 x 0.25 dBm) */
#define NETMGR_RF_CEILING_DBM        CONFIG_SVC_WIFI_MAX_TX_POWER_DBM
#define NETMGR_RF_COUNTRY            CONFIG_SVC_WIFI_COUNTRY
#define NETMGR_RF_SCHAN               1
#define NETMGR_RF_NCHAN              13        /* Thailand: channels 1..13 */

/**
 * @brief Clamp a requested TX power to the policy and convert to esp_wifi units.
 * @param requested_dbm  requested power in dBm (0 = use the ceiling).
 * @return power in 0.25 dBm units for esp_wifi_set_max_tx_power(), always in
 *         [NETMGR_RF_MIN_DBM*4, NETMGR_RF_CEILING_DBM*4].
 */
int8_t netmgr_rf_tx_power_qdbm(int requested_dbm);

/** @brief 1 if @p cc is the policy country code (exactly 2 chars), else 0. */
int netmgr_rf_country_ok(const char *cc);

#ifdef __cplusplus
}
#endif

#endif /* NETMGR_RF_POLICY_H */
