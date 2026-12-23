# R8 Firmware Handoff → Codex: Configurable RS-485 Bus Manager + Device Driver Architecture

**From:** Claude (hardware). **To:** Codex (firmware owner).
**Date:** 2026-12-21.
**Basis:** `R8_ARCHITECTURE_DECISIONS.md` Draft v4 + `R8_V5_REVIEW_RESPONSE.md` Draft v5 (v5 wins where they differ).

**Status (v4, 2026-12-21, after independent review of `a66545a`): START NOW — rules below updated by `R8_SCH_CORRECTIONS_C6.md` (wins over v5 where they differ):**
- SFL powers up **INHIBIT**; firmware releases it (GPIO35 FLT_REL) only after the boot checks; **NVS safety partition** with ARMED/DISARMED/TRIP/RELEASE records; **fail-locked** on ARMED-without-DISARMED, CRC failure or inconsistent readbacks.
- KA_ARM every **5 ms**, t_W 25 ms; **KA_KILL_N = GPIO37** (drive low to drop both paths at once).
- Expansion is armed by **two pulse lines** (KA_PULSE1/2), not KA levels; TCA6416A RESET# is **no longer tied to KA** (local power-on reset) → init the TCA6416A **before** arming.
- RoomBus = **CNX RoomBus V1** exactly as `docs/02-roombus.md` of SVC-200-development-starter.zip (SHA-256 3c4a51d6…c787); port the 9 Python vectors; do not change the wire protocol.

_Previous status:_ **Status (v3, 2026-12-21, after independent review of Draft v4 `3cb7b4a`: ACCEPT WITH CHANGES): START NOW** — Bus Manager, **RoomBus V1 codec, event queue, ACK/de-duplication**, device drivers and host-side unit tests. v3 fixes: OUT5–8 are on **TCA6416A** (v2 wrongly said TCA9555); brown-out protection is **hardware-first**; RoomBus = CNX RoomBus V1 (not Modbus RTU), RCU = master; System Fault Latch rules.

_Previous status (v2):_ START NOW — Bus Manager, Device Driver Architecture and **host-side unit tests** may be developed in parallel with hardware. The **hardware pin mapping is NOT frozen**: every pin, UART number and expander address must come from a board-config layer (Kconfig / board header), never hard-coded in the bus or driver code. (v2 text, superseded by §4: RoomBus link layer was not frozen pending the SVC-200 spec.)

## 1. Target
- ESP32-S3-WROOM-1-N8, ESP-IDF only.
- Console and flashing on USB-Serial-JTAG.
- 3 UARTs are used for RS-485 (UART1 RoomBus, UART2 Field A, UART0 Field B on SVC-200, remapped through the GPIO matrix to 38/39/40 — never GPIO43/44).
- RS-485 half-duplex with **DE driven by the UART RTS** (`UART_MODE_RS485_HALF_DUPLEX`). DE is pulled low (receive) at reset.

## 2. Bus Manager requirements
1. **Three independent bus instances:** RoomBus, Field A, Field B. Field B exists only when the Expansion is detected (EXP_DETECT_N).
2. Per-bus configuration (persisted in NVS, validated on load):
   - baud 1 200–115 200;
   - parity N/E/O;
   - stop bits 1/2;
   - protocol;
   - inter-frame gap;
   - default response timeout and retries.
3. Per-device configuration:
   - bus assignment (A or B);
   - driver id;
   - address;
   - register map / profile;
   - polling interval;
   - response timeout;
   - retries;
   - enabled flag.
4. **Validation rules:**
   - all devices on a bus share compatible line parameters;
   - **Modbus addresses unique per bus**;
   - one protocol family per bus unless the driver declares tested coexistence;
   - reject the configuration, keep the last good one, and raise an alarm.
5. **Fault containment:**
   - one FreeRTOS task (or an equivalent isolated scheduler) per bus;
   - all I/O with timeouts;
   - per-device offline state with exponential back-off.
   - A timeout or fault on one device or bus **must not block** another bus, RoomBus, output control, the keep-alive task or **wall-switch local control**.
6. Statistics per bus and device: frames, CRC errors, timeouts, last-seen. Exposed over MQTT/RoomBus diagnostics.
7. Polling scheduler: per-device interval, priority for write commands (e.g. an A/C setpoint), and rate-limiting of writes.

## 3. Device driver architecture
- Driver interface:
  - `probe`, `poll`, `write`, `decode`;
  - a scaling/units table;
  - limits;
  - the protocol it needs;
  - a coexistence declaration.
- Initial drivers:
  - generic Modbus RTU (register map from config);
  - electricity meter (first model TBD);
  - Modbus A/C (first model TBD);
  - RS-485 T/RH sensor;
  - RS-485 mmWave presence (optional);
  - RS-485 curtain motor (Modbus or proprietary — proprietary only with a test record).
- Drivers are versioned and listed with a **test record** before they are allowed in a field configuration.

## 4. RoomBus — CNX RoomBus V1 [v3: reviewer decision on Draft v4]
- **Baseline = CNX RoomBus V1** from `SVC-200-development-starter.zip` (2026-12-15): `docs/02-roombus.md`, `prototype/roombus.py`, `tests/test_roombus.py` (reviewer re-ran: 9/9 PASS).
- **Modbus RTU does not replace RoomBus.** The earlier Modbus-RTU RoomBus proposal (architecture v3 §4.4 / handoff v1–v2) is **withdrawn**.
- **RCU = Master** of each room's RoomBus (original architecture).
- Start now:
  - RoomBus **codec** ported from the V1 spec/prototype (frame, CRC, addressing as specified there);
  - **event queue** (bounded, with priorities; output/wall-switch events never wait behind field polling);
  - **ACK / retry / de-duplication** as specified in V1 (sequence numbers or equivalent);
  - port `tests/test_roombus.py` vectors to host-side C unit tests; the ESP-IDF codec must pass the same 9 vectors.
- Physical layer: UART1 via board-config, RS-485 half-duplex, DE by RTS. Bus-loss timeout and per-channel bus-loss policy (hold/OFF) stay.
- Note: Claude (hardware) has not yet received the zip; hardware reconciliation (baud, termination at the master end, DE timing, which board is the RCU) follows in the architecture doc. If the V1 spec and the hardware disagree, report to the reviewer — do not change either silently.

## 4a. Host-side unit tests (required with the first PRs)
- Configuration validator: incompatible line parameters, duplicate Modbus addresses, mixed protocol families, out-of-range values -> rejected, last-good kept.
- Modbus RTU framing/CRC, timeouts, retries, back-off, inter-frame gap (simulated UART) — **Field Bus A/B only**.
- RoomBus V1 codec: the 9 reference vectors + malformed frames, duplicate frames (dedup), lost ACK (retry).
- Fault containment: a stalled/timeout device on Field A must not delay Field B, RoomBus or the wall-switch handler beyond a defined bound.
- Output supervisor: state machine of §5 below, incl. SFL, start-up sequence and back-off, with a simulated expander/driver.
- Driver test records: each device driver ships with a recorded-frame test vector set.

## 5. Output policy (architecture Draft v5: `R8_V5_REVIEW_RESPONSE.md` §2, §6; v4 §6.2 / §7)
Hardware facts:
- Drivers: TPS4H160B on Core (OUT1–4, INx = OUTx_CMD GPIO AND KA_EN1) and Expansion (OUT5–8, INx = **TCA6416A** output AND KA_EN). THER = HIGH (driver latch-off).
- Two monostables (KA_EN1 logic path, KA_EN2 rail path), both triggered by KA_ARM, both cleared in **hardware** by PG_3V3, PG_24V (24 V UV) and the **System Fault Latch (SFL)**.
- **Brown-out protection is hardware-first** (PG_24V / PG_3V3 clear KA). Firmware V24_SENSE only reports/logs; it is never the protection.

Rules:
- **FW-KA-1** KA_ARM is toggled in software by the supervisor task only (never LEDC/RMT/timer), only when in that cycle: control loop alive; I²C OK within timeout; output readback == command; FAULT_N high; KA_EN1 == KA_EN2; rail readback == expected.
- **FW-KA-2** Any failure → stop KA_ARM (hardware turns all outputs OFF ≤ ~100 ms). Re-arm back-off ≥ 2 s, max 3 attempts, then treat as SFL event.
- **FW-SFL-1** SFL clear (GPIO35 FLT_CLR ≥ 10 ms pulse) only after an **authorised reset**: local service button held ≥ 2 s **or** an authenticated, role-checked remote command; and FAULT_N high with outputs off. Never automatically, never on command toggle, never on boot.
- **FW-SFL-2** Every SFL trip is written to **NVS** with time and cause. On boot, if a record is present, do **not** arm KA until an authorised reset (covers power cycle, where the hardware latch is lost).
- **FW-OUT-1** Start-up sequence (v5 §6.1): Core I²C only (TCA9555 0x24, PCF85063A 0x51) → check all readbacks 0 and SFL_OK → NVS SFL check → arm KA → after KA_EN up, init **TCA6416A (0x20)**: write output regs 0, then set direction → add Expansion to the health check → restore outputs.
- **FW-OUT-2** OUT5–8 are on the **TCA6416A** (not TCA9555). TCA6416A RESET# = KA_EN: whenever KA drops it resets to inputs → re-initialise after every re-arm. I²C failure → stop KA, bus-clear (9 SCL), re-init.
- **FW-OUT-3** Compare readback ≥ 5 ms after an ON command and ≥ 20 ms after an OFF command (driver delay, freewheel diode decay).
- **FW-OUT-4** Restore/turn-on staggered ≥ 150 ms between channels (coil inrush, PSU sizing).
- No 'hold through reboot', no keep-alive bypass; outputs OFF during reboot/OTA, restored by policy after boot.
- Wall switches (Core TCA9555 0x24 + INT) are handled locally, independent of Wi-Fi, RoomBus and the field buses.

## 6. Board-config items (not frozen — never hard-code)
UART/GPIO map, FLT_CLR (GPIO35), optional DIAG_EN (GPIO36), I²C addresses (TCA9555 0x24, TCA6416A 0x20, PCF85063A 0x51), TCA9555 bit map (keycard, DI1–4, readback OUT1–4, KA_EN1, KA_EN2, PG_24V, PG_3V3, SFL_OK, rail readback, service button), TCA6416A bit map (OUT5–8 cmd, readback, rail readback).

## 7. Open questions back to hardware
- Pin map freeze (after schematic gate).
- Which board is the RCU in each product configuration (from RoomBus V1 reconciliation).

## 8. v4 rules (from `R8_SCH_CORRECTIONS_C6.md` §2, §6, §7) — these override §5 where they differ
- **FW-SFL-0** Power-on: SFL is tripped by hardware. Release (GPIO35 ≥ 10 ms pulse) only after: NVS safety records valid (dual copy, CRC, sequence); last record DISARMED_CLEAN or DISARMED_POWERFAIL (SFL_OK = 1) with no unreleased TRIP; readbacks OFF; IN_ANY = 0; rail readback OFF; Expansion KA_EN1x/2x = 0; **CLR proof test passed** (toggle KA_ARM 50 ms while SFL tripped → KA_EN1 = KA_EN2 = 0).
- **FW-SFL-1** Otherwise **LOCKED** until an authorised reset (local button ≥ 2 s, or authenticated + role-checked remote command; logged). 3 trips in 24 h → service lock: local button only.
- **FW-SFL-2** Records are written **before** the action: ARMED before the first release; TRIP immediately on SFL_OK falling; DISARMED_POWERFAIL on PG_24V falling (≈ 200 ms hold-up); DISARMED_CLEAN on orderly stop/OTA.
- **FW-SFL-3** After every release: supervised re-test — restore channels one at a time, ≥ 150 ms apart, watch FAULT_N; FAULT_N high after a rail cut is **not** proof the cause is gone.
- **FW-SFL-4** Factory reset erases configuration only; the safety partition is kept; the board stays LOCKED after a factory reset.
- **FW-KA-3** KA_ARM toggled every 5 ms by the supervisor only; mismatch (readback vs command, written TCA6416A output register vs its input-port read, GPIO intended vs read level, KA_EN1 ≠ KA_EN2, rail readback) → **KA_KILL_N low immediately**, TRIP record, LOCKED.
- **FW-OUT-5** Readback filter: 20 ms only right after an OFF command; otherwise compare every cycle.
- **FW-RB-1** RoomBus V1 master: bounded polling scheduler (switches first), one outstanding transaction, offline back-off, dedup by UID + boot_id + event_id, persist before ACK where durable delivery is needed, absolute LED/actuator commands only, boot_id unique per reboot.
- Board-config additions: GPIO35 FLT_REL, GPIO37 KA_KILL_N, TCA9555 bit IN_ANY (replaces PG_3V3), TCA6416A bits KA_EN1x, KA_EN2x, IN_ANY_x.

## 9. Schematic R8-SCH-C6-A facts (2026-12-21, `R8_SCH_REVIEW_RECORD_A.md` §5)
- GPIO37 KA_KILL_N has a board **pull-down** (killed by default): firmware drives it **HIGH** to allow arming, LOW to kill.
- KA_ARM (GPIO11): monostables retrigger on **rising** edges; toggle every 5 ms.
- GPIO35 FLT_REL: HIGH pulse ≥ 10 ms releases the SFL; refused in hardware while FAULT_N is low.
- TCA9555 0x24: P00 keycard, P01–P04 DI1–4, P05 service button, P06 IN_ANY, P07 rail readback, P10–P13 OUT1–4 readback, P14 KA_EN1, P15 KA_EN2, P16 PG_24V, P17 SFL_OK.
- TCA6416A 0x20: P00–P03 OUT5–8 command, P04–P07 OUT5–8 readback, P10 rail readback, P11 KA_EN1X, P12 KA_EN2X, P13 IN_ANY_X, P14–P17 spare. RESET̄ = Expansion local POR (not KA).

## 10. Schematic A2 facts and firmware rules the hardware analysis relies on (2026-12-21, `R8_SCH_A2_VERIFICATION.md`)
Hardware facts (no firmware change requested beyond the rules below; Codex decides implementation):
- **TPS26600 SHDN̅ = PG_24V.** RoomBus 24 V feed is OFF until 3V3 is up and 24 V UV is clear, and is cut by hardware at UV. RB_PWR_FLT stays the only RoomBus power diagnostic (IMON not connected).
- **GPIO3** now has a 10 k pull-up to 3V3 (strap defined high).
- **Hold-up is ≈ 13 ms at full 3V3 load / ≈ 50 ms at 150 mA** after PG_24V falls (bulk now 220 µF). The "≈ 200 ms hold-up" in FW-SFL-2 is **withdrawn**.
- SFL PRE̅ is now also blocked by hardware while PG_3V3 is low.

New rules:
- **FW-PF-1** The DISARMED_POWERFAIL record must be written into a **pre-erased** flash region (page program only, ≤ 3 ms). No sector erase is allowed between PG_24V falling and the record write. Re-erase the spare region at the next boot.
- **FW-KA-4** KA_ARM edges must come **only** from the supervisor loop that, in the same cycle, has read back the TCA9555/TCA6416A over I2C successfully. KA_ARM must never be driven by a free-running timer, LEDC/PWM, RMT or ISR that keeps running while the I2C task is stuck. (The hardware cannot detect an I2C hang; this rule is what makes an I2C hang fail OFF.)
- **FW-SFL-5** Assert FLT_REL only after OUT_FAULT_N has read HIGH continuously for ≥ 1 ms (avoids a PRE̅/CLR̅ overlap at a FAULT_N edge).
- **FW-RTC-1** If the RTC supercap is not fitted (EVT default), time is **invalid after every power loss** until NTP/Modbus sync; also ignore the RTC while its OS flag is set.

## 11. A3 firmware requirements (2026-12-21, `R8_SCH_A3_VERIFICATION.md`, `R8_SCH_A3_ECO_PROPOSALS.md`)
Hardware is not frozen; ECO-1/ECO-6 are proposals. The rules below are written so they are correct **with or without** those ECOs; where an ECO changes the behaviour it is stated. Codex owns the implementation; Claude does not change firmware.
- **FW-REL-1 Explicit re-arm.** Releasing the SFL is a deliberate act only after: all channels commanded OFF, all readbacks OFF, IN_ANY = 0, rail readback OFF, FAULT_N read HIGH continuously ≥ 10 ms, PG_24V = 1 and (ECO-6) PG_24V_X = 1. Then drive FLT_REL LOW ≥ 10 ms, then a single HIGH pulse of 10–20 ms, then LOW again. FLT_REL must never be left HIGH (with A2/A3 hardware a held-HIGH FLT_REL re-arms the latch by itself after a fault — see `a3/TD1_A2_release_held_fault.png`).
- **FW-REL-2 Release handshake.** After the pulse, read SFL_OK. If 0 → log RELEASE_REFUSED with the inputs read, stay LOCKED, no retry loop (max 1 retry after a new operator command). If 1 → run the FW-SFL-3 supervised re-test.
- **FW-REL-3 No automatic re-arm after 24 V UV.** On PG_24V falling: stop KA_ARM edges immediately, mark DISARMED_POWERFAIL. After PG_24V returns, do **not** resume KA_ARM; require the FW-REL-1 sequence (with ECO-1 the hardware enforces this; with A3 hardware only firmware does — `a3/TD2_A2_pg24_dip.png`).
- **FW-KA-5 KA supervisor.** KA_ARM edges only from the supervisor loop, once per cycle, after in the same cycle: TCA9555 and TCA6416A read back OK, command register = intended, KA_EN1 = KA_EN2 = expected, PG_24V = 1, no pending fault. Never from a timer/PWM/RMT/ISR. A missed check → no edge (outputs drop within t_W ≈ 17–24 ms) and KA_KILL_N LOW if the check failed (not just late).
- **FW-EXP-1 Expansion re-arm (with ECO-6).** After EXP_ARMED = 0 (PG_24V_X loss or POR): command OUT5–8 OFF, wait PG_24V_X = 1 for ≥ 100 ms, readbacks OFF, then TCA6416A P14 0 → 1 → 0. Verify EXP_ARMED = 1 on P16. Without ECO-6 (A3 hardware): on any Expansion readback/diagnostic anomaly or PG loss evidence (rail readback OFF while armed), stop KA pulses to the Expansion (KA_EN1/2 gating) and require FW-REL-1.
- **FW-PF-2 Power-fail atomic journal.** Hold-up after PG_24V falls can be as short as ≈ 1.6 ms (backfeed through Q1 + AUX load; `calc/a3_calcs_out.txt`). The safety journal must be correct if power is lost at any instant: two slots, each record = sequence number + payload + CRC + commit marker written last; a record without a valid commit marker is ignored at boot; the boot logic takes the newest valid record; the default on no valid record is LOCKED. The PG_24V record write is best-effort (page program into a pre-erased page, ≤ 3 ms) and must not be required for a safe boot. Supersedes FW-PF-1's reliance on ≈ 13 ms.
- Board-config additions if ECO-6 is accepted: TCA6416A P14 output EXP_REARM (default 0), P15 input PG_24V_X, P16 input EXP_ARMED.

## 12. A4 — SVC-X4 external 4-channel expansion: firmware preparation requirements (2026-12-21, `R8_SVC_X4_INTERFACE_SPEC.md`)
Interface spec only; no X4 hardware exists yet. Codex owns the protocol and firmware; these are requirements, not an implementation.
- **FW-X4-1 Port role.** Field A (#2) and Field B (#3) get a third role "X-Bus master" besides Field master / Building Bus slave; one role per port. RoomBus (#1) may also carry X4 nodes (limit: ≤ 2 X4 with 16 room nodes, ≤ 4 with ≤ 8). X4 never shares a segment with Modbus devices.
- **FW-X4-2 Codec.** Reuse the RoomBus V1 frame, CRC, addressing and single-outstanding-transaction scheduler; add the X4 device class with messages X4_INFO, SESSION_OPEN, ARM_REQUEST/ARM_CONFIRM, OUTPUT_SET (absolute, sequence, TTL), STATUS, TRIP_CLEAR (spec §4). No broadcast, no unsolicited X4 TX, no command replay.
- **FW-X4-3 Provisioning and numbering.** Explicit binding {port, address 1–15, UID}; unknown/duplicate → never armed. Global output number = core_outputs + 4·(n−1) + k (by address, not discovery order).
- **FW-X4-4 Session and re-arm.** Session = Core boot_id + random nonce. Any session change, T_COMM expiry (3 × polling interval, ≥ 100 ms), CRC/sequence errors above threshold, or local trip → X4 TRIPPED, command register cleared, timers cancelled. Re-arm only by ARM_REQUEST + ARM_CONFIRM (≥ 50 ms apart) → X4 MCU generates one release edge; outputs stay OFF until a fresh OUTPUT_SET. **No automatic restore of previous outputs, on X4 or on the Core, after comm loss, Core reset, X4 reset or power return.**
- **FW-X4-5 Local keep-alive on X4.** The X4 MCU toggles its local KA line only after a valid OUTPUT_SET for the current session within T_COMM; never from a free-running timer/PWM (same rule as FW-KA-5).
- **FW-X4-6 Timer engine (Core and X4, identical semantics).** On delay, Off delay, Pulse, Sequential start (≥ 150 ms between channels, across Core + all X4 after any ARM or group ON), Auto-off, Interlock (groups, at most one ON, dead-time). Priority: hardware trip > safety firmware disarm > interlock > timers > user/automation. Timers act only through the command register; they never release the SFL, never toggle KA, never survive a disarm; timer **parameters** persist, timer **state** never persists.

## 13. A4 common platform (SVC-100 4CH / SVC-200 6CH, 6M, two PCBs): firmware requirements (2026-12-21, `R8_SCH_A4_ECO_DISPOSITION.md`, `R8_SCH_A4_FMEA.md`)
Hardware facts Codex can rely on (A4 schematic, not frozen):
- ESP32 pins unchanged from A3 except **pin 24 → OUT5_CMD** and **pin 29 → OUT6_CMD** (were EXP_DETECT_N / IO36_SPARE; J_EXP 2×9 no longer exists). OUT5/6 exist as GPIOs on both variants; on SVC-100 there is no driver behind them.
- TCA9555 #1 @0x24 = A3 map unchanged. **TCA9555 #2 @0x25** **[A16 correction, IR-A15-01]** **the strapped address is 0x21** (A2 = A1 = GND, A0 = +3V3); bit map below is correct; see `a16/R8_A16_01_CODEX_CORRECTIVE_IOX.md` **(both variants, inputs only):** P00 OUT5_RB, P01 OUT6_RB, P02 RAIL_RB_X (rail switch B), P03 MODEL_ID0, P04 MODEL_ID1, P05 CPU_PRESENT, P06 PWR_OK, P07 PG_3V3, P10 KA_CLR, P11 RB_PWR_FLT, P12–P17 unused (configure as inputs). Shared IOX_INT_N.
- MODEL_ID (ID1,ID0): SVC-100 = (1,0), SVC-200 = (0,1); (1,1) and (0,0) are invalid. **[A16 correction, IR-A15-01]** superseded by A15: (0,0) = SVC-100 Lite, only (1,1) invalid.
- No expander has output ports. All command lines are ESP32 GPIOs with 100k pull-downs.

Requirements:
- **FW-A4-1 Re-arm sequence (reviewer ECO-6, mandatory, every configuration, after boot, any SFL trip, any UV/PG loss, CPU_PRESENT loss, KA timeout):** (1) stop KA_ARM pulses and drive KA_KILL_N LOW; (2) write all OUTx_CMD LOW (GPIO output register first); (3) read back the GPIO output registers = 0; (4) only then set GPIO direction to output (after step 2's register values are in place); (5) verify PG_24V (TCA #1 P16), PG_3V3 + PWR_OK + CPU_PRESENT (TCA #2), OUT_FAULT_N HIGH (pin 38); (6) generate one FLT_REL rising edge (LOW ≥ 5 ms, HIGH ≥ 5 ms, then LOW; RC filter τ ≈ 1 ms) — FLT_REL must be LOW at every other time; (7) verify SFL_OK = 1 (TCA #1 P17), then drive KA_KILL_N HIGH and verify KA_CLR = 1 (TCA #2 P10), KA_EN1/KA_EN2 still 0 (no KA_ARM pulses yet); (8) only now accept new commands, from OFF. A physical readback during inhibit is **not** proof that commands are cleared — step 3 is.
- **FW-A4-2 No automatic restore** of any previous output after any of the events above.
- **FW-A4-3 FLT_REL discipline:** never left HIGH; never toggled from a timer/PWM; only in step 6.
- **FW-A4-4 Variant validation at boot:** read MODEL_ID; probe TCA #2. If firmware build variant ≠ MODEL_ID, or MODEL_ID invalid, or TCA #2 not responding → stay disarmed, report HW_VARIANT_MISMATCH. On SVC-100 never drive OUT5/6_CMD HIGH (keep them outputs LOW). Production test records MODEL_ID.
- **FW-A4-5 Hold-up (ECO-8):** assume zero guaranteed hold-up; atomic journal (write-new/verify/switch pointer); keep last committed data; never promise a final power-fail record; do not cite 1.6 ms; after any reboot start safe and require FW-A4-1.
- **FW-A4-6 CPU_PRESENT/PWR_OK monitoring:** if PWR_OK or CPU_PRESENT reads 0 while armed → treat as trip (hardware already inhibited), log, run FW-A4-1 only after both return. PWR_OK reading 1 while PG_24V reads 0 → report LOGIC_FAULT (FMEA S-05), stay disarmed.
- **FW-A4-7 RoomBus power:** RB_PWR_FLT (TCA #2 P11) LOW → stop RoomBus traffic, report; SHDN follows PG_24V in hardware (no firmware control of RoomBus power in A4).
- **FW-A4-8 Rail B readback (SVC-200):** RAIL_RB_X must follow KA_EN2 like RAIL_RB; mismatch → disarm.

## 14. A5 candidate changes for firmware (2026-12-21, `R8_SCH_A5_FMEA.md`, `R8_SCH_A5_DFT_PLAN.md`)
Hardware facts (A5 candidate, not frozen; supersede §13 where different):
- **CPU presence is now active-LOW and GND-referenced** on PCB A (CPU_PRES1_N/2_N). Firmware still reads CPU_PRESENT (positive logic) on TCA #2 P05 — unchanged for firmware.
- **TCA9555 #2 additions:** P11 RB_PWR_FLT (unchanged), **P12 RAIL_OK_A, P13 RAIL_OK_B** (rail supervisors, 17.39–18.26 V). P14/P15 reserved for ECO-3R per-driver FAULT (not populated in A5). P16/P17 unused (inputs).
- **Driver enables:** OUT1–4 need KA_EN1 **and** RAIL_OK_A; OUT5/6 need KA_EN1 **and** RAIL_OK_B. RAIL_OK_x rises 0.75–1.75 ms after the rail exceeds 17.4–18.3 V.
- **KA_ARM is AC-coupled:** only rising edges trigger; the line must return LOW between pulses.
- **RoomBus power** is controlled by hardware only (eFuse UVLO, 18.61–20.60 V on / 17.10–18.92 V off). There is no firmware control in A5 (REQ-RB-1 proposed).

Requirements:
- **FW-A5-1 KA_ARM timing:** pulse HIGH ≥ 0.2 ms, LOW ≥ 1 ms, period < 15 ms (tW ~22 ms, V-3 open). **No KA_ARM rising edge within 1 ms before KA_KILL_N release, the FLT_REL edge, or any step that can raise KA_CLR.** In FW-A4-1, start KA_ARM pulses only ≥ 1 ms after KA_CLR = 1 has been read back.
- **FW-A5-2 Rail-OK monitoring:** while armed, RAIL_OK_A (and RAIL_OK_B on SVC-200) must read 1 after the blanking window. 0 → treat as a trip (hardware has already cleared the SFL), log the rail, run FW-A4-1 only after the rail is back. **Never restore the previous outputs automatically.**
- **FW-A5-3 Blanking guard:** no output ON command earlier than 10 ms after KA_EN1 = KA_EN2 = 1 (dips inside blanking are masked in hardware).
- **FW-A5-4 Boot self-test PT-07 (outputs disarmed, KA_KILL_N LOW):** drive KA_ARM/KA_KILL_N and each OUTx_CMD pair in complementary patterns and read back the GPIO input register. Any pair that reads equal → refuse to arm and report HW_LINE_SHORT. (On SVC-100, OUT5/6 lines are still tested.)
- **FW-A5-5 Arm-rate limit:** ≥ 1 s between arm attempts (ECO-7 repetitive pulse budget).
- **FW-A5-6 Variant:** SVC-100 must read RAIL_OK_B = 1 (pull-up, supervisor not fitted) and MODEL_ID = SVC-100; SVC-200 must see RAIL_OK_B follow the rail. A mismatch → HW_VARIANT_MISMATCH (extends FW-A4-4).

## 15. A6 candidate changes for firmware (2026-12-21, `R8_SCH_A6_SAFETY_ANALYSIS.md`)
Hardware facts (A6 candidate, not frozen):
- **CPU_PRESENT now also requires GND_OK** (TPS3700 ground-offset detector, trips at ≤ 0.404 V offset). TCA #2 **P16 = GND_OK, P17 = LATCH_OK** (new readbacks).
- **D-05 seen-latches:** once KA_EN1 / rail A / rail B have been valid in an armed session, any loss clears the SFL (not blanked). **Consequence: a normal disarm (stopping KA_ARM) also clears the SFL; every re-enable must run FW-A4-1 completely.**
- **Terminals T6:** J_RB1/J_RB2 → J_RB (one block, daisy on the 2nd connection); J_BUS2A/B → J_BUS2; J_BUS3A/B → J_BUS3. No firmware impact.
- RoomBus power: REQ-RB-1 **accepted with conditions** — hardware only (eFuse UVLO + current limit); stays ON on CPU loss, KA timeout, SFL trip and 3V3 loss.

Requirements:
- **FW-A6-1 Disarm = trip:** treat any intentional disarm as SFL clear; never assume outputs can resume by restarting KA_ARM; always FW-A4-1.
- **FW-A6-2 LATCH_OK / GND_OK monitoring:** LATCH_OK = 0 or GND_OK = 0 while armed → report the cause (KA lapse / rail A / rail B / ground) from the readbacks captured at the event (read TCA #2 immediately on IOX_INT_N); then FW-A4-1 only on operator/automation request, never automatically.
- **FW-A6-3 Boot check:** at boot with outputs disarmed, GND_OK must read 1 and LATCH_OK must read 1 (latches cleared because SFL_OK = 0). Otherwise HW_SAFETY_LOGIC_FAULT, stay disarmed.
- **FW-A6-4 PT-07 test drive (revised):** only with KA_KILL_N = LOW and SFL not set; drive strength 0; pulse ≤ 100 µs per line; never drive KA_ARM and KA_KILL_N HIGH together during the test.
- **FW-A6-5 Atomic command writes (prepares D-04a):** write all OUTx_CMD changes with one GPIO OUT_W1TS/OUT_W1TC register access per edge.
- **FW-A6-6 External actuator modules (SVC-X4 and later):** must keep independent hardware inhibit, local watchdog, T_COMM timeout and explicit re-arm (REQ-RB-1 condition); the Core never relies on RoomBus power removal for their safe state.

## 16. A7 candidate changes for firmware (2026-12-22, `R8_SCH_A7_ANALYSIS.md`)
Hardware facts (A7 candidate, not frozen):
- RoomBus eFuse in **circuit-breaker mode (candidate)**: on overload FLT/RB_PWR_FLT asserts after ~4 ms (typ), FET off, auto-retry ~540 ms later; firmware sees RB_PWR_FLT (TCA #2 P11) pulsing during a sustained fault.
- **GPIO banks:** OUT1–4 = GPIO4–7 (GPIO_OUT, bank 0); OUT5 = GPIO47, OUT6 = GPIO36 (GPIO_OUT1, bank 1) [VERIFY TRM register names]. A single atomic write of all six commands is **not** possible.
- J_PWR: **no loop-through** (EVT); installation guide must use external distribution.

Requirements:
- **FW-A7-1 Disarm vs trip diagnostics:** before stopping KA_ARM, firmware records "intentional disarm"; afterwards LATCH_OK = 0 with RAIL_OK_A/B = 1, GND_OK = 1, OUT_FAULT_N = 1 → log DISARM (not a fault). Any LATCH_OK = 0 without that record, or RAIL_OK_x = 0, GND_OK = 0, OUT_FAULT_N = 0 → log TRIP with the captured cause set.
- **FW-A7-2 Atomic writes re-scoped (replaces FW-A6-5):** atomic per GPIO bank; write bank 0 (OUT1–4) and bank 1 (OUT5–6) separately; never rely on cross-bank simultaneity for safety.
- **FW-A7-3 RoomBus breaker:** RB_PWR_FLT pulsing (auto-retry) → stop RoomBus traffic, report RB_OVERLOAD; no firmware control of eFuse in A7.
- **FW-A7-4 Strapping pins:** GPIO45/GPIO46 must stay unused or input/LOW at reset (GPIO45 = 1 selects 1.8 V flash). Do not assign them as outputs that could be HIGH at reset.

## 17. A8 candidate changes for firmware (2026-12-22, `R8_SCH_A8_ANALYSIS.md`)
Hardware facts (A8 engineering schematic, not frozen; no firmware change is made by Claude):
- **Output timing:** each DRV_INx has an RC filter. A command must stay HIGH ≥ 528 µs (worst corner) before the driver is guaranteed ON. OFF is reached within ≤ 60 µs. Pulses shorter than about 93 µs are rejected by hardware.
- **EN gating (RD-A8-02):** EN_A = KA_EN1 · RAIL_OK_A · SEEN_K · SEEN_A (same for B on SVC-200). If a seen-latch failed to set, the output stays off although commanded. No output is possible until the KA sequence and the rail-A rising edge have both been seen in the current SFL session.
- **3V3 OV latch (RD-A8-05):** an over-voltage on +3V3 (≥ 3.43–3.51 V) latches a crowbar and disables the buck. The board shuts down and **only a 24 V power cycle** clears it. Firmware cannot clear it and will simply lose power.
- **RoomBus eFuse MODE** is an assembly option. EVT prototypes may be built with circuit breaker (default), current-limit auto-retry or current-limit latch-off. With latch-off, RB_PWR_FLT stays asserted and only a 24 V power cycle restores RoomBus power.
- TCA maps and GPIO assignments are unchanged from A7. P14/P15 on TCA #2 remain reserved; P14 is proposed (not decided) for an ARM_SEEN_A read-back.

Requirements (proposals for Codex; reviewer to confirm):
- **FW-A8-1 Output verify timeout:** when checking an output after a command, wait ≥ 1 ms before concluding "not on". After 1 ms with output not on while EN preconditions are met → report EN_GATE_BLOCKED (possible missed seen-latch) and do not retry automatically.
- **FW-A8-2 No software glitch reliance:** do not create OUTx_CMD pulses shorter than 1 ms on purpose (they are filtered). PT-07 test pulses (FW-A6-4, ≤ 100 µs) will not reach the driver; this is intended.
- **FW-A8-3 Boot record:** if the previous shutdown was not orderly (no shutdown record) and the board restarts after a 24 V cycle, log POSSIBLE_OV_LATCH. The OV latch has no read-back in A8.
- **FW-A8-4 Low-load caution:** while ECO-3R is open, do not put the ESP32 into light/deep sleep. Field 24 V on DI inputs can push about 35 mA into +3V3; with a low 3V3 load this may trip the OV latch.
