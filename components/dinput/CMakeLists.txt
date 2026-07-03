idf_component_register(
    SRCS "dinput.c"
    INCLUDE_DIRS "include"
    REQUIRES svc_common svc_hal eventbus
    PRIV_REQUIRES driver freertos board
)
