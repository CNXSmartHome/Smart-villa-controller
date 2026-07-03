# SVC-100 board pin map. board.c uses ESP32-S3-only GPIOs (40/41/47/48) so it is
# compiled ONLY for the SVC-100 target; on other targets the component is header-
# only (board.h is not included by any built file — services go through the HAL).
set(srcs "")
if(CONFIG_SVC_TARGET_SVC100_REVA)
    list(APPEND srcs "board.c")
endif()
idf_component_register(
    SRCS ${srcs}
    INCLUDE_DIRS "include"
    REQUIRES svc_common driver
)
