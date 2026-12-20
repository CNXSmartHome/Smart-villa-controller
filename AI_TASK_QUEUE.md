# AI Task Queue — Smart Villa OS / SVC-100

This file is the shared task queue for ChatGPT, Claude, Codex, Gemini, and future engineers.

## Rules

- Every AI must read `AI_START_HERE.md` and `docs/00_PROJECT_BIBLE.md` before working.
- No implementation without a task ID.
- Claude implements.
- Codex reviews.
- ChatGPT acts as CTO / architecture reviewer.
- Gemini handles UI/UX and marketing assets.
- Security and relay-control changes require explicit review.

---

## Status Legend

EVT-R6-ENG — Owner-authorized hardware routing M4.6–M8 and independent review package, 2026-12-16. Owner: Codex. Status: In Progress. Engineering branch only; fabrication and 230 VAC NO-GO; preserve MAINS, isolation, schematic and mechanical architecture.

- `Planned`
- `Ready`
- `In Progress`
- `Review`
- `Bench Test`
- `Done`
- `Blocked`

---

## Validation Priority (current)

Software verification is local-green. The critical path is **on-hardware bench**, in
this order — do NOT let background work (e.g. SVC-022 KinCony pinout) jump ahead:

1. **`engineering/12_Bench_Test_SVC-024_HAL_IO.md`** — close SVC-024/025 HAL migration
   (safe-off boot/reset/OTA, relay polarity, dinput debounce, button, LED/buzzer,
   RS485/presence). Most foundational.
2. **`engineering/11_Bench_Test_SVC-015_MQTT.md`** — MQTT gate #10 (remote-control
   off-by-default, retained/bad/stale reject, presence-stale overrides remote
   relay_set, broker-down standalone).
3. **`engineering/10_Bench_Test_SVC-014_WebUI.md`** — Web UI auth/CSRF, config
   persistence, no secrets, v6 migration on real NVS.

SVC-022 (KinCony pinout) is **background/blocked** — schematic-gated, not on this path.

---

## Sprint 1 — Bring-up and Core Safety

| ID | Task | Owner | Status | Priority | Notes |
|---|---|---|---|---|---|
| SVC-001 | Verify repo structure and developer toolkit | ChatGPT | Review | High | `make doctor` 11/18: missing Bible/Security/Coding docs (real gap); idf.py/cmake/ninja absent in CI sandbox → build on Mac. DR-0002/SVC-FW-001 |
| SVC-002 | ESP32-S3 board bring-up review | Claude | Review | High | Pin audit done (DR-0002). No pin DB existed → derived seed `hardware/pin_database/svc100_pin_database_rev_a.csv`. board.h avoids flash/PSRAM/USB pins. Opened RG-5/RG-6. No GPIO changed |
| SVC-003 | Relay driver safety review | Codex | Bench Test | High | Claude FW review PASS: safe-off in 3 layers, bounded waits, init cleanup. Awaiting Codex + RG-2/RG-6 |
| SVC-004 | Digital input debounce review | Claude | Review | Medium | PASS: debounce/dry-contact/eventbus OK; zero-tick impossible (triple-guarded) |
| SVC-005 | RS485 driver review | Codex | Bench Test | High | Claude FW review PASS: bounded timeouts, no portMAX_DELAY in prod, UART init cleanup, HW DE/RE timing. Awaiting Codex |
| SVC-006 | Modbus master validation review | Codex | Bench Test | High | Claude FW review PASS: length-before-payload, CRC, write echo, short-frame reject. Awaiting Codex |
| SVC-007 | Presence sensor integration plan | ChatGPT | Planned | High | MTD062/MTD262 |
| SVC-008 | Web API auth and CSRF review | Codex | Planned | Critical | Relay API protection |
| SVC-009 | OTA health-check validation | Claude | Planned | High | No fixed-delay validation |
| SVC-010 | Bench test procedure | ChatGPT | Review | High | Draft ready: `engineering/09_Bench_Test_Procedure.md` — gate procedure to validate logic-engine/v3/SVC-012 before flipping `CONFIG_SVC_USE_LOGIC_ENGINE`. Covers build matrix A/B, relay safe-off, NVS migration v1/v2→v3, FOR/linger/interlock, dry-contact fallback, OTA rollback, provisioning lockout, watchdog. Non-hazardous load only. Awaiting CTO/Codex execution + sign-off |

---

## Sprint 2 — mmWave and Logic

| ID | Task | Owner | Status | Priority | Notes |
|---|---|---|---|---|---|
| SVC-011 | mmWave RS485 register mapping | ChatGPT | Planned | High | Need final register map |
| SVC-012 | Dry contact fallback mode | Claude | Review | High | mmWave S1/S2 dry-contact presence fallback when RS485 stale. Schema v3 fields `fallback_din_enabled`/`fallback_din_chan`; pure `presence_effective()` in control_logic.c (RS485 authoritative while fresh; stale→DI; else UNKNOWN). 6 host tests PASS. Active only on the gated logic path. DR-0003. Awaiting Codex |
| SVC-013 | Logic engine v0.1 | Claude | Review | High | IF/FOR/THEN pure `components/logic` (Codex patches in: fail-closed + OFF-cancels-linger). **Schema v3** adds `for_ms`+`action` (+v1/v2→v3 migration; fixed v1 rule over-read). Adapter `control_logic.c` + **review-gated integration** into control.c behind `CONFIG_SVC_USE_LOGIC_ENGINE` (default OFF; legacy stays production). 76 host tests PASS under ASan/UBSan. DR-0003. Awaiting Codex review + on-target bench before flipping the flag |
| SVC-014 | Web UI settings page | Claude | Bench Test | Medium | **Codex FINAL APPROVE 2026-07-02** (auth/CSRF/body-only, whitelist fail-closed, bounded+escaped JSON, no password in URL; P3 constant-time `str_eq_ct` fixed). `idf.py build`/`ninja` PASS + host tests PASS. Bench-ready — procedure: `engineering/10_Bench_Test_SVC-014_WebUI.md` (auth/CSRF, whitelist fail-closed, secrets not returned, password-not-in-URL, bounded body/JSON, persistence, **v5 migration `was_default` on real NVS**, provisioning lockout). Installer settings page + `POST /api/config`. Pure host-tested whitelist `components/webui/webui_settings.{h,c}` (write-whitelist EXCLUDES board_id/version/crc/provisioned/setup_password/webui_require_auth/relay state → settings can't weaken auth). Handler runs `guard_mutating` (auth+CSRF); body-only urlencoded; password never in URL; working-copy→sanitize→save→atomic swap→control_reload. GET emits installer field names (no secrets). Host tests PASS (ASan/UBSan). `idf.py build` PASS (esp32s3). **Codex FINAL APPROVE** — bench-ready, pushed. |
| SVC-015 | MQTT / CNX integration | Claude | Bench Test | Medium | Spec: `docs/40_MQTT_CNX_INTEGRATION.md`. **Phase 0: Codex FINAL APPROVE 2026-07-03 — bench-safe** (config/schema/whitelist/tests; P2 port-wrap + P3 doc fixed). `idf.py build` PASS + host tests PASS. **Phase 0 DONE (config only):** schema **v6** MQTT block (enabled/host/port/user/pass/client_id/topic_prefix/tls/allow_remote_control/command_timeout_ms); frozen `svc_config_v5_t` + **v5→v6 migration** (preserves provisioning + all fields; MQTT defaults); defaults (MQTT **off**, remote control **off**, port 1883, timeout 5000) + sanitizer (NUL-term, bool normalize, port/timeout default, topic-prefix build + scrub to `[a-zA-Z0-9_-/]`, no wildcards); Web UI POST whitelist += MQTT installer fields; `mqtt_pass` write-only (`webui_settings_is_secret()`), **never returned by GET**. Host tests +MQTT (ALL PASS ASan/UBSan); `idf.py build` PASS (esp32s3, .bin built). Pushed `e160fa5`. **Phase 1 DONE 2026-07-03 (telemetry publisher, in Review):** new `components/mqtt_bridge` — pure host-tested JSON builders (`mqtt_payloads.c`: status/io/presence/health/config_public, bounded+escaped, -1 on truncation, `config/public` leaks NO secret) + thin gated esp-mqtt client (`mqtt_bridge.c`, publish-only, LWT availability, retained state, 10 s republish). **NO command subscriber / NO relay control.** Inert unless `mqtt_enabled`; broker down ≠ fatal. Wired into `app_main` bringup_optional; `main` REQUIRES += mqtt_bridge. Host tests +11 (ALL PASS); offline strict compile clean. **Codex-fix round 1:** status now uses real `health_get()` (no more hardcoded ok/false — status agrees with health topic); telemetry gated on `provisioned && setup_password` (privileged installer config); documented that MQTT config change requires reboot (snapshot at start; live reload deferred); `.DS_Store` confirmed gitignored (not committed). Needs `idf.py build` + Codex re-confirm + bench. **Phase 2 DONE 2026-07-03 (gated command subscriber, in Review):** pure host-tested `mqtt_command.{h,c}` — bounded flat-JSON parser (no alloc), 10-gate remote-control check (spec §7), ACK builder. Subscribes to `<base>/cmd` ONLY (no wildcards); `relay_set` executes via the SAME `relay_set()` service path as the Web UI, and ONLY after ALL gates pass; `ping`/`config_reload` need only a connection; `scene` → unsupported. **Remote control OFF by default** (relay_set rejected unless `mqtt_allow_remote_control`, provisioned, connected, in-range, no fault, not stale). Every command gets a bounded ACK on `<base>/cmd_ack`; bad JSON → `bad json` ACK. **Codex-fix round 1:** P1 gate #10 now enforced via new `control_remote_output_allowed()` (relay_set → `REJ_FAILSAFE` during blanket safe-off); reject retained + chunked commands (single complete event only); parser overflow guards + symmetric stale (future ts) + strict single-object parse (boundary keys + value delimiters). Host tests +26 (ALL PASS); `idf.py build` PASS. **BENCH PASS 2026-07-03** on real HW + Mosquitto (`engineering/11_Bench_Test_SVC-015_MQTT.md` §1–§8): remote-control off-by-default rejects; enabled relay_set works + visible in Web UI; retained/chunked/bad-JSON/oversized/stale rejected; **presence-stale + fault-latched override remote relay_set (gate #10 confirmed)**; standalone unaffected when broker down. Awaiting Codex re-confirm of the `control.c` gate-#10 diff to close. Per-rule OFF-interlock arbitration = future refinement. |

---

## Sprint 4 — Multi-target HAL (KinCony first)

| ID | Task | Owner | Status | Priority | Notes |
|---|---|---|---|---|---|
| SVC-021 | HAL interface + audit + migration plan | Claude | Review | High | `components/svc_hal/include/hal.h` + skeletons + `docs/30_HAL_ARCHITECTURE.md`. Interface only, nothing wired. Key finding: KinCony IO = I2C PCF8574 expander -> mask-oriented HAL. **Codex-fix:** removed the stale duplicate proposed-v0 API from `hal.h` (was HAL_MAX_RELAY=16 + `hal_relay_get_count()`, conflicting with the implemented `hal_board.h` HAL_MAX_RELAY=32 + `hal_relay_count()`); `hal.h` now just `#include`s `hal_board.h` (single contract). Doc symbol table updated. **Codex-fix:** renamed local component from `hal` to `svc_hal` to avoid shadowing ESP-IDF internal `hal/...` headers. Awaiting CTO/Codex |
| SVC-022 | KinCony pinout/expander map | ChatGPT | Blocked | High | BLOCKING: need KC868-A8/A16/E16 schematics (PCF8574 addrs, relay/input/RS485 maps). **Data-intake template ready:** `engineering/13_KinCony_SVC-022_Data_Intake.md` — fill from schematic (I2C addrs, relay/input chip-bit maps, RS485 pins, buttons/LED/buzzer, safe-off + I2C-fault evidence) → maps each value to `kincony_profiles.h`/`kincony_io_map.c`/`hal_kincony.c`. RG-K1 stays OPEN until confirmed + benched. **BACKGROUND ONLY — does NOT jump the validation queue** (bench SVC-100 doc 12 → doc 11 → doc 10 come first). |
| SVC-023 | hal_kincony impl (KC868-A8) | Claude | Review | High | SVC-CORE-001: PCF8574 pure map + I2C skeleton (bounded, fail-safe), KC868-A8/A16 profiles. RG-K1 open. Host-tested map/fault. Awaiting KinCony pinout (SVC-022) + bench |
| SVC-024 | Refactor IO services onto HAL | Claude | Bench Pending | High | **Ready for SVC-100 bench** — procedure `engineering/12_Bench_Test_SVC-024_HAL_IO.md` (§1–§7); AWAITING bench evidence/sign-off (not yet run on hardware). KinCony/esp32 = experimental/compile-only (I2C bring-up + RG-K1/SVC-022 pending). relay/dinput/rs485/button/indicator -> hal_* (policy kept). **relay DONE 2026-07-03** (1/5): `relay.c` drives via `hal_relay_set()`/`hal_board_apply_safe_state()` (logical; **HAL owns polarity** per board profile — decided w/ owner; `relay_active_high` retained for compat, superseded), bounds via `hal_relay_count()`, dropped `board.h`/`driver/gpio`; `relay.h` sizes cfg to `HAL_MAX_RELAY`; CMakeLists REQUIRES svc_hal (drop board/driver). Self-contained: other BOARD_ consumers reach board.h via dinput.h/rs485.h. Offline compile exit 0; host tests OK; parity for SVC-100 (all active-high, safe_on=0). **dinput DONE 2026-07-03** (2/5): `dinput.c` reads RAW via `hal_din_read_mask()` (batched, expander-friendly) + applies active-low/debounce in-layer; native edge-ISR **guarded `#if CONFIG_SVC_TARGET_SVC100_REVA`** (SVC-100 parity; KinCony = tick-only). `dinput.h` → `hal_board.h` (+ `board.h` added directly to the two transitive consumers control.c/webui.c); counts via `hal_din_count()`, `s_db[HAL_MAX_DIN]`; REQUIRES svc_hal (board→PRIV). Offline compile BOTH targets exit 0 (guard on+off); host tests OK; app_main comment updated. **rs485 DONE 2026-07-03** (3/5): `rs485.c` gets pins/UART via `hal_rs485_get_config()` (dropped `resolve_pins`/BOARD_RS485_*); runtime framing (baud/parity/data/stop) stays service-owned; bus id is now a neutral `uint8_t` (`rs485.h` → drop board.h); `s_buses[HAL_MAX_RS485]`; count via `hal_board_get_info()->rs485_count`; app_main `.id = 0`; REQUIRES svc_hal. Offline compile exit 0; target-neutral (no BOARD_ refs). **button+indicator DONE 2026-07-03** (4/5,5/5): **extended HAL vtable** with `led_set`/`buzzer_set`/`button_read_mask` (optional fns; dispatcher no-ops when NULL) + hal_board dispatchers; moved LED(led_strip/RMT)+buzzer(LEDC)+button-GPIO hardware into `hal_svc100` (owns HW init in `s_init`); `indicator.c`/`button.c` keep animation/debounce policy, call `hal_led_set`/`hal_buzzer_set`/`hal_button_read_mask` (now target-neutral, drop board/led_strip/ledc/driver; REQUIRES svc_hal); KinCony leaves those vtable slots NULL (no-op pending SVC-022). Offline compile all 4 files exit 0 (incl. hal_svc100 SVC-100 path); host tests OK. **All 5 IO services on HAL.** **Build-blocker fix (Codex):** `control.c` + `webui.c` no longer include `board.h` — replaced `BOARD_RELAY_COUNT`/`BOARD_DINPUT_COUNT` with `hal_relay_count()`/`hal_din_count()` (`s_off_deadline[HAL_MAX_RELAY]`; webui effective-count = HAL profile, fallback removed since HAL installs at boot); control REQUIRES += svc_hal; host-test mock `hal_driver_t` gets the 3 new NULL slots. Offline compile control.c exit 0; host tests ALL PASS. **app_main now target-neutral 2026-07-03**: dropped `board.h`; relay-cfg loop uses `hal_relay_count()`; boot config-button sampled via `hal_button_read_mask()&1` AFTER `hal_board_init()` (HAL configures the button); `main` REQUIRES drops `board`, adds `hal_kincony`. Only SVC-100-specific components left are `board` + `hal_svc100` (target-gated). Offline compile app_main.c exit 0. |
| SVC-025 | hal_svc100 (re-home board.c) | Claude | Bench Pending | Medium | **Ready for SVC-100 bench** (app_main target-neutral: boot-button via HAL, safe-off 3-layer — cover §1/§4 of doc 12; AWAITING bench sign-off). **Phase 1 DONE 2026-07-03**: app_main now brings the board up THROUGH the HAL — `hal_install()` (registers SVC-100 driver+profile) then `hal_board_init()` (runs board_init() + de-energized safe state) replace the direct `board_init()` call. `hal_install()` declared in `hal_board.h`; `main` REQUIRES += `svc_hal hal_svc100`. Behavior parity for SVC-100 (relay_init still sets polarity/safe state). IO services still use BOARD_* directly (moved in SVC-024). Offline syntax-check app_main.c exit 0; **`idf.py build` PASS** (esp32s3, part of 2026-07-03 build); host tests PASS. Pushed `073cc26`. Needs Codex review + bench (relay safe-off on cold/EN/OTA boot) before Done |
| SVC-026 | Multi-target build + OTA board-id guard | Claude | In Progress | Medium | **Board-id guard DONE**: storage.c rejects wrong-board config -> factory default + stamps CONFIG_SVC_BOARD_ID (`apply_board_guard`). **Migration completed** v1/v2/v3/v4->v5 (fixed relay-array over-read; presence->sensor[0] map). 122 host tests PASS incl. schema-size distinctness. **Codex-fix:** HAL `Kconfig` default reverted to `SVC_TARGET_SVC100_REVA` (app_main still boots the SVC-100 board path directly; a KinCony default would stamp the wrong board_id → dangerous board-guard mismatch — do not default KinCony until SVC-024/025 wire app/services through `hal_install()`/`hal_board_init()`). **Codex-fix:** migration no longer forces `was_default=true` (v2/v3/v4 preserve provisioning; contract now: migrated≠default) — needs bench confirmation (IDF/NVS-bound). **CI build matrix DONE 2026-07-02**: `.github/workflows/build.yml` now = host-tests gate → `build` matrix (`idf.py set-target <t>` + build + size). Active leg: esp32s3/SVC-100. **Per-target sdkconfig split DONE**: `sdkconfig.defaults` (target-neutral) + `sdkconfig.defaults.esp32s3` (SVC-100: 16MB QIO, octal PSRAM, USB-Serial-JTAG, `SVC_TARGET_SVC100_REVA`) + `sdkconfig.defaults.esp32` (KinCony: 4MB DIO, no PSRAM, UART console, `SVC_TARGET_KINCONY_A8`) prepared but commented out of CI. Verified: common+esp32s3 union == prior single file (+ explicit board profile). **esp32/KinCony CI leg ENABLED 2026-07-03**: added `partitions_kincony.csv` (4 MB dual-1.8 MB-OTA, fits exactly), `sdkconfig.defaults.esp32` points at it, and the `build.yml` matrix esp32 leg is uncommented (experimental/`continue-on-error` during bring-up so a failure won't block CI). SVC-024/025 HAL wiring done (all services + app_main target-neutral). First esp32 CI run FAILED on `board.c` (SVC-100 uses S3-only GPIO 40/41/47/48, absent on classic esp32). **Fix 2026-07-03**: gated `board/CMakeLists.txt` to compile `board.c` only for `CONFIG_SVC_TARGET_SVC100_REVA` — on esp32 the `board` component is header-only and board.h is never compiled (no built file includes it; services use the HAL). SVC-100 unaffected. Re-run esp32 leg; bring the next log if a different error appears. **Codex KinCony fixes 2026-07-03:** (P2a) `kincony_unpack_inputs()` now returns RAW level bits per the `hal_din_read_mask` contract — active-low applied once in the dinput service (was double-applied); host test + doc updated. (P2c) `app_main` starts RS485/presence ONLY when `hal_board_get_info()->has_presence_modbus` (SVC-100 yes; KinCony no → no forced stale failsafe). (P3) removed `HAL_CAP_BUZZER` from KinCony `.caps` (buzzer_set NULL). (P2b) hal_kincony.c banner: COMPILE-ONLY / NOT HARDWARE-READY (fail-closes on real HW until I2C bring-up RG-K1/SVC-022). Host tests PASS; app_main offline exit 0. |

---

## Sprint 3 — Hardware / PCB

| ID | Task | Owner | Status | Priority | Notes |
|---|---|---|---|---|---|
| SVC-016 | Hardware block diagram Rev A | ChatGPT | Planned | High | Power, MCU, IO |
| SVC-017 | BOM Rev A | ChatGPT | Planned | High | ESP32-S3, RS485, relay |
| SVC-018 | PCB schematic checklist | ChatGPT | Planned | High | Protection and strapping |
| SVC-019 | KiCad project structure | Claude | Planned | Medium | hardware/kicad |
| SVC-020 | Manufacturing checklist review | Codex | Planned | Medium | DRC/ERC/test fixture |

---

## Current Blockers

| Blocker | Owner | Resolution |
|---|---|---|
| Real mmWave sensor not yet received | Owner | Continue docs, firmware review, bench prep |
| ESP-IDF local build | Owner | RESOLVED 2026-07-02: `idf.py build` PASSES on the Mac (target esp32s3, xtensa-esp-elf 13.2.0, 1022/1022 steps, no errors). `svc-100.bin` ~458 KB, app partition 85% free. Host unit tests (`tests/host/run.sh`) also PASS. (CI sandbox still lacks idf.py — builds run on the workstation.) |
| Missing docs: 00_PROJECT_BIBLE, 10_SECURITY_STANDARD, 19_CODING_STANDARD | Owner/ChatGPT | RESOLVED: all three exist under `docs/` (the mandatory reading order per CLAUDE.md). |
| GitHub Actions status | ChatGPT | CI matrix live (`build.yml`): host-tests gate → `esp32s3/SVC-100` (required, GREEN) + `esp32/KinCony` (experimental/continue-on-error). esp32 leg first failed on `board.c` S3 GPIOs → fixed by gating board.c to SVC-100 (`0304e0e`) + KinCony review fixes (`7ef0c5b`). Re-check the esp32 experimental leg after the latest push; bring the log if a new error appears. |

---

## Next Command for Owner

```bash
make doctor
git status
```

Send the output to ChatGPT for CTO review.

EVT-R7F RD-176/RD-177 — Claude, 2026-12-20, branch hardware/svc100din-evt-r7f-claude. SVC-100 DIN EVT HAL target (hal_svc100din, relay keep-alive gated on control heartbeat, RTC disabled) and Wi-Fi regulatory policy (TH, 15 dBm ceiling, RG-RF1). Status: host tests pass; ESP-IDF build, Codex relay-control review, bench and RF measurement PENDING. Decision for CTO: DIN presence health policy (require_presence).

EVT-R7G — Claude (hardware/mech/DFM/BOM/safety prep), 2026-12-20, branch hardware/svc100-din-evt-r7g-claude. Firmware is owned by Codex. HANDOFF TO CODEX: docs/SVC100-HARDWARE-INTERFACE.md is the hardware-firmware interface reference; section 13 lists findings F1-F15 for firmware (not changed by Claude), section 14 lists hardware items H1-H3 awaiting decision.

EVT-R7H — Claude (hardware), 2026-12-21, branch hardware/svc100-din-evt-r7h-claude. HANDOFF TO CODEX: docs/svc100_din_evt_r7/engineering/r7_claude/r7h/RD-193_firmware_handoff.md — release blockers F1 (/api/io gate), F2 (relay_apply_safe race; likely fixed by FW-03, confirm), F3 (OTA self-test before mark-valid); F4 split F4a-f; new F16 (DIN target guard). No firmware changed by Claude. U2 = ESP32-WROOM-32UE-N4 confirmed (23/23 pins). RD-191 candidate C would make J6.7-10 NC (not merged, awaiting approval).

SCOPE DECISION 2026-12-21 (user) — SVC-100 DIN: Prototype First / Time to Market. R7H = last EVT closure round. Frozen: new features, cost reduction, LAN module redesign/W5500 (FW-06), non-trial improvements. Architecture unchanged. Target: 5 EVT units (Wi-Fi variant) after review + safety approval. CODEX priority for EVT: F16 guard (build), FW-03 SELV evidence, F1/F2/F3 (before 230 V lab), FW-05 Wi-Fi STA+provisioning and FW-07 MQTT local broker (before field pilot), confirm single MQTT contract (StayLock SVC-100-MQTT v1.1 vs docs/40_MQTT_CNX_INTEGRATION.md). F4a-f, F7-F13, F15 = future unless safety-related. See docs/svc100_din_evt_r7/engineering/r7_claude/r7h/R7H_PROTOTYPE_FIRST_PLAN.md.

EVT-R7I — Claude, 2026-12-21, branch hardware/svc100-din-evt-r7i-claude. HARDWARE INTERFACE CHANGE (merged): J6 pins 7-10 are NC (RLY1-4_CTRL no longer on the HMI cable); HMI relay LEDs D42-45/R142-145 DNP; F5 DNP so J3-8 5V FIELD is unpowered in EVT. GPIO map unchanged. CODEX: F16 target guard + regression test (docs/svc100_din_evt_r7/engineering/r7_claude/r7i/R7I_CODEX_F16.md) = EVT blocker; also F1/F3 open, F2 confirm FW-03. Note: stuck BTN from a cable fault enters provisioning (no relay effect) - add a timeout when FW-05 lands.

EVT-R7I FREEZE — 2026-12-21: hardware frozen for EVT Wi-Fi-only x5 (no new revision). CODEX items with stage (see docs/svc100_din_evt_r7/engineering/r7_claude/r7i/EVT_RELEASE_CHECKLIST.md): before 230 V lab = F16, FW-03 bench evidence, F1, F2 confirm, F3; before customer pilot = FW-05 Wi-Fi+provisioning timeout+F7 RF policy, FW-07 MQTT + F5, F6 (LAN-only broker or TLS CA), single MQTT contract, I7-1/F9 presence-sensor behaviour (profile require_presence_modbus=true blocks relays without an RS-485 sensor), F8, F15, F4a OTA disabled + F4b-e risk acceptance. Not moved to Future without evaluation (R7I_FREEZE.md s6).
