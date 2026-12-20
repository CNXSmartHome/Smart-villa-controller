# RD-193 — Firmware handoff to Codex (R7H)

Codex owns all firmware. **This round Claude changed no firmware file.** Everything below is reporting and checks.
Code referenced: R7G `49433c6` (= R7F `4ced635` for firmware). Codex's later work is checked against branch `firmware/svc100-din-evt-development` @ `47e3464` (FW-01…FW-03).

## 1. Board profile: U2 confirmed (no change needed)

| Check | Result |
|---|---|
| Module on the PCB | U2 footprint `svc_din:ESP32-WROOM-32UE` (BOM MPN ESP32-WROOM-32UE-N4) — **classic ESP32, not S3** |
| `sdkconfig.defaults.svc100din` | Header comment "ESP32-WROOM-32UE-N4 (classic ESP32, 4 MB flash, no PSRAM)". Build command uses `set-target esp32`. Flash 4 MB DIO 40 MHz, `CONFIG_SPIRAM=n`, UART console, `partitions_kincony.csv` (4 MB) |
| `components/hal_svc100din` | `svc100din_board.h` / `hal_svc100din.c` both state "classic ESP32 (ESP32-WROOM-32UE-N4)" |
| Kconfig | `SVC_TARGET_SVC100_DIN_EVT` "SVC-100 DIN EVT (ESP32-WROOM-32UE…)" |
| Pin map vs netlist (main board, R7G) | **23/23 signal pins match** `svc100din_board.h` (RLY1–4 = IO23/19/18/4, ARM = IO12, DI1–4 = IO14/27/26/25, PLS = IO34, RS485 TX/RX = IO17/16, BTN = IO13, LED = IO2, PSU_SENSE = IO39, I2C = IO21/22, ETH SCLK/MOSI/MISO/CS/INT/RST = IO32/33/35/5/36/15). Pads 17–22 and 32 are NC (flash pins / NC) |
| **New finding F16** | The common `sdkconfig.defaults` sets `CONFIG_IDF_TARGET="esp32s3"`. `SVC_TARGET_SVC100_DIN_EVT` has **no `depends on IDF_TARGET_ESP32`**, and there is no `#error` guard in `hal_svc100din`. If someone builds with the DIN defaults but forgets `set-target esp32`, the build can try S3 with the DIN pin map (GPIO23 does not exist on S3). Recommendation: add the `depends on` and/or a `#if !CONFIG_IDF_TARGET_ESP32 #error` in `hal_svc100din.c` |

## 2. Release blockers (as the user specified)

| # | Item | Status vs Codex `47e3464` | Done when |
|---|---|---|---|
| **F1** | Web UI `POST /api/io` → `relay_set()` without `control_remote_output_allowed()` / fault-latch (`components/webui/webui.c:425-449`) | **Still open.** webui.c is unchanged on the Codex branch | `/api/io` goes through the same gate as MQTT (gate #10), with a host test for presence-stale + fault-latched → reject, and a bench test |
| **F2** | `relay_apply_safe()` unlocked path races with `s_relay_write(on)` (`relay.c:104-127`, `hal_svc100din.c:113-130,164-178`) | **Probably fixed by FW-03** (one output lock for ARM/channel/mask/safe-off, stale-heartbeat latch, the atomic mask removed from relay.c, tests in `test_din_hal.c`). **Codex to confirm** that the unlocked fallback in `relay_apply_safe()` is gone or now goes through the HAL lock | Codex review closes it, plus the FW-03 bench evidence (default-off, EN inhibit, ARM edge loss) |
| **F3** | No local safety self-test before `esp_ota_mark_app_valid_cancel_rollback()` (`main/app_main.c:173-218`) | **Open.** FW-03 doc itself says FW-09 must check control liveness at OTA acceptance, and that the 8 s gate can come before the 10 s WDT | A self-test before mark-valid (relays off → RLY_ARM/'123 state, PSU_SENSE plausible, control heartbeat alive), plus timeout rollback |

## 3. F4 split (OTA / authentication / Secure Boot are separate topics)

| Sub-item | Today | What it protects | Suggestion for Codex (decision is Codex/CTO) |
|---|---|---|---|
| F4a OTA transport | `/api/ota` is a TODO (`webui.c:696-705`). No OTA download | Can a new image arrive at all, from where, and how | HTTPS with server CA pinning, size and partition checks, a rollback timer (ties to F3) |
| F4b Image authentication (signed app) | None | A tampered image is rejected **before** boot, even over OTA | On classic ESP32 (chip rev ≥ v3.0): **Secure Boot V2 (RSA-PSS)** verifies the bootloader and app. If Secure Boot is not used, at least signed-app verification for OTA (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`) |
| F4c Secure Boot (chain of trust from ROM) | Not enabled | Malicious images over **UART/USB** (CH340 on J5) | Secure Boot V2 + **secure download mode / UART download disabled** in production. eFuses are irreversible → needs a fuse-burning procedure and key management. Do **not** do it on EVT boards without a plan |
| F4d Flash encryption | Not enabled | Reading the image and secrets out of flash | Flash encryption (release mode) for production |
| F4e Credentials in NVS | Plain | Wi-Fi/MQTT passwords, setup password | NVS encryption (needs flash encryption or the HMAC scheme — classic ESP32 has no HMAC peripheral, so the flash-encryption based NVS keys) |
| F4f Physical access | USB-C/CH340 auto-program is open | Reflash, debug | Ties to F4c. The production jig must program **before** the fuses are burned (RD-187 T15 order) |

**Hardware note for F4:** the production jig (RD-187) uses CH340 auto-program on J5. If production chooses secure download mode, the jig T4/T15 order and the eFuse step must be designed together.

## 4. All findings (F1–F16) — status for Codex

| # | Sev | Item | Status (R7H) |
|---|---|---|---|
| F1 | **High · blocker** | /api/io bypass | Open |
| F2 | **High · blocker** | relay_apply_safe race | Probably fixed by FW-03 — confirm |
| F3 | **High · blocker** | No self-test before mark-valid | Open (FW-09) |
| F4a–f | High | OTA / signing / Secure Boot / FE / NVS / physical | Open — split per §3 |
| F5 | Med | MQTT ts vs uptime, no replay id | Open |
| F6 | Med | MQTT TLS without CA | Open |
| F7 | Med | `netmgr_rf_apply()` not called | Open |
| F8 | Med | Arm task unpinned prio 22 | Codex check (FW-03 changed the HAL) |
| F9 | Med | Board health policy unused | FW-03 changed health.c — Codex check |
| F10 | Med | sdkconfig layering KinCony vs DIN | Open — check the generated sdkconfig |
| F11 | Low | PSU_SENSE read once | Open |
| F12 | Low | No factory reset on DIN / Wi-Fi NVS | Open |
| F13 | Low | Heartbeat wrap | FW-03 changed hal_board.c — Codex check |
| F14 | Info | RD-176 doc EN errata | Corrected in R7G (interface spec §4) |
| F15 | Low | RS-485 mode with RTS = -1 | Open — bench |
| **F16** | Med | DIN target has no IDF_TARGET_ESP32 guard; common default target is esp32s3 | **New in R7H** |

## 5. Hardware → firmware interface changes from R7H
- **RD-191 candidate C** (not merged): J6 pins 7–10 become NC. The firmware needs nothing for safety. If the HMI board later gets an I2C expander, a driver is needed on I2C GPIO21/22. **No change until the user approves.**
- **RD-192:** the J3 "5V field" pin is an **output** (+5V_FIELD via F5 PTC 0.1 A). No firmware impact.
- No other pin, net or power-sequencing change in R7H.

## 6. What Claude did not do
- No edits under `components/`, `main/` or `sdkconfig*`, and no host test or ESP-IDF build (Codex owns these).
- Not tested on hardware.
