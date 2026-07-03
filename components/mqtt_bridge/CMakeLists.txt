idf_component_register(
    SRCS "mqtt_bridge.c" "mqtt_payloads.c" "mqtt_command.c"
    INCLUDE_DIRS "include"
    REQUIRES svc_common storage svc_hal relay dinput presence health eventbus control
    PRIV_REQUIRES mqtt esp_timer esp_app_format
)
