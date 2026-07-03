# 13 — KinCony SVC-022 Data-Intake Template (pinout / expander map)

**Status:** OPEN — awaiting KC868 schematics. **RG-K1 stays OPEN** until every value
below is confirmed from the schematic AND validated on a physical board.
**Scope:** docs/template only — NO firmware behavior change from adding this file.
Owner fills the tables from the KC868-A8 / A16 schematics; Claude then transfers the
confirmed values into the code locations mapped in §7.

## 1. Why this unblocks work
The KinCony HAL (`hal_kincony.c` + `kincony_profiles.h` + `kincony_io_map.c`) today
holds **design ASSUMPTIONS** (marked RG-K1). Until they are confirmed, KinCony is
**compile-only / not hardware-ready** — on a real board `hal_board_init()` fail-closes
(no I2C handles). Confirming this data lets us: create the I2C bus/device handles,
verify relay safe-off, map relays/inputs correctly, and close RG-K1 → real KinCony
bench + Smart Pool Villa hardware integration.

## 2. What to collect (from schematic) — KC868-A8
Fill every cell; mark "CONFIRMED (sheet/ref)" or leave "TBD".

### 2.1 I2C bus + PCF8574 addresses
| Item | Value (schematic) | Notes |
|------|-------------------|-------|
| I2C SDA GPIO | | ESP32 pin to PCF8574 SDA |
| I2C SCL GPIO | | ESP32 pin to PCF8574 SCL |
| I2C bus speed | | 100 k / 400 kHz |
| Relay PCF8574 #0 addr (7-bit) | | A0..A2 strap → address |
| Relay PCF8574 #1 addr (A16) | | |
| Input PCF8574 #0 addr (7-bit) | | |
| Input PCF8574 #1 addr (A16) | | |
| Any other expander (LED/HMI) | | if present |

### 2.2 Relay map (logical relay → chip/bit + polarity)
| Logical relay | PCF chip # | PCF bit (0..7) | Energize level | Screw terminal / label |
|---:|---:|---:|---|---|
| 0 | | | 0 or 1 | |
| 1 | | | | |
| … (up to 7 for A8, 15 for A16) | | | | |
- [ ] Relay polarity: write **0 energizes** (active-low) or **1 energizes**? → sets
      `relay_active_low` and profile `relay_polarity`.
- [ ] Idle/safe byte that guarantees ALL relays de-energized (see §5).

### 2.3 Digital input map (logical input → chip/bit + polarity)
| Logical input | PCF chip # | PCF bit (0..7) | Asserted level | Label |
|---:|---:|---:|---|---|
| 0 | | | 0 or 1 | |
| … (up to 7 for A8, 15 for A16) | | | | |
- [ ] Input active level: closed contact reads **0** (active-low) or **1**? → the
      dinput service applies this via `din_active_low` (the HAL returns RAW bits).

### 2.4 RS485
| Item | Value | Current assumption |
|------|-------|--------------------|
| UART port | | `1` |
| TX GPIO | | `13` |
| RX GPIO | | `16` |
| DE/RE GPIO (-1 if auto) | | `-1` |
| Default baud | | `9600` |
| # of RS485 buses | | `1` |

### 2.5 Buttons / provisioning
| Item | Value | Notes |
|------|-------|-------|
| Physical config/reset buttons? | Yes/No | KinCony MVP assumed **No** (`has_physical_provision_button=false` → provision via AP mode) |
| If yes: GPIO or expander bit | | maps to a `button_read_mask` impl |

### 2.6 LED / buzzer (HMI)
| Item | Value | Notes |
|------|-------|-------|
| Status LED present? type | | GPIO / WS2812 / expander bit |
| Buzzer present? drive | | GPIO / LEDC / expander bit |
| If present → wire `hal_led_set`/`hal_buzzer_set` and re-add `HAL_CAP_*` caps | | currently NULL slots, caps removed |

### 2.7 Presence / Modbus
- [ ] Does this board carry an mmWave/Modbus presence sensor? (Default **No** →
      `has_presence_modbus=false`; app_main skips RS485/presence bring-up.)

## 3. Repeat §2 for KC868-A16
Same tables; 16 relays / 16 inputs across 2 relay chips + 2 input chips.

## 4. Board-profile fields to confirm (`board_profile_t`)
| Field | A8 assumption | A16 assumption | Confirm |
|------|---|---|---|
| `relay_count` | 8 | 16 | |
| `din_count` | 8 | 16 | |
| `rs485_count` | 1 | 1 | |
| `relay_polarity` | RELAY_ACTIVE_LOW | RELAY_ACTIVE_LOW | RG-K1 |
| `has_presence_modbus` | false | false | |
| `has_physical_provision_button` | false | false | |
| `caps` | HAL_CAP_IO_EXPANDER | HAL_CAP_IO_EXPANDER | add BUZZER/LED only if wired |

## 5. Relay safe-off evidence (SAFETY — RG-K1 gate)
Must be answered before trusting any relay:
- [ ] **Power-on state of the PCF8574 outputs:** a PCF8574 powers up with all pins
      HIGH (quasi-bidirectional). Does HIGH = relay **de-energized** on this board?
      (For active-low relay drive, idle 0xFF = de-energized = SAFE.) Confirm on scope.
- [ ] The safe byte `kincony_relay_safe_byte()` (0xFF for active-low) actually
      de-energizes every relay — verify with a lamp on each channel.
- [ ] No relay chatter during ESP32 boot → I2C-ready window (scope each coil driver).
- [ ] EN reset and OTA reboot also come up de-energized.

## 6. I2C failure expectation (fail-closed)
- [ ] On any I2C NAK/timeout, the HAL returns an error → control latches a fault and
      drives `hal_board_apply_safe_state()`. Confirm the transceiver/relay board holds
      **de-energized** when I2C is unavailable (not last-state-latched dangerously).
- [ ] Bounded I2C transactions (no infinite retry) — matches the Bible "no blocking".

## 7. Where each value goes (code map)
| Data | File | Symbol / field |
|------|------|----------------|
| I2C SDA/SCL, speed, bus create | `components/hal_kincony/hal_kincony.c` | `k_init()` (create master bus + per-chip device handles — the current TODO) |
| PCF8574 relay/input addresses, chip counts | `components/hal_kincony/include/kincony_profiles.h` | `KINCONY_KC868_A8_IO` / `..._A16_IO` → `relay_addr[]`,`relay_chips`,`input_addr[]`,`input_chips` |
| Relay polarity (active-low) | `kincony_profiles.h` (IO map `relay_active_low`) + `board_profile_t.relay_polarity` | `kincony_pack_relays()` / `kincony_relay_safe_byte()` use it |
| Relay/input chip-bit layout | `components/hal_kincony/kincony_io_map.c` | `kincony_relay_locate()` (idx→chip/bit); unpack returns RAW |
| Input active-low | (service) `din_active_low` config, NOT the HAL | HAL returns raw per `hal_din_read_mask` contract |
| RS485 UART/TX/RX/DE/baud | `components/hal_kincony/hal_kincony.c` | `k_rs485_get_config()` |
| Board counts / caps / presence flag | `kincony_profiles.h` | `KINCONY_KC868_A8` / `..._A16` `board_profile_t` |
| Buttons (if any) | `hal_kincony.c` | new `button_read_mask` impl + set the vtable slot |
| LED / buzzer (if any) | `hal_kincony.c` | new `led_set`/`buzzer_set` impls + re-add `HAL_CAP_*` |

## 8. Current ASSUMPTIONS in code (to verify/replace)
```
A8  IO : relay_addr={0x24} chips=1 · input_addr={0x22} chips=1 · relay/input active_low=true
A16 IO : relay_addr={0x24,0x25} chips=2 · input_addr={0x21,0x22} chips=2 · active_low=true
RS485  : uart=1, tx=13, rx=16, de=-1, baud=9600
Profile: relay/din counts 8/8 (A8), 16/16 (A16); relay_polarity=ACTIVE_LOW; caps=IO_EXPANDER
```
All of the above are RG-K1 design guesses — do NOT trust on hardware until confirmed.

## 9. RG-K1 close criteria
- [ ] Every §2–§6 item CONFIRMED from schematic + validated on a physical KC868.
- [ ] `hal_kincony.c` I2C bring-up implemented; relays verified de-energized on
      power-on / reset / OTA / I2C-fault (§5, §6).
- [ ] Host tests for the (updated) map still pass; `idf.py build` esp32 clean.
- [ ] Bench sign-off recorded here. Only then flip KinCony from "compile-only" to
      hardware-ready and remove the compile-only banner in `hal_kincony.c`.

## Sign-off
| Role | Name | Result | Date | Notes |
|------|------|--------|------|-------|
| Data provider (schematic) | | | | |
| Executor (bench) | | | | |
| Codex / CTO | | | | |
