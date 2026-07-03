idf_component_register(
    SRCS "button.c"
    INCLUDE_DIRS "include"
    REQUIRES svc_common svc_hal eventbus
    PRIV_REQUIRES freertos
)
