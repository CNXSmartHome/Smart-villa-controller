/**
 * @file netmgr_rf_apply.c
 * @brief Apply the Wi-Fi regulatory policy to the ESP-IDF Wi-Fi driver (RD-177).
 *
 * MUST be called after every esp_wifi_start() and after every esp_wifi_set_mode()
 * (STA, SoftAP provisioning, reconnect after mode change). esp_wifi resets the
 * TX power on start, so a missing call would fall back to the PHY cap
 * (CONFIG_ESP_PHY_MAX_WIFI_TX_POWER), which the DIN build also sets to 15 dBm.
 */
#include "netmgr_rf.h"
#include "netmgr_rf_policy.h"
#include "esp_wifi.h"
#include "esp_log.h"
#include <string.h>

static const char *TAG = "netmgr_rf";

esp_err_t netmgr_rf_apply(void)
{
    wifi_country_t c = { 0 };
    memcpy(c.cc, NETMGR_RF_COUNTRY, 2);
    c.cc[2] = ' ';                                   /* all environments */
    c.schan = NETMGR_RF_SCHAN;
    c.nchan = NETMGR_RF_NCHAN;
    c.policy = WIFI_COUNTRY_POLICY_MANUAL;           /* never adopt the AP's */
    esp_err_t rc = esp_wifi_set_country(&c);
    if (rc != ESP_OK) {
        ESP_LOGE(TAG, "set_country %s failed: %s", NETMGR_RF_COUNTRY, esp_err_to_name(rc));
        return rc;
    }
    const int8_t q = netmgr_rf_tx_power_qdbm(0);
    rc = esp_wifi_set_max_tx_power(q);
    if (rc != ESP_OK) {
        ESP_LOGE(TAG, "set_max_tx_power(%d) failed: %s", q, esp_err_to_name(rc));
        return rc;
    }
    int8_t got = 0;
    if (esp_wifi_get_max_tx_power(&got) == ESP_OK && got > q) {
        ESP_LOGE(TAG, "TX power readback %d > ceiling %d", got, q);
        return ESP_ERR_INVALID_STATE;                /* caller must not transmit */
    }
    ESP_LOGI(TAG, "country %s ch %d-%d manual, max TX %d.%02d dBm", NETMGR_RF_COUNTRY,
             NETMGR_RF_SCHAN, NETMGR_RF_SCHAN + NETMGR_RF_NCHAN - 1, q / 4, (q % 4) * 25);
    return ESP_OK;
}
