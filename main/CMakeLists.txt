idf_component_register(
    SRCS "app_main.c"
    INCLUDE_DIRS "."
    REQUIRES
        svc_common eventbus storage
        indicator relay dinput button
        rs485 modbus_master presence
        control netmgr webui health
        svc_hal hal_svc100 hal_kincony hal_svc100din mqtt_bridge
    PRIV_REQUIRES freertos esp_app_format app_update
)
