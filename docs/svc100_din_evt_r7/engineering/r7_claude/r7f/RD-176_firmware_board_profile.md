# RD-176 — Firmware board profile: SVC-100 DIN EVT

Status: **code + host tests done; ESP-IDF build, Codex review and bench validation PENDING.**
No hardware was powered. RTC stays disabled for EVT.

## 1. What was added

| Item | Path |
|---|---|
| New HAL target (classic ESP32) | `components/hal_svc100din/` (`hal_svc100din.c`, `svc100din_arm.c`, `include/svc100din_{board,profile,arm}.h`) |
| Kconfig target + LAN option | `components/svc_hal/Kconfig`: `SVC_TARGET_SVC100_DIN_EVT`, `SVC_DIN_LAN_FITTED`, board_id `svc100_din_evt` |
| Control heartbeat | `hal_board_control_heartbeat()` / `_age_ms()` in `svc_hal`; called from `control_task` after `esp_task_wdt_reset()` |
| Build defaults | `sdkconfig.defaults.svc100din` (Wi-Fi only) + `sdkconfig.defaults.svc100din_lan` (overlay) |
| Pin map | `docs/21_PIN_ASSIGNMENT_DIN_EVT.md` |
| Host tests | `test_din_arm_policy`, `test_hal_heartbeat`, `test_din_profile` |

Build (not run here — no ESP-IDF in this environment):
`idf.py -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.svc100din[;sdkconfig.defaults.svc100din_lan]" set-target esp32 build`

## 2. GPIO verification
39 of 39 U2 pads match the firmware map (evidence `R7F_RD176_U2_pinmap_check.txt`, board sha256 9920816f…).
Comparison with Rev A is in doc 21.

## 3. Variants
| Variant | Config | Caps |
|---|---|---|
| Wi-Fi only | `sdkconfig.defaults.svc100din` | PRESENCE_485, PROV_BUTTON |
| Wi-Fi + LAN | + `sdkconfig.defaults.svc100din_lan` | + ETHERNET |
Ethernet/Wi-Fi bring-up in `netmgr` is still the existing TODO stub (unchanged); the profile only advertises the capability. The Ethernet SPI clock policy (10 MHz default, 20 MHz ceiling, EVT-R7) applies.

## 4. Relay fail-safe — two independent barriers

```
GPIO23/19/18/4 ──100R── Q gate (4.7k pull-down)  ─┐
                                                   ├─ coil current flows only if BOTH
GPIO12 RLY_ARM ─1k─ U16 '123 (≈100 ms) ─ Q10 ─ Q7 ─┘  (gate high) AND (RLY_5V present)
                     CLR = EN            gate = EN → RLY_INH → Q8 high-side P-FET → RLY_5V
```

| Condition | Gate barrier | Keep-alive barrier | Result |
|---|---|---|---|
| Power-up / EN low (reset, brown-out) | pull-downs hold gates low | U16 CLR = EN clears; Q7 holds RLY_INH | relays off (hardware only) |
| Boot ROM / bootloader | GPIO hi-Z → pull-downs | IO12 pulled low by R8 (also required for 3.3 V VDD_SDIO) | off |
| `hal_install` / `init` | gates and ARM driven LOW **before** set as outputs | arm task starts with `s_safe_latched = true` | off |
| Normal, relay commanded ON | gate high | arm task toggles IO12 every 15 ms while: not latched, any relay on, control heartbeat ≤ 750 ms | on |
| `control_task` hangs / starves | gate may stay high | beat age > 750 ms → IO12 held LOW → U16 times out (~100 ms) → RLY_5V removed | off within ≈ 0.85 s; TWDT (10 s, panic) then resets |
| Arm task or whole CPU hangs with IO12 static (high or low) | — | '123 needs edges → times out | off ≈ 100 ms |
| `relay_apply_safe_state()` | gates low, shadow 0 | latch set, ARM low | off; latch clears only on the next explicit `relay_write` |
| Panic / OTA reboot | EN reset path above | idem | off |

Firmware cannot keep RLY_5V alive without the control loop running: the heartbeat is written only by `control_task` and read by the arm task. Toggle period 15 ms (edge every 15 ms) is < 1/3 of the ≈100 ms monostable — asserted in the host test.

**Bench pending (cannot be proven by CAD or host test):** '123 K-factor and actual pulse width with R16 100 k / C13 1 µF; RLY_5V decay time with coil load; strap level of IO12 at power-up with the HMI harness fitted; relay drop-out time after `control_task` is suspended on purpose (fault-injection build).

## 5. Boot state and strapping
IO12 (MTDI) must be LOW at reset (VDD_SDIO = 3.3 V for the WROOM-32UE flash): R8 10 k pull-down, and the firmware never drives it before init. IO2 LOW, IO15 LOW (R123), IO5 HIGH (10 k), IO0 by SW1/CH340 — consistent with SPI boot. The driver writes all outputs LOW before `gpio_config()` so no glitch high on output enable.

## 6. Watchdog
Unchanged application TWDT (10 s, panic, `control_task` subscribed) **plus** the new hardware keep-alive gated on the heartbeat (≈0.85 s to relay-off). TWDT is the reset path; the keep-alive is the de-energise path.

## 7. Relay inhibit
Hardware only (Q7 gate = EN, U16 CLR = EN); no GPIO can override it. Firmware adds the safe latch.

## 8. OTA rollback
Existing mechanism unchanged: `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`, health gate in `app_main` (boot window 30 000 ms, require relay safe, require presence). Partition table `partitions_kincony.csv` (4 MB, dual OTA) fits the N4 module. A rolled-back or pending-verify image boots with the safe latch set, so the relay state does not depend on which slot runs.

## 9. RTC
`HAL_CAP_RTC` not advertised; I2C bus not initialised; U5 DNP. Host test asserts the cap is absent.

## 10. Decision points for CTO / Codex
1. **Presence health policy:** profile keeps Rev A parity (`require_presence = true`). On a DIN unit without a presence sensor on the RS485 bus, OTA would always roll back. Choose: keep (sensor mandatory) or set `require_presence = false` for DIN.
2. PULSE treated as DI5 (level input). A counter (PCNT) mode would be a new feature — not added.
3. Relay-control change → Codex review and bench-safety statement required by `docs/19_CODING_STANDARD.md` before any hardware use.

## 11. What is NOT claimed
No ESP-IDF build, no flash, no bench run, no relay switching, no 230 VAC. Host tests only (`tests/host/run.sh`: ALL PASS, includes the new tests).

## Errata (EVT-R7G, 2026-12-20)
- §4/§8: software reset, panic, Task/Interrupt/RTC watchdog and the internal brown-out detector do **not** pull the EN pin low. On those resets the relays drop because the GPIOs return to input (gate pull-downs) and IO12 is pulled low so U16 times out. EN only covers power-on, +3V3 < 2.93 V (U7), CH340 auto-program and manual EN.
- §10 item 1: the board health policy is not used by the OTA gate (`board_health_ota_ok()` is never called); a stale presence sensor does not cause a rollback.
- The governing interface reference is now `docs/SVC100-HARDWARE-INTERFACE.md`.
