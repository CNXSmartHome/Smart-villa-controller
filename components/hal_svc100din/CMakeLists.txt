# SVC-100 DIN EVT HAL target (classic ESP32). The pure keep-alive policy always
# compiles (host-testable); the GPIO driver compiles only for this target.
set(srcs "svc100din_arm.c")
if(CONFIG_SVC_TARGET_SVC100_DIN_EVT)
    list(APPEND srcs "hal_svc100din.c")
endif()
idf_component_register(
    SRCS ${srcs}
    INCLUDE_DIRS "include"
    REQUIRES svc_common svc_hal
    PRIV_REQUIRES driver freertos
)
