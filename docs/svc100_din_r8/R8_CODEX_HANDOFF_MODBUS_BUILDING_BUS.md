# R8 Firmware Handoff → Codex: Wired Server Mode (Modbus RTU Building Bus slave)

**From:** Claude (hardware). **To:** Codex (firmware owner). **Date:** 2026-12-21. **Basis:** `R8_BUILDING_BUS_PHY_REVIEW.md`, `R8_SCH_CORRECTIONS_C6.md`, `R8_CODEX_HANDOFF_BUS_MANAGER.md` v4.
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

## 3. Proposed register map (structure for Codex to finalise)
Addressing: 0-based protocol addresses. Function codes: 01/05/0F coils, 02 discrete inputs, 03/06/10 holding, 04 input registers. 32-bit values = two registers, high word first (document it). All units listed.

### 3.1 Coils (FC01/05/0F) — command requests
| Addr | Name | Notes |
|---|---|---|
| 0–7 | OUT1–OUT8 command | OUT5–8 only if Expansion present (else exception 02) |
| 16 | Scene/room "all off" request | goes through supervisor |
| 17 | DND request / 18 MUR request | mutually exclusive (RoomBus V1 04-firmware) |

### 3.2 Discrete inputs (FC02) — actual state
| Addr | Name |
|---|---|
| 0–7 | OUT1–8 **actual** (readback), not the command |
| 16 | Keycard present |
| 17–20 | Wall DI 1–4 |
| 24 | SFL tripped (locked) · 25 KA armed · 26 service lock · 27 Expansion present |
| 28 | Wi-Fi enabled · 29 RoomBus OK · 30 Field bus OK |

### 3.3 Input registers (FC04) — sensors, energy, status
| Addr | Name | Unit / scale |
|---|---|---|
| 0 | Device type (100 = SVC-100, 200 = SVC-200) | — |
| 1–3 | Firmware major/minor/patch | — |
| 4–5 | Uptime | s (u32) |
| 6 | Map version | — |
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
| Each sensor block | value + "valid" bit + age (s) | stale data must be flagged, not repeated as fresh |

### 3.4 Holding registers (FC03/06/10) — setpoints and room-level requests
| Addr | Name | Notes |
|---|---|---|
| 0 | A/C power request | absolute |
| 1 / 2 / 3 | A/C mode / fan / setpoint request | limits enforced by driver |
| 10 | Room state request (from PMS via HA) | only states allowed by policy |
| 20–21 | Time sync (Unix s, u32) | writes RTC PCF85063A when Wi-Fi/NTP is off |
| 30 | bb_loss_timeout | s; **read-only over Modbus** if MB-S7 kept |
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

## 5. Questions back to hardware/PO
- BB-O1 SVC-100 port conflict (W1/W2).
- BB-O3 fault reset over Modbus (proposed: no).
