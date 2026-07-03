idf_component_register(
    SRCS "rs485.c"
    INCLUDE_DIRS "include"
    REQUIRES svc_common svc_hal
    PRIV_REQUIRES driver freertos
)
