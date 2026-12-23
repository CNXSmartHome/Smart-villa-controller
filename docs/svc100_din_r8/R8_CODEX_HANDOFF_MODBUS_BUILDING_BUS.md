# R8 Firmware Handoff → Codex: Wired Server Mode (Modbus RTU Building Bus slave)

**From:** Claude (hardware). **To:** Codex (firmware owner). **Date:** 2026-12-21. **Basis:** `R8_BUILDING_BUS_PHY_REVIEW.md`, `R8_SCH_CORRECTIONS_C6.md`, `R8_CODEX_HANDOFF_BUS_MANAGER.md` v4.
**Rev D (2026-12-23, reviewer A15 disposition item 5):** MB-S9 server heartbeat + command lease (§2.1), holding 40–41, discrete input 31, input registers 72–74, IT-20…IT-24.
**Rev C (2026-12-23, reviewer disposition on `9662a90` item 10):** coil / discrete-input ranges corrected to the R8 output count (OUT1–4 SVC-100, OUT1–6 SVC-200), "Expansion present" withdrawn, variant registers 7–9 added, LAN Kit tests IT-17…IT-19 — details `a15/R8_A15_04_CODEX_HANDOFF_VARIANTS.md` (FW-MB-01…06).
**Rev B (2026-12-21, reviewer decisions on `2ddceb3`):** MB-S4/S7 widened to MB-S8 (forbidden operations); integration tests IT-11…IT-16 added; Modbus Serial Line timing.

**Status: START NOW.** Codex owns the final register map and the integration tests. The map below is the **hardware-side input and proposed structure**, not a frozen contract. Pin mapping is still not frozen (board-config only). ESP-IDF only.

## 1. Port roles
- RS-485 #1: RoomBus V1 master (unchanged).
- RS-485 #2 (Core) and #3 (Expansion): role = `FIELD_MASTER` | `BUILDING_SLAVE` | `DISABLED`, per port, NVS, set only by commissioning (USB service or authenticated MQTT). Default `FIELD_MASTER` with no devices (no TX).
- At most one port in `BUILDING_SLAVE`. A port in `BUILDING_SLAVE` **never transmits unsolicited** and never polls.
- SVC-100: choosing `BUILDING_SLAVE` on #2 disables Field A (meter/A/C/T-RH/mmWave). Configuration tool must warn (PO decision BB-O1 pending).
- Line settings: 9 600 / 19 200 / **38 400 (default)** / 115 200; 8N1 default, 8E1/8O1 selectable; slave address 1–247 (default 247 = "unconfigured"; refuse writes from the bus while unconfigured — reads allowed for commissioning).
- Wi-Fi: `wifi_enabled` setting; **Wired-only mode** = Wi-Fi radio off, MQTT off; all functions available over Modbus.

## 2. Safety rules (mandatory)
- **MB-S1** Every Modbus write becomes a **command request** to the same Control Supervisor / output policy used by MQTT and local inputs (priority: safety interlocks > local manual input > authorized room commands > automated scenes — RoomBus V1 01-system). No direct GPIO/expander access from the Modbus task.
- **MB-S2** Commands are **absolute** (ON/OFF, setpoint), never toggle.
- **MB-S3** A write the supervisor refuses (SFL locked, KA not armed, channel faulted, service lock, priority conflict) is answered with **Modbus exception 04 (Server Device Failure)** or 06 (Busy) and the reason is readable in the status block. Never fake success.
- **MB-S4** **No SFL release over Modbus** (unauthenticated bus) [proposal BB-O3, reviewer to confirm]. Fault reset only by local button or authenticated MQTT (C6 §7.4).
- **MB-S5** Building-Bus loss: if no valid request addressed to this unit for `bb_loss_timeout` (default 30 s, 0 = disabled) → apply the per-channel loss policy (hold / OFF), same mechanism as RoomBus loss. Local control continues.
- **MB-S6** Modbus task priority below the output supervisor and the RoomBus/local-control tasks; bounded processing time; a malformed/flooded bus must not delay KA_ARM or wall-switch handling (C6 FW-KA-3).
- **MB-S7** Factory reset / configuration writes over Modbus: **not allowed** (read-only diagnostics only); commissioning is USB or authenticated MQTT.

- **MB-S8 [Rev B, APPROVED] Forbidden over Modbus — refused with exception 01 (illegal function) or 02 (illegal data address), never executed:**
  - SFL release / fault reset (any form);
  - Factory Reset;
  - any **Safety Configuration**: output loss policy, bb_loss_timeout, KA/supervisor parameters, port roles, slave address, line settings, Wi-Fi enable, priority rules, trip-counter/service lock;
  - **broadcast (address 0): no action and no reply for every function code** (Modbus requires no reply; R8 additionally takes no action, writes included);
  - **reserved / user-defined / unsupported function codes** (incl. FC 08 diagnostics sub-functions that change state, FC 0x2B/0x0E device ID is read-only and optional): exception 01.
  - These settings change only via USB service or authenticated MQTT.

## 3. Proposed register map (structure for Codex to finalise)
### 2.1 [Rev D] MB-S9 — Server heartbeat and command lease
Purpose: a stuck, rebooting or duplicated server (or a LAN Kit gateway that keeps the RS-485 line busy after its TCP side died) must not keep old commands alive. MB-S5 alone only detects "no traffic"; the lease detects "no live server".
- **Heartbeat write:** the server writes holding registers **40–41 in one FC10 request**: 40 = heartbeat counter (u16, must differ from the last accepted value), 41 = server ID (1–65535, chosen by the server at start-up). FC06 to 40 or 41 alone → exception 03 (illegal data value).
- **Lease:** each accepted heartbeat starts / renews a lease of `bb_lease_s` (local config, default 10 s, range 2–60 s; read-only over Modbus, MB-S8; set by USB or authenticated MQTT). A repeated counter value does **not** renew (detects a frozen server replaying a cached frame). Address 0 (broadcast) heartbeats are ignored.
- **Ownership:** while a lease is active, a heartbeat with a different server ID → exception 06 (busy), lease unchanged, event logged. A new ID is accepted only after the lease has expired (single active server; gateway multi-client case IT-19).
- **Command gating:** every command write (coils FC05/0F, holding 0–21 FC06/10) is accepted only while the lease is active and the request arrives after the heartbeat that opened it; otherwise exception 04 with refusal reason `LEASE_EXPIRED` (input register 51). Reads never need a lease. Commands remain absolute (MB-S2).
- **Expiry:** when the lease expires (no accepted heartbeat for `bb_lease_s`) → apply the per-channel loss policy of MB-S5 immediately (hold / OFF, same mechanism), drop pending Modbus commands, log `BB_LEASE_EXPIRED`, clear discrete input 31. Local inputs, Wi-Fi/MQTT (if enabled) and hardware safety are unaffected. MB-S5 `bb_loss_timeout` stays as the outer "no traffic" timer.
- **Boot:** no lease after reset; outputs follow the boot/loss policy until the first heartbeat + command. A lease is never restored from NVS.
- **Status:** discrete input **31** lease active; input registers **72** lease remaining (0.1 s), **73** active server ID, **74** `bb_lease_s`.
- **Priority:** lease handling runs in the Modbus task (MB-S6); expiry must be detected by a timer, not by the next frame.

Addressing: 0-based protocol addresses. Function codes: 01/05/0F coils, 02 discrete inputs, 03/06/10 holding, 04 input registers. 32-bit values = two registers, high word first (document it). All units listed.

### 3.1 Coils (FC01/05/0F) — command requests
| Addr | Name | Notes |
|---|---|---|
| 0–3 / 0–5 | OUT1–OUT4 command (SVC-100) / OUT1–OUT6 (SVC-200) | [Rev C] addresses 4–7 on SVC-100 and 6–7 on SVC-200 → exception 02 (R8 has no output expansion) |
| 16 | Scene/room "all off" request | goes through supervisor |
| 17 | DND request / 18 MUR request | mutually exclusive (RoomBus V1 04-firmware) |

### 3.2 Discrete inputs (FC02) — actual state
| Addr | Name |
|---|---|
| 0–3 / 0–5 | OUT1–4 / OUT1–6 **actual** (readback), not the command [Rev C ranges as coils] |
| 16 | Keycard present |
| 17–20 | Wall DI 1–4 |
| 24 | SFL tripped (locked) · 25 KA armed · 26 service lock · 27 reserved [Rev C: "Expansion present" withdrawn] |
| 28 | Wi-Fi enabled · 29 RoomBus OK · 30 Field bus OK · 31 [Rev D] server lease active |

### 3.3 Input registers (FC04) — sensors, energy, status
| Addr | Name | Unit / scale |
|---|---|---|
| 0 | Device type (100 = SVC-100, 200 = SVC-200) | — |
| 1–3 | Firmware major/minor/patch | — |
| 4–5 | Uptime | s (u32) |
| 6 | Map version | — |
| 7 / 8 / 9 | [Rev C] variant (0 Standard, 1 Lite) / raw MODEL_ID1:0 (0–3) / output count (4 or 6) | — |
| 10–11 / 12–13 | Water pulse 1 / 2 count | u32 |
| 20–21 | Energy import | 0.01 kWh (u32) |
| 22 / 23 / 24 | Voltage / current / power | 0.1 V / 0.01 A / 1 W |
| 30 / 31 | Temperature / humidity | 0.1 °C (s16) / 0.1 %RH |
| 32 | mmWave presence (0 none / 1 present / 2 unknown) | — |
| 33 | **Occupancy** (0 VACANT … per RoomBus V1 room states; UNKNOWN on sensor failure — never inferred vacant from absent motion) | enum |
| 40 | A/C state (0 off / 1 on / 2 fault / 3 unknown) | enum |
| 41 / 42 | A/C mode / fan | enum |
| 43 / 44 | A/C setpoint actual / room temp from A/C | 0.1 °C |
| 50 | Active alarm bitmap (SFL, driver fault, readback mismatch, UV, bus loss, sensor offline, meter offline, A/C offline) | bits |
| 51 | Last refusal reason (MB-S3) | enum |
| 52 | SFL trip count (24 h) | — |
| 53 | 24 V rail (V24_SENSE) | 0.1 V |
| 60–63 | Building Bus stats: rx frames, CRC errors, exceptions sent, last-master-seen age | counters / s |
| 64–67 | RoomBus stats; 68–71 Field bus stats | counters |
| 72 / 73 / 74 | [Rev D] lease remaining / active server ID / bb_lease_s | 0.1 s / — / s |
| Each sensor block | value + "valid" bit + age (s) | stale data must be flagged, not repeated as fresh |

### 3.4 Holding registers (FC03/06/10) — setpoints and room-level requests
| Addr | Name | Notes |
|---|---|---|
| 0 | A/C power request | absolute |
| 1 / 2 / 3 | A/C mode / fan / setpoint request | limits enforced by driver |
| 10 | Room state request (from PMS via HA) | only states allowed by policy |
| 20–21 | Time sync (Unix s, u32) | writes RTC PCF85063A when Wi-Fi/NTP is off |
| 30 | bb_loss_timeout | **[Rev B] moved to input registers (read-only)**; writing it over Modbus is forbidden (MB-S8) |
| 40–41 | [Rev D] heartbeat counter / server ID — FC10 only, both together (MB-S9) | lease control |
- Reserved ranges for future devices; unknown address → exception 02.

## 4. Integration tests (Codex)
| ID | Test |
|---|---|
| IT-1 | Host tests: RTU framing, CRC, 3.5-char gap at every baud, address filter, broadcast (addr 0) **ignored for writes** [proposal], exceptions 01/02/03/04/06 |
| IT-2 | Safety parity with MQTT: for each C6 state (SFL locked, KA not armed, readback mismatch, service lock, priority from local switch) Modbus write is refused with the same reason MQTT gets; output never changes |
| IT-3 | Coil write → actual discrete input follows within the supervisor window; command ≠ actual exposed |
| IT-4 | Building-Bus loss policy: hold/OFF per channel after timeout; local control unaffected |
| IT-5 | Flood/malformed traffic on the Building Bus does not delay KA_ARM (≤ 5 ms cycle) or wall-switch response |
| IT-6 | Port role switching via commissioning only; SVC-100 warning when Field A is lost; no TX in BUILDING_SLAVE unless addressed |
| IT-7 | Wired-only mode: Wi-Fi off; HA (pymodbus / HA `modbus` integration) controls and reads all blocks over USB-to-RS485 |
| IT-8 | Multi-unit: 20 and 32 simulated slaves with unique addresses on one bus; duplicate-address detection report |
| IT-9 | Bench with real hardware (EVT, after review gate): T1–T10 of the physical-layer plan; latency p50/p95/p99 |
| IT-10 | Sample Home Assistant `modbus:` YAML for one SVC-200 room, delivered with the map |
| IT-11 [Rev B] | **Unauthorized writes:** every MB-S8 target (SFL release, factory reset, each safety-config item, address/line/role, Wi-Fi) → exception, state unchanged, event logged; writes while address = 247 (unconfigured) refused |
| IT-12 [Rev B] | **Broadcast:** address 0 with FC 05/06/0F/10 and all read FCs → no reply, no state change, counter incremented |
| IT-13 [Rev B] | **Duplicate address:** two units with the same address on one bus → collision detected (CRC errors / overlapping replies) and reported by diagnostics on both; commissioning tool refuses duplicate assignment |
| IT-14 [Rev B] | **Bus flooding:** continuous valid and invalid frames at 115 200 baud for ≥ 1 h → KA_ARM cycle ≤ 5 ms held, wall-switch latency unchanged within its bound, RoomBus polling unaffected, no watchdog reset |
| IT-15 [Rev B] | **Modbus Serial Line timing (Modbus-IDA Serial Line spec V1.02):** frame end = silence ≥ 3.5 char; inter-character gap > 1.5 char → frame discarded; for baud > 19 200 use fixed t1.5 = 750 µs and t3.5 = 1.750 ms; response turnaround and first-byte delay measured at 9 600 / 19 200 / 38 400 / 115 200; parity/stop-bit framing (2 stop bits when no parity, if configured to spec) |
| IT-20 [Rev D] | Lease basic: no heartbeat → every command write refused (exc 04, LEASE_EXPIRED); heartbeat → commands accepted; stop heartbeat → loss policy applied at bb_lease_s ±10 %, detected without further frames |
| IT-21 [Rev D] | Frozen server: same counter repeated every second → lease expires on time; FC06 to 40 alone → exc 03 |
| IT-22 [Rev D] | Two servers: second server ID during an active lease → exc 06, first keeps control; after expiry the second can take over |
| IT-23 [Rev D] | Gateway path (LAN Kit): kill the TCP client while the gateway keeps polling reads → lease expires (reads do not renew it) |
| IT-24 [Rev D] | Reset during an active lease → no lease after boot, outputs per boot/loss policy until heartbeat + command; bb_lease_s write over Modbus refused (MB-S8) |
| IT-17…IT-19 [Rev C] | LAN Kit gateway path, model address ranges, single-client rule — see `a15/R8_A15_04_CODEX_HANDOFF_VARIANTS.md` |
| IT-16 [Rev B] | **Reserved / unsupported function codes:** each → exception 01; malformed lengths → exception 03 or discard per spec; no state change |

## 5. Questions back to hardware/PO
- BB-O1 SVC-100 port conflict (W1/W2).
- BB-O3 fault reset over Modbus (proposed: no).
