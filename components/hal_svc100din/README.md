# hal_svc100din — SVC-100 DIN EVT HAL target (RD-176)

Classic ESP32 (ESP32-WROOM-32UE-N4). Selected with
`CONFIG_SVC_TARGET_SVC100_DIN_EVT` (board_id `svc100_din_evt`).

- Pin map: `include/svc100din_board.h` (from the R7E schematic netlist);
  human-readable copy in `docs/21_PIN_ASSIGNMENT_DIN_EVT.md`.
- Profile: `include/svc100din_profile.h` — 4 relays, 5 inputs (DI1–DI4 + PLS),
  1 RS485, SET button, mono NET LED; no RTC (DNP), no buzzer, no RGB LED, no
  native USB; Ethernet only with `CONFIG_SVC_DIN_LAN_FITTED`.
- Relay coil supply keep-alive: `svc100din_arm.[ch]` (pure, host-tested) +
  `arm_task` in `hal_svc100din.c`.

Build (example):
`idf.py -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.svc100din" set-target esp32 build`

STATUS: engineering implementation; not built against ESP-IDF in this session,
not bench-validated; Codex review required (relay control).
