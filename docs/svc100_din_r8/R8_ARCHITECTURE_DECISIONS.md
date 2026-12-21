# SVC Family R8 — Architecture (SVC-100 Core + SVC-200 Expansion) — Draft v3

**Status:** DRAFT v3, 2026-12-21. This draft is for independent review **before Architecture Freeze**.
- No schematic, layout or order exists yet.
- **R7I stays the frozen reference.**
- **PCB fabrication: NO-GO. Energizing: NO-GO.**

**Branch:** `hardware/svc100-din-r8-claude`. v2 = `0568cd9`.

**Approval basis.** On 2026-12-21 the Product Owner + Reviewer approved the v2 direction with the changes in §1.2 (RS-485 ×3, flexible field buses, no LAN, N8 module).

**This document contains:**
- §1 Decisions
- §2 Architecture block diagram
- §3 GPIO / UART mapping
- §4 RoomBus specification
- §5 Field Bus specification
- §6 Core/Expansion interface
- §7 Output safety truth table
- §8 RS-485 protection, termination, failsafe bias and isolation boundary
- §9 Preliminary BOM and cost
- §10 Open items
- §11 Firmware handoff

Notation:
- **[PROPOSED]** = a Claude proposal not yet approved.
- **[APPROVED]** = an approved Product Owner/Reviewer decision.
- Prices are JLC/LCSC catalogue prices at qty 100, read on 2026-12-21. They are **estimates**, not quotes.

---

## 1. Decisions

### 1.1 Carried from v2 (approved direction)
| ID | Decision |
|---|---|
| D1 | System supply **24 VDC SELV** from an external certified DIN-rail PSU. **No mains on any family PCB** [APPROVED] |
| D2 | Outputs drive **coils only** (contactor coils or interface-relay coils), never loads [APPROVED] |
| D3 | Coils are driven directly from the 24 V rail. **No relays on the boards** [APPROVED]. The coil type (24 V DC contactor vs slim 24 V DC interface relay + 230 V AC contactor) is open as **D16** (§10) |
| D4 | **ESP32-S3-WROOM-1-N8** in both products. Wi-Fi, MQTT and **native USB** kept [APPROVED v3] |
| D5 | **CNX RoomBus** = the common bus of the SVC family [APPROVED] |
| D6 | **SVC-100 = Core board; SVC-200 = Core + Expansion board** [APPROVED] |
| D7 | Core PCB **4 layers** [APPROVED]. Expansion 2 or 4 layers (decided at layout) |
| D10 | IR via a **remote IR head on a cable** (Expansion) [APPROVED v2] |
| D11 | Keycard / door-contact input [APPROVED v2] |
| D12 | 4 wall-switch dry-contact inputs, with local control that does not depend on any bus [APPROVED v2] |
| D15 | RTC + supercap [APPROVED v2] |

### 1.2 New / changed in v3
| ID | Decision | Replaces |
|---|---|---|
| D8′ | **No LAN on either product.** W5500 and RJ45 removed from Core and Expansion [APPROVED v3] | v2 D8 (W5500 on Expansion) |
| D17 | **RS-485 #1 = CNX RoomBus** (communication between SVC-family devices and the server) [APPROVED v3] | — |
| D18 | **RS-485 #2 = Field Bus A** on the SVC-100 Core [APPROVED v3] | v2 "field Modbus port" |
| D19 | **RS-485 #3 = Field Bus B** on the SVC-200 Expansion. **Not dedicated to curtains**: same capability as Field Bus A [APPROVED v3] | v2 D9 (RS-485 #3 for curtain motors only) |
| D20 | Field Bus A and B are **configured independently**: baud, parity, stop bits, protocol, device address, response timeout, polling interval. Modbus RTU + proprietary protocols are supported via **tested device drivers** only. Devices on one bus must use compatible parameters. **Modbus addresses must be unique per bus** [APPROVED v3] | v2 D13 (A/C on the meter port) |
| D21 | Field devices assignable to Bus A or B: **electricity meter, Modbus A/C, mmWave presence sensor, T/RH sensor, RS-485 curtain motor**. **No separate UART for mmWave.** The presence sensor is **optional** [APPROVED v3] | v2 D14 (T/RH on I²C/UART), the mmWave UART |
| D22 | Port count: **SVC-100 = 2 × RS-485** (RoomBus + Field A); **SVC-200 = 3 × RS-485** (+ Field B) [APPROVED v3] | — |
| D23 | Bus transceivers: **±70 V fault-protected half-duplex RS-485** (TI THVD2410, VSON-8; alternative SN65HVD1781 SOIC-8) with **explicit DE control** from a GPIO (pulled down = receive at reset). The auto-direction THVD1406 from R7I is not used [PROPOSED] | R7I THVD1406 |
| D24 | Every field connector gives the field device **24 V through a resettable fuse (PTC) per port**, so a damaged sensor cable cannot take down the board [PROPOSED] | v2 5 V sensor buck (removed) |

---

## 2. Architecture block diagram

```
                       24 VDC SELV (external certified PSU, one per consumer unit)
                                    │
 ┌──────────────────────────────────┼──────────────────────── CORE (= SVC-100), 4-layer ───────────────────┐
 │  J_PWR 24V/0V ─► reverse-pol. + TVS + eFuse/fuse ─► 24V_RAIL ─┬─► AP63203 buck ─► 3V3 ─► ESP32-S3-WROOM-1-N8│
 │                                                               │                       │  (Wi-Fi, MQTT, USB) │
 │                                                               │   TLV803 ×2 (POR/BOR) ┘                     │
 │  KEEP-ALIVE: ESP32 KA_ARM ─► 74LVC1G123 monostable ─► KA_EN ──┼────────────┐ (gates ALL driver enables)    │
 │                                                               │            ▼                               │
 │  OUT1..4: ESP32 GPIO ─► high-side driver ×4 (TPS27S100, current-limited, EN=KA_EN) ─► J_OUT1..4 ─► coils   │
 │                                                               │                                            │
 │  RS-485 #1 RoomBus : UART1 ─► THVD2410 + SMAJ30CA ×2 + term/bias DIP ─► J_RB_IN / J_RB_OUT (24V,0V,A,B)  │
 │  RS-485 #2 Field A : UART2 ─► THVD2410 + SMAJ30CA ×2 + term/bias DIP ─► J_FA (24V via PTC, 0V, A, B)     │
 │  Water pulse ×2 (PCNT)  ◄─ protected DI                                                                    │
 │  I²C ─► TCA9555 (keycard DI, wall DI ×4, spare) ─► INT ─► ESP32                                            │
 │      ─► PCF85063A RTC + supercap                                                                           │
 │  SET (GPIO0), status LED, 24 V sense (ADC), OUT_FAULT_N (wired-OR from all drivers)                       │
 │  USB: native USB pads / pogo (flash, console) — no USB-C, no CH340                                         │
 │  J_EXP (16-pin) ─────────────────────────────────────────────────────────────────────────────┐             │
 └──────────────────────────────────────────────────────────────────────────────────────────────┼─────────────┘
                                                                                                │
 ┌──────────────────────────── EXPANSION (+ Core = SVC-200) ───────────────────────────────────▼─────────────┐
 │  I²C ─► TCA9555 ─► OUT5..8 IN ─► high-side driver ×4 (EN = KA_EN from Core) ─► J_OUT5..8 ─► coils        │
 │  RS-485 #3 Field B : UART0 (GPIO-matrix remapped) ─► THVD2410 + SMAJ30CA ×2 + term/bias ─► J_FB          │
 │  IR head connector : IR_TX (RMT) LED driver, IR_RX (RMT) receiver, 3V3/0V, series-R + clamp              │
 └──────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. GPIO / UART mapping (preliminary, to be agreed with Codex before the schematic)

### 3.1 UART budget
ESP32-S3 has **3 UARTs**. The console and flashing use **USB-Serial-JTAG** (native USB), so all 3 UARTs are free for RS-485.

| UART | Port | Product | Pins (GPIO matrix) | Note |
|---|---|---|---|---|
| UART1 | RS-485 #1 RoomBus | both | TX 14 / RX 15 / DE 16 | IDF `UART_MODE_RS485_HALF_DUPLEX`, RTS → DE |
| UART2 | RS-485 #2 Field A | both | TX 17 / RX 18 / DE 21 | same |
| UART0 | RS-485 #3 Field B | SVC-200 | TX 38 / RX 39 / DE 40 (via J_EXP) | **Remapped away from GPIO43/44**: ROM boot log on GPIO43 never reaches a transceiver. On SVC-100 UART0 is unused |
| — | mmWave | — | none | mmWave is an RS-485 field device (D21) |

**UART budget: 3 / 3 used on SVC-200, 2 / 3 on SVC-100.** There is no spare UART on SVC-200. That is acceptable, because the console is on USB.

### 3.2 GPIO map (ESP32-S3-WROOM-1-N8)
Usable pins: IO0–21 and IO35–48 = 36.
- **Not used for I/O:** IO19/20 (native USB), IO3/45/46 (straps), IO43/44 (U0 ROM log; left free).

| GPIO | Signal | Dir | Board | Note |
|---|---|---|---|---|
| 0 | SET button | in | Core | Boot strap. The button only pulls low = download mode when held at reset (wanted) |
| 1 | V24_SENSE | ADC | Core | Divider. Firmware brown-out threshold for coils (§7) |
| 2 | OUT_FAULT_N | in | Core | Wired-OR open-drain fault from all 8 drivers |
| 4–7 | OUT1_IN … OUT4_IN | out | Core | 100 k pull-down: OFF at reset |
| 8 / 9 | I2C_SDA / I2C_SCL | od | Core + Exp | 2.2 k pull-ups on the Core |
| 10 | IOX_INT_N | in | Core + Exp | Wired-OR INT of both TCA9555 |
| 11 | KA_ARM | out | Core | Keep-alive pulse train to the monostable |
| 12 / 13 | WATER1 / WATER2 | in (PCNT) | Core | Protected pulse inputs |
| 14 / 15 / 16 | RB_TX / RB_RX / RB_DE | UART1 | Core | DE has a pull-down |
| 17 / 18 / 21 | FA_TX / FA_RX / FA_DE | UART2 | Core | DE has a pull-down |
| 38 / 39 / 40 | FB_TX / FB_RX / FB_DE | UART0 | via J_EXP | DE pull-down on the Expansion |
| 41 / 42 | IR_TX / IR_RX | RMT | via J_EXP | |
| 47 | EXP_DETECT_N | in | Core | Pulled up on the Core, tied to 0 V on the Expansion |
| 48 | STATUS_LED | out | Core | |
| 35, 36, 37 | spare | — | — | Available on N8 (no octal PSRAM) |
| 43, 44 | not used | — | — | U0 ROM-log pins |

**GPIO count: 27 used, 3 spare (35/36/37).** v2 counted 29/31.
- Freed by v3: the W5500 (−5) and the mmWave UART (−2).
- Added by v3: DE pins (+3).

Keycard, wall DI ×4 and OUT5–8 stay on the TCA9555 expanders.

---

## 4. CNX RoomBus specification (hardware envelope + link proposal)

> **Reconciliation note.** The original SVC-200 RoomBus document has **not been provided** to this repository.
> - §4.1–4.3 (physical) are the hardware requirements this design will meet.
> - §4.4 (link layer) is a **[PROPOSED]** baseline. **If the existing SVC-200 RoomBus spec differs, the reviewer decides which one governs.** This section is then aligned to it before the freeze.

### 4.1 Physical
| Item | Value |
|---|---|
| Medium | RS-485 half-duplex, 1 twisted pair A/B + 0 V reference (+ optional 24 V pair) |
| Connector | Pluggable terminal 5.08 mm, 4-pin: **24V(opt), 0V, A, B**. Two per device (IN/OUT) for daisy chain |
| Cable | Shielded twisted pair, 120 Ω (e.g. 2×2×0.5 mm²). Shield to 0 V at **one** point (the master) |
| Topology | Linear daisy chain. Stubs ≤ 0.3 m. No star |
| Termination | 120 Ω at **both ends**. Selectable on every device (DIP), default OFF |
| Failsafe bias | At **one** node only (the bus master), selectable (DIP), ≈ 560 Ω–1 kΩ pull-up/pull-down. THVD2410 also has internal idle/open/short failsafe |
| Unit load | THVD2410 = 1/8 UL. **Design limit ≤ 32 devices per segment** (margin for long cable and EMC) |
| Rate / length | Default 115 200 bit/s, configurable 9 600–115 200. Planning length ≤ 300 m at 115 200 [to be validated in EVT] |
| Fault tolerance | A/B to 24 V or 0 V short: **no damage** (THVD2410 ±70 V + SMAJ30CA standoff 30 V > 26.4 V). Communication stops on that segment until the fault is cleared |

### 4.2 Power on the bus
- Every consumer unit has its **own 24 V PSU**. Device logic and coils are powered locally.
- The bus **24 V pin is optional**. It may power small passive devices (≤ 0.5 A per segment, fused at the source).
- It must **not** be used to feed coils of another cabinet.
- **0 V reference is always connected.**

### 4.3 Grounding and isolation
- The RoomBus is **non-isolated by design**. All SVC-family devices on one RoomBus share 0 V through the bus 0 V wire, and their PSUs are SELV.
- A RoomBus that leaves a building or crosses a separately earthed area needs an **isolated RS-485 repeater** (accessory). This is not on the boards.

### 4.4 Link layer [PROPOSED]
| Item | Proposal |
|---|---|
| Framing | **Modbus RTU** framing (8 data bits; parity/stop configurable, default 8N1), CRC-16 |
| Roles | One master per RoomBus segment (server gateway, or SVC-200 acting as room master). SVC-100 is a slave by default |
| Addressing | 1–247, unique per segment. Set at commissioning (Wi-Fi/USB/app) and stored in NVS. No DIP address |
| Data model | CNX register map per device profile: identity/version, output commands + state, input states, meter/sensor mirrors, alarms, keep-alive/heartbeat register |
| Heartbeat | The master writes a heartbeat register at ≤ 1 s. A device declares **bus-loss** after a configurable T_loss (default 5 s) |
| Bus-loss behaviour | Outputs go to the **configured per-channel policy**: hold last state (default), or OFF. **Wall-switch local control keeps working** (D12) |
| Broadcast | Address 0, write-only (e.g. "all OFF", time sync) |
| Firmware update | Not over RoomBus in R8 (Wi-Fi OTA / USB) |

---

## 5. Field Bus specification (Field Bus A on Core, Field Bus B on Expansion)

### 5.1 Hardware
- Same port design as RoomBus: THVD2410, SMAJ30CA on A and B, term/bias DIP.
- Connector: 4-pin pluggable **24V (via PTC 0.25–0.5 A hold), 0V, A, B**.
- Both ports are identical, so any field device can sit on A or B.

### 5.2 Configuration (per bus, independent) [APPROVED v3]
| Parameter | Range / values | Default |
|---|---|---|
| Baud rate | 1 200 – 115 200 | 9 600 |
| Data bits | 8 | 8 |
| Parity | None / Even / Odd | None |
| Stop bits | 1 / 2 | 1 |
| Protocol | `modbus_rtu` or one **tested proprietary driver** (e.g. a curtain-motor protocol) | `modbus_rtu` |
| Device list | per device: driver, address, register map/profile, polling interval, response timeout, retries | — |
| Response timeout | 20 – 2 000 ms per device | 200 ms |
| Polling interval | 100 ms – 3 600 s per device | device profile |
| Retries / back-off | 0 – 5, exponential back-off on repeated timeout | 2 |
| Inter-frame gap | ≥ 3.5 character times (Modbus) | auto |

### 5.3 Rules
1. All devices on one bus must use **compatible line parameters** (baud, parity, stop). The configuration tool rejects mismatches.
2. **Modbus addresses are unique per bus.** Duplicates are rejected at configuration time.
3. **One protocol family per bus**, unless a driver is explicitly tested and certified for coexistence (e.g. a proprietary curtain protocol is not mixed with Modbus on the same bus).
4. Only **tested device drivers** are allowed. A driver = protocol + register map + scaling + limits.
5. **Fault containment**:
   - each bus runs in its own task with its own timeouts;
   - a timeout or fault on one bus, or on one device, **must not block** the other bus, the RoomBus, the outputs or the wall-switch local control;
   - a faulty device is marked offline and polled with back-off.

### 5.4 Supported devices (assignable to A or B by compatibility) [APPROVED v3]
| Device | Typical interface | Notes |
|---|---|---|
| Electricity meter | Modbus RTU | Model-specific register map (driver) |
| Modbus A/C (thermostat / FCU / gateway) | Modbus RTU | Writes setpoint/mode: rate-limited |
| mmWave presence sensor | RS-485 (Modbus or vendor protocol) | **Optional.** Mounted in the room, cabled to the cabinet |
| Temperature / humidity sensor | Modbus RTU | Often the same room-sensor head as mmWave |
| RS-485 curtain motor | Modbus or proprietary | Proprietary only via a tested driver |

---

## 6. Core / Expansion interface (J_EXP, 2 × 8, 2.54 mm or board-to-board)

| Pin | Signal | Dir (Core view) | Note |
|---|---|---|---|
| 1, 2 | 24V_RAIL | out | Fused on the Core (Expansion coils ≤ 4 × coil current) |
| 3, 4 | 0V | — | |
| 5 | 3V3 | out | Expansion logic (TCA9555, THVD2410, IR) ≤ 50 mA |
| 6 | 0V | — | |
| 7 / 8 | I2C_SDA / I2C_SCL | od | Expander address differs from the Core's |
| 9 | KA_EN | out | **Gates the Expansion driver enables** (same monostable as the Core) |
| 10 | IOX_INT_N | od in | Wired-OR |
| 11 / 12 / 13 | FB_TX / FB_RX / FB_DE | out/in/out | UART0 |
| 14 / 15 | IR_TX / IR_RX | out/in | RMT |
| 16 | EXP_DETECT_N | in | 0 V on the Expansion = present. OUT_FAULT_N also needs a pin: open item (merge with IOX_INT_N, or move to a 2×9 connector) |

- Hot-plug is not supported: connect with power off.
- Expansion removed while running → its outputs lose 24V/KA_EN = OFF (§7).

---

## 7. Output safety truth table (applies to OUT1–4 on the Core and OUT5–8 on the Expansion)
Driver output ON requires **all** of: 24 V present above UVLO, 3V3 valid with reset released, **KA_EN active** (keep-alive pulses arriving), channel command = ON, and the driver not in fault.

| # | Condition | 24V | Reset | KA_EN | IN cmd | Driver | **Output** | Detection |
|---|---|---|---|---|---|---|---|---|
| 1 | 24 V absent | 0 | — | — | — | — | **OFF** | — |
| 2 | Power-up / reset asserted (TLV803) | ok | active | 0 | pulled-down | — | **OFF** | — |
| 3 | ROM / bootloader, firmware not yet armed | ok | released | 0 | x | — | **OFF** | — |
| 4 | Running, command OFF | ok | released | 1 | 0 | ok | **OFF** | state readback |
| 5 | Running, command ON | ok | released | 1 | 1 | ok | **ON** | state readback |
| 6 | Firmware stall / task hang (no KA pulse > t_W ≈ 100 ms) | ok | released | →0 | x | — | **OFF within t_W** | watchdog reset follows |
| 7 | Brown-out: 24 V below the coil drop-out band (firmware threshold on V24_SENSE, e.g. < 19 V) | low | released | 1 | forced 0 | — | **OFF (firmware)** | alarm |
| 8 | OUT shorted to 0 V | ok | released | 1 | 1 | current-limit / thermal | **OFF (limited)**, auto-retry per driver | OUT_FAULT_N |
| 9 | OUT shorted to 24 V | ok | x | x | x | — | **ON (coil energised): cannot be prevented by the board** | FMEA item. Wiring practice |
| 10 | I²C/TCA9555 fault or reset (OUT5–8) | ok | released | 1 | expander pins default to input + pull-down | — | **OFF** | I²C error count |
| 11 | Expansion unplugged while running | — | — | — | — | — | **OUT5–8 OFF**; Core unaffected | EXP_DETECT_N |
| 12 | RoomBus loss > T_loss | ok | released | 1 | per policy | ok | **hold last (default) or OFF** (per channel) | bus-loss alarm |
| 13 | Field Bus A/B fault | ok | released | 1 | unchanged | ok | **unchanged** (no output effect) | device offline |
| 14 | Wi-Fi / server loss | ok | released | 1 | unchanged | ok | **unchanged**; wall switches still work | — |
| 15 | OTA / planned reboot | ok | → reset | →0 | — | — | **OFF during reboot**, restored by policy after boot | coil drops once |

**Open safety item (S8).** Row 15 and row 2 imply that the contactors drop out at every reboot. If some loads need **"hold through reboot"** (e.g. refrigeration), that needs a latching contactor/relay or an external policy. This is listed for the reviewer, not solved in hardware.

---

## 8. RS-485 protection, termination, failsafe bias, isolation boundary

| Check | Design | Status |
|---|---|---|
| Miswire 24 V onto A or B | THVD2410: ±70 V DC bus fault protection, common-mode −25…+25 V. TVS **SMAJ30CA** (30 V standoff): it does not conduct at 24 V +10 % (26.4 V). TI's reference design uses the same TVS for this reason | **Passes by datasheet**. To verify with a bench test in EVT |
| Miswire 24 V onto 0 V of the field connector | Field 24 V pin is behind a PTC. Board 0 V is common | PTC trips; no damage expected. Bench test |
| 24 V into DI / wall-switch / water inputs | Series R + clamp to 3V3 sized for 30 V continuous; RC filter | Design rule for the schematic |
| 24 V into the IR head connector | Series R + clamp on IR_TX/IR_RX; IR LED driver from 24 V via a transistor | Design rule |
| ESD / EFT / surge | THVD2410 ±12 kV IEC contact, ±4 kV EFT. SMAJ30CA for surge. Cable shield at one point | Surge level to be set by the EMC plan |
| Termination | 120 Ω per port, DIP-selectable | — |
| Failsafe bias | Per port, DIP-selectable, only at the master/one node per bus | — |
| Isolation boundary | **No galvanic isolation on the boards** (all SELV, common 0 V). Third-party field devices that sit on mains (meters, A/C) must have their own isolated RS-485 (per their certification). Inter-building runs need an isolated repeater | **Reviewer to confirm** |

---

## 9. Preliminary BOM and cost (estimates)

### 9.1 Core (SVC-100), qty 100, catalogue prices 2026-12-21
| Function | Part (LCSC) | Qty | Unit $ | Ext $ |
|---|---|---|---|---|
| MCU module | ESP32-S3-WROOM-1-N8 (C2913198) | 1 | 3.38 | 3.38 |
| 3.3 V buck | AP63203WU-7 (C780769, **JLC stock 0** → alternate needed) | 1 | 0.96 | 0.96 |
| RS-485 ×2 | THVD2410DRBR (C5215923) | 2 | 1.18 | 2.36 |
| Bus TVS | SMAJ30CA (C10755) | 4 | 0.07 | 0.29 |
| Coil drivers | TPS27S100BPWPR (C2680365) | 4 | 1.31 | 5.23 |
| IO expander | TCA9555PWR (C465732) | 1 | 0.42 | 0.42 |
| RTC | PCF85063ATT (C165608) + supercap (est. 0.30) | 1 | 0.80 | 0.80 |
| Supervisors | TLV803SDBZR (C132016) | 2 | 0.16 | 0.32 |
| Keep-alive | 74LVC1G123DP (C513291) | 1 | 0.29 | 0.29 |
| 24 V input protection | reverse-pol. + TVS + fuse/eFuse (est.) | — | — | 0.80 |
| Field PTCs, DI protection, passives, LED, buttons, DIP | (est.) | — | — | 1.80 |
| Connectors (pluggable 5.08) | (est.) | — | — | 2.50 |
| PCB 4-layer (~80 × 60 mm) | (est.) | — | — | 1.50 |
| SMT assembly + fixed costs at 100 | (est.) | — | — | 2.00 |
| **Core total (estimate)** | | | | **≈ $22.7** |

### 9.2 Expansion (SVC-200 add-on), qty 100
| Function | Part | Qty | Ext $ |
|---|---|---|---|
| Coil drivers | TPS27S100BPWPR | 4 | 5.23 |
| IO expander | TCA9555PWR | 1 | 0.42 |
| RS-485 #3 | THVD2410DRBR + SMAJ30CA ×2 | 1 | 1.33 |
| IR TX/RX interface, protection | (est.) | — | 0.40 |
| J_EXP + connectors | (est.) | — | 2.00 |
| PCB 2-layer + assembly | (est.) | — | 1.50 |
| **Expansion total (estimate)** | | | **≈ $10.9** |

**SVC-200 board set ≈ $33.6.** Not included: the 24 V PSU, contactors/interface relays, room-sensor heads, enclosure.

### 9.3 Gap to the v2 target ($12–18 for the Core) and levers
- **The estimate ($22.7) is above the target.** The largest item is the 4 smart high-side drivers ($5.2).
- If **D16 = slim 24 V DC interface relays** (coil ≈ 20–40 mA instead of a contactor coil), the drivers can be a cheaper current-limited high-side stage (e.g. a dual-channel driver, or a discrete PMOS + current limit). Estimated saving **$2.5–3.5**.
- Connectors ($2.5) are the next lever: a pluggable vs fixed terminal choice.
- AP63203 has no JLC stock: an alternate buck must be chosen (same 3.8–32 V class).
- **Realistic Core range after levers: $18–21** at 100 units. Higher volume (500+) lowers PCB/assembly further.

---

## 10. Open items (must be closed or accepted before Architecture Freeze)
| # | Item | Owner |
|---|---|---|
| O1 | **SVC-200 RoomBus document**: provide it, and decide whether §4.4 or the existing spec governs | Product Owner / Reviewer |
| O2 | **D16 coil type**: 24 V DC contactor (≈2× the price of an AC-coil contactor) vs slim 24 V DC interface relay + 230 V AC contactor (and direct switching of small loads by the slim relay) | Product Owner / Reviewer |
| O3 | Contactor / interface-relay coil data (pull-in/hold power, inrush): needed to size the drivers and the PSU | CHINT inquiry |
| O4 | J_EXP pin 16: merge OUT_FAULT_N into IOX_INT_N, or move to 2 × 9 | Claude (schematic) |
| O5 | AP63203 alternate (JLC stock 0) | Claude |
| O6 | S8 "hold through reboot" requirement for any load class | Product Owner |
| O7 | Room-sensor head definition (mmWave + T/RH, RS-485): CNX accessory or third-party | Product Owner |
| O8 | Enclosure sizes for Core and Core + Expansion | Claude / mech |

---

## 11. Firmware handoff (Codex)
See `R8_CODEX_HANDOFF_BUS_MANAGER.md`. Summary:
- port to ESP32-S3;
- **configurable RS-485 Bus Manager** (3 independent buses);
- a **device-driver architecture** with per-device bus assignment and register maps;
- fault containment between buses and from buses to wall-switch control;
- RoomBus link per §4.4 (or the reconciled spec);
- output policy per §7.
