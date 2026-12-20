/**
 * @file netmgr_rf_policy.c
 * @brief Wi-Fi regulatory policy (see header). Pure C, host-tested.
 */
#include "netmgr_rf_policy.h"
#include <string.h>

_Static_assert(NETMGR_RF_CEILING_DBM <= NETMGR_RF_HARD_CEILING_DBM,
               "SVC_WIFI_MAX_TX_POWER_DBM exceeds the 15 dBm RD-177 ceiling");
_Static_assert(NETMGR_RF_CEILING_DBM >= NETMGR_RF_MIN_DBM,
               "SVC_WIFI_MAX_TX_POWER_DBM below the esp_wifi floor");

int8_t netmgr_rf_tx_power_qdbm(int requested_dbm)
{
    int dbm = (requested_dbm <= 0) ? NETMGR_RF_CEILING_DBM : requested_dbm;
    if (dbm > NETMGR_RF_CEILING_DBM) {
        dbm = NETMGR_RF_CEILING_DBM;
    }
    if (dbm < NETMGR_RF_MIN_DBM) {
        dbm = NETMGR_RF_MIN_DBM;
    }
    return (int8_t)(dbm * 4);
}

int netmgr_rf_country_ok(const char *cc)
{
    return (cc != NULL && strlen(cc) == 2u &&
            strncmp(cc, NETMGR_RF_COUNTRY, 2) == 0) ? 1 : 0;
}
