# Review Request — SVC-024/025/026: IO services + app_main onto the HAL (multi-target)

- **Date:** 2026-07-03
- **Author:** Claude (implementer)
- **Reviewer:** Codex
- **Commits (oldest→newest):** `b94b1b8` relay · `b314eb6` dinput · `ce25b75` rs485 ·
  `8857c73` button+indicator · `c70fb88` (SVC-015 p2 + control/webui board.h drop) ·
  `0c50680` app_main neutral + esp32 CI leg · `0304e0e` board.c gate fix ·
  `7ef0c5b` KinCony review fixes (see Round 2 below).
  (SVC-015 Phase 2 in `c70fb88` was already reviewed separately — see
  `REVIEW_REQUEST_SVC-015_PHASE2.md`; this request is the HAL migration.)

## Goal
Move every IO service and app_main off the SVC-100 `board.h` and onto the target-
neutral HAL (`hal_board.h`), so a second target (KinCony/esp32) can build. **No
behavior change intended for SVC-100.**

## Per-service changes (all "policy stays in the service, HW/pins via HAL")

| Service | Change |
|---------|--------|
| **relay** | drives via `hal_relay_set()` / `hal_board_apply_safe_state()` (logical); **HAL owns polarity** (board profile) — `relay_active_high` retained for compat but superseded; bounds via `hal_relay_count()`; cfg sized `HAL_MAX_RELAY`. |
| **dinput** | RAW read via `hal_din_read_mask()` (batched) + active-low/debounce in-layer; native GPIO edge-ISR **guarded `#if CONFIG_SVC_TARGET_SVC100_REVA`** (SVC-100 parity; KinCony = 2 ms tick-only); `s_db[HAL_MAX_DIN]`. |
| **rs485** | pins/UART from `hal_rs485_get_config()` (dropped `resolve_pins`/`BOARD_RS485_*`); runtime framing (baud/parity/data/stop) stays service-owned; bus id now neutral `uint8_t`. |
| **button/indicator** | **HAL vtable extended** with optional `led_set`/`buzzer_set`/`button_read_mask` (+ hal_board dispatchers, no-op when NULL). LED(led_strip/RMT)+buzzer(LEDC)+button-GPIO hardware moved into `hal_svc100` (`hmi_init` in `s_init`). Services keep animation/debounce policy. |
| **app_main** | drops `board.h`; relay-cfg loop `hal_relay_count()`; boot config-button `hal_button_read_mask()&1` sampled AFTER `hal_board_init()`; `main` REQUIRES drops `board`, adds `hal_kincony`. |
| **control/webui** | drop `board.h`; `BOARD_*_COUNT` → `hal_relay_count()`/`hal_din_count()`; `s_off_deadline[HAL_MAX_RELAY]`; webui effective-count = HAL profile (fallback removed since the HAL installs at boot). |

## Key decisions (owner-approved) — please sanity-check
1. **HAL owns relay polarity** (per board profile). For SVC-100 all relays are
   active-high + `safe_on=0`, so this is behavior-parity; `relay_active_high` is
   now advisory. Confirm this is the intended contract.
2. **dinput native edge-ISR guarded to SVC-100.** KinCony (no per-pin IRQ) runs
   tick-only. The ISR only advanced the first sample by <2 ms vs the 2 ms tick, so
   debounced-edge timing is unchanged in practice. Confirm acceptable.
3. **KinCony HMI vtable slots left NULL** (no LED/button map until SVC-022 pinout)
   → dispatcher no-ops. `hal_buzzer_set` no-op returns SVC_OK; `hal_led_set` returns
   NOT_IMPLEMENTED; `hal_button_read_mask` returns 0 (no boot-button provisioning).

## Multi-target build (SVC-026)
- `board.c` compiled ONLY for SVC-100 (uses S3-only GPIO 40/41/47/48). On esp32 the
  `board` component is header-only; board.h is included by no built file.
- `partitions_kincony.csv` (4 MB dual-1.8 MB-OTA, fits exactly); `sdkconfig.defaults.esp32`
  points at it; `build.yml` matrix esp32 leg enabled **experimental/continue-on-error**.

## Verification
- **`idf.py build` (esp32s3): PASS** (svc-100.bin built) — after every service step.
- `bash tests/host/run.sh` → **ALL PASS** (host mock `hal_driver_t` updated with the 3
  new NULL vtable slots).
- **Offline strict compile** (`-O2 -Werror=format-truncation`, ESP-IDF stubs) of every
  changed firmware file → exit 0, including `dinput.c` BOTH targets (guard on+off) and
  the SVC-100 HMI path in `hal_svc100.c`.
- **esp32/KinCony CI leg:** first run FAILED on `board.c` S3 GPIOs → fixed by the gate
  (`0304e0e`); the esp32 build is **not verified locally** (no esp32 toolchain here) —
  the experimental leg on GitHub Actions is the check; a further error (e.g. `hal_kincony.c`
  or a managed dep) would surface there and be iterated from the log.

## Round 2 — Codex KinCony fixes (`7ef0c5b`), all applied
- **P2a (din contract):** `kincony_unpack_inputs()` now returns RAW level bits per
  the `hal_din_read_mask()` contract (SVC-100 returns raw too). Active-low is applied
  ONCE in the dinput service (was double-applied on KinCony). Host test + header doc
  updated; `input_active_low` map field is now documentation-only.
- **P2c (presence):** `app_main` starts RS485 + `presence_start()` ONLY when the HAL
  profile advertises `has_presence_modbus` (SVC-100 yes; KinCony no → no forced stale
  failsafe on a board without mmWave).
- **P3 (buzzer cap):** removed `HAL_CAP_BUZZER` from both KinCony profiles (buzzer_set
  slot is NULL); SVC-100 keeps it.
- **P2b (compile-only):** `hal_kincony.c` header banner marks it COMPILE-ONLY /
  NOT-HARDWARE-READY — I2C bring-up is a stub, so a real KinCony fail-closes (reboot
  loop = safe) until RG-K1/SVC-022. The esp32 CI leg only proves it compiles.

Verify: host tests ALL PASS (KinCony raw-unpack test updated); app_main offline exit 0.

## Please focus on
- Relay **safe-off parity**: `relay_apply_safe()` → `hal_board_apply_safe_state()`
  (atomic all-off) + shadow=0; boot still de-energizes in 3 layers (hal_board_init →
  relay_init → control).
- dinput debounce correctness after routing reads through the batched HAL mask.
- The HAL vtable extension (optional fns, NULL-safe dispatch) and hal_svc100 owning the
  HMI init/unwind.
- Anything that could change SVC-100 runtime behavior (goal was strict parity).
