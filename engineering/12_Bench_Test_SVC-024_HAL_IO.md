# 12 — Bench Test Procedure (SVC-024/025: IO services through the HAL — parity)

Confirms that routing relay / dinput / rs485 / button / indicator through the HAL
(and app_main off `board.h`) did NOT change SVC-100 behavior. Run on a real
SVC-100 Rev A board flashed with the post-migration image. Subordinate to
`docs/00_PROJECT_BIBLE.md`, `docs/30_HAL_ARCHITECTURE.md`.

> SAFETY: bench only. **Non-hazardous loads** (status LED / buzzer / low-voltage
> lamp per relay). Do NOT connect mains or pool pumps. The goal is to prove the
> HAL migration is behavior-neutral, especially the relay safe-off path.

## 0. Preconditions
- [ ] Post-migration image built for `esp32s3` and flashed (commit ≥ `0304e0e`).
- [ ] USB-C console attached; serial log captured.
- [ ] Dry-contact switches on a couple of DI channels; a low-voltage lamp on each relay.
- [ ] `idf.py monitor` open to watch boot + event logs.

## 1. Boot + 3-layer relay safe-off (the critical parity check)
- [ ] Serial shows HAL bring-up: `hal_install()` then `hal_board_init()`; then
      `relay driver ready (4 channels)` and `safe state applied (mask=0x00000000)`.
- [ ] On cold power-on, EN reset, and OTA reboot: scope each relay coil driver —
      **no energize pulse** during power-on → firmware high-Z window; relays start
      **de-energized**. (Same as pre-migration.)
- [ ] Force a failsafe (presence stale, no fallback) → `relay_apply_safe()` drives
      all relays off via `hal_board_apply_safe_state()`; `relay_state_mask()==0`.

## 2. Relay control through the HAL (polarity parity)

`POST /api/io` is a protected mutating route — it REQUIRES auth + CSRF (never
unauthenticated relay control). Use the logged-in Web UI, or curl with the headers
(fetch a per-boot CSRF token first):

```bash
IP=192.168.x.x; PW='<setup-password>'; A="-H X-Auth-Token:$PW"
CSRF=$(curl -s $A http://$IP/api/csrf | sed 's/.*"csrf":"\([^"]*\)".*/\1/'); C="-H X-SVC-CSRF:$CSRF"
```

- [ ] `curl $A $C -X POST "http://$IP/api/io?relay=N&on=1"` energizes relay N;
      `on=0` de-energizes. (No auth/CSRF → 401/403, no actuation.) Verify the
      PHYSICAL output matches logical ON (SVC-100 = active-high) for all 4 relays —
      polarity unchanged after moving it into the HAL profile.
- [ ] `GET /api/io` (with `$A`) `relays` mask reflects the commanded state (shadow
      mask parity). NOTE: `GET /api/io` is also auth-gated.
- [ ] Relay labels/counts in `/api/io` unchanged (4 relays).

## 3. Digital inputs through the HAL (debounce + edge parity)
- [ ] Toggle each DI switch: `EVT_DINPUT_EDGE` logged with the right channel +
      level; `GET /api/io` `inputs` mask updates. Active-low channels read inverted
      correctly (active-low handled in the service, raw via `hal_din_read_mask()`).
- [ ] Debounce parity: a fast bounce on a contact produces exactly ONE edge event
      (no chatter) — same debounce window as before (`din_debounce_ms`).
- [ ] Edge latency feels immediate on SVC-100 (native ISR still wakes the sampler
      — the `#if CONFIG_SVC_TARGET_SVC100_REVA` guard keeps it).

## 4. Buttons through the HAL (`hal_button_read_mask`)
- [ ] Short-press **Config** → `EVT_BUTTON_SHORT` (arg0=0). Short-press **Reset** →
      `EVT_BUTTON_SHORT` (arg0=1).
- [ ] Long-press **Reset** (≥3 s) → `EVT_BUTTON_LONG` → factory reset path runs.
- [ ] Long-press **Config** (≥3 s) → provisioning path.
- [ ] **Boot-button provisioning:** hold **Config** during power-on → after
      `hal_board_init()` the firmware samples `hal_button_read_mask()&1` and enters
      the provisioning path (`webui_set_provisioning_button(true)`). Release + normal
      boot → normal path. (Parity with the old `board_config_button_held()`.)

## 5. Indicator LED + buzzer through the HAL (`hal_led_set`/`hal_buzzer_set`)
- [ ] LED patterns render correctly: BOOT (amber), OK (green breathe), CONFIG (blue
      blink), OTA (ramp), FAULT (red blink) — same animation as before.
- [ ] Buzzer beeps on the expected events (fault beep, button feedback) at the right
      frequency/duration/count.
- [ ] LED/buzzer HW is initialized by the HAL at `hal_board_init()` (serial: no
      `indicator` LED/buzzer init errors; `indicator: started`).

## 6. RS485 / Modbus / presence still work (SVC-024 rs485)
- [ ] RS485-A opens (`bus 0 open (uart1, 9600 baud)`); presence polls the mmWave /
      Modbus slave; `EVT_PRESENCE_CHANGED` / `EVT_PRESENCE_STALE` as expected.
- [ ] Pull the sensor → stale → failsafe (per §1). Reconnect → recovers.

## 7. End-to-end control parity
- [ ] Configure rule: presence PRESENT → relay 0 ON, 30 s linger. Verify presence
      drives relay 0 exactly as before (ON on presence, OFF after linger).
- [ ] DI-triggered rule fires on the right edge.

## 8. Decision gate (SVC-024/025 → Done)
- [ ] §1 relay safe-off parity holds on all boot paths.
- [ ] §2–§5 relay/dinput/button/indicator behave identically to the pre-HAL image.
- [ ] §6–§7 RS485/presence/control end-to-end unchanged.
- [ ] `idf.py build` clean; `bash tests/host/run.sh` green.

## Sign-off
| Role | Name | Result | Date | Notes |
|------|------|--------|------|-------|
| Executor (bench) | | | | |
| Codex (review) | | | | |
| CTO (sign-off) | | | | |
