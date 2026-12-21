# R8 Firmware Handoff → Codex: Configurable RS-485 Bus Manager + Device Driver Architecture

**From:** Claude (hardware). **To:** Codex (firmware owner).
**Date:** 2026-12-21.
**Basis:** `R8_ARCHITECTURE_DECISIONS.md` Draft v4 (§6, §7, §10–§12, §15).

**Status (v2, 2026-12-21, after reviewer decision on Draft v4): START NOW** — Bus Manager, Device Driver Architecture and **host-side unit tests** may be developed in parallel with hardware. The **hardware pin mapping is NOT frozen**: every pin, UART number and expander address must come from a board-config layer (Kconfig / board header), never hard-coded in the bus or driver code. RoomBus link layer is **not frozen** (original SVC-200 RoomBus spec not yet reconciled) — keep it behind its own interface and do not ship a wire format yet.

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

## 4. RoomBus
- Link layer per architecture §4.4 [PROPOSED]: Modbus-RTU framing, CNX register map, heartbeat, bus-loss timeout T_loss (default 5 s), per-channel bus-loss policy (hold/OFF).
- **This may change** once the SVC-200 RoomBus document is reconciled (open item O1): keep the RoomBus link layer behind its own interface.

## 4a. Host-side unit tests (required with the first PRs)
- Configuration validator: incompatible line parameters, duplicate Modbus addresses, mixed protocol families, out-of-range values -> rejected, last-good kept.
- Modbus RTU framing/CRC, timeouts, retries, back-off, inter-frame gap (simulated UART).
- Fault containment: a stalled/timeout device on Field A must not delay Field B, RoomBus or the wall-switch handler beyond a defined bound.
- Driver test records: each device driver ships with a recorded-frame test vector set.

## 5. Output policy (architecture §6.2 / §7, Draft v4)
- Output commands are `OUTx_CMD` (GPIO) / TCA6416A outputs; drivers are TPS4H160B (INx = CMD AND KA_EN in hardware).
- The **supervisor task** toggles KA_ARM in software only (never LEDC/RMT/timer) and **only** when: control loop alive, I²C transactions within timeout, output readback == command, no unexpected FAULT. Any failure -> stop KA_ARM (hardware turns all outputs OFF ≤ ~100 ms).
- I²C bus-clear (9 SCL) before re-arming after an I²C fault; expander stuck/readback mismatch is latched until service.
- No 'hold through reboot', no keep-alive bypass; outputs OFF during reboot/OTA, restored by policy after boot.
- (Previous v1 notes, still valid:) Keep the FW-03 keep-alive semantics:
  - KA_ARM pulses only while the control loop is healthy;
  - outputs OFF on stall, reset and boot.
- OUT5–8 are on a TCA9555. On I²C failure, re-initialise and force OFF.
- Brown-out: force outputs OFF below the configured V24_SENSE threshold.
- Wall switches (TCA9555 + INT) are handled locally, independent of Wi-Fi, RoomBus and the field buses.

## 6. Open questions back to hardware
- Pin map freeze (§3 of the architecture document).
- Whether the RoomBus master role (SVC-200) is in R8 scope.
