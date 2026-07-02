idf_component_register(
    SRCS "mqtt_bridge.c" "mqtt_payloads.c"
    INCLUDE_DIRS "include"
    REQUIRES svc_common storage svc_hal relay dinput presence health eventbus
    PRIV_REQUIRES mqtt esp_timer esp_app_format
)
