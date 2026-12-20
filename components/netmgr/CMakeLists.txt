idf_component_register(
    SRCS "netmgr.c" "netmgr_eth_spi.c" "netmgr_rf_policy.c" "netmgr_rf_apply.c"
    INCLUDE_DIRS "include"
    REQUIRES svc_common storage eventbus health
    PRIV_REQUIRES esp_wifi esp_netif esp_event
)
