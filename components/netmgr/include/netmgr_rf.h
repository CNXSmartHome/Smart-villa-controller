/**
 * @file netmgr_rf.h
 * @brief Apply the Wi-Fi regulatory policy (country TH, TX ceiling) — RD-177.
 */
#ifndef NETMGR_RF_H
#define NETMGR_RF_H

#include "esp_err.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Set country (TH, ch 1-13, manual policy) and the TX-power ceiling, then
 *        verify by readback. Call after every esp_wifi_start()/set_mode().
 * @return ESP_OK, or an error: the caller must stop the radio (do not transmit).
 */
esp_err_t netmgr_rf_apply(void);

#ifdef __cplusplus
}
#endif

#endif /* NETMGR_RF_H */
