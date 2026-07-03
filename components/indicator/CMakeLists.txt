idf_component_register(
    SRCS "indicator.c"
    INCLUDE_DIRS "include"
    REQUIRES svc_common svc_hal
    PRIV_REQUIRES freertos
)
