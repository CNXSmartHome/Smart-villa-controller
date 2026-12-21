# SVC Family R8 — Shared Core + Expansion Architecture (SVC-100 and SVC-200)

**Status:** DRAFT v2, 2026-12-21. Architecture only: no schematic, layout or BOM has been made yet.
**Branch:** `hardware/svc100-din-r8-claude` (from R7I `09ad7fa`). R7I stays frozen and unchanged.
**Review:** this document goes to the independent reviewer (ChatGPT) before any schematic work starts. The SVC-200 architecture document must be revised to match and reviewed together with this one.
**Not approved:** fabrication, ordering, or energizing anything.

v2 changes from v1:
- One **shared core board** + an **expansion board** for the whole family.
- **ESP32-S3** for both products.
- Curtain and IR added (on the expansion).
- 5 new functions: keycard/door input, wall-switch inputs, Modbus A/C control, remote T/RH sensor, RTC + supercap.

## 0. Why R8
At 100 units, the R7I board costs about $17.8 per board at JLC (PCB + SMT, without U1). Adding the parts CNX fits by hand (4 relays, IRM-10, mains terminals, fuses) gives about **$38–45 per unit before the enclosure**, which is too high to sell.
- Quotes: `docs/svc100_din_evt_r7/engineering/r7_claude/r7i/jlc_quote_2026-12-21/QUOTES.md`.
- Cost drivers: the on-board mains supply, relays and isolation; the 6-layer PCB with forced ENIG/POFV; two-sided assembly.

## 1. Decisions (product owner, 2026-12-21)

| ID | Decision | Consequence |
|---|---|---|
| D1 | System supply **24 VDC SELV** from an external certified DIN-rail PSU. **No mains on any family PCB** | PS1, RV1, F1/F2, mains terminals and the 8.5 mm MAINS clearance rules are removed. Boards become SELV-only |
| D2 | Outputs **drive contactor coils only**, never loads | Load current and arc stay in certified contactors |
| D3 | Contactor coils **24 V AC/DC** (e.g. CHINT NCH8-Z 24 V AC/DC). Driven directly from the 24 V rail. **No relays on the boards** | K1–K4 (G5NB) removed. Coil-driver channels instead |
| D4 | MCU: **ESP32-S3 in both products** (Wi-Fi kept, native USB for service flashing) | Codex ports the firmware from ESP32 to ESP32-S3 (see §8) |
| D5 | **Same bus protocol (CNX RoomBus) for SVC-100 and SVC-200**. The earlier "keep SVC-200 / RoomBus separate" rule is superseded **for the bus protocol and the shared core**. The SVC-200 project keeps its own enclosure, expansion and review track | One RoomBus spec, one firmware bus layer |
| D6 | **Shared core board + expansion board** (option B): **SVC-100 = core**; **SVC-200 = core + expansion** | Safety-relevant circuits (input, drivers, keep-alive) are designed and reviewed once |
| D7 | Core PCB **4 layers**. Expansion 2 or 4 layers (TBD at layout) | No forced ENIG/POFV |
| D8 | No LAN on the core. **Ethernet (W5500) lives on the expansion** (SVC-200 needs it) | SVC-100 cost unaffected |
| D9 | Curtain control via **RS-485 curtain motors** (e.g. Dooya-class protocol) **or dry-contact SELV motor controllers**. Never 230 V curtain relays on the board | Keeps the boards SELV |
| D10 | IR via a **remote IR head on a cable** (TX LED + RX for learning). The board sits in the consumer unit and has no line of sight | Expansion connector + cable spec |
| D11 | **Keycard / door contact input** (energy saving) | Core DI |
| D12 | **Wall-switch dry-contact inputs ×4**: local control keeps working when the server or Wi-Fi is down | Core DI |
| D13 | **A/C control via Modbus RTU** (thermostat / FCU with RS-485) on the **field RS-485 port** shared with the electricity meter | Modbus master, address plan |
| D14 | **Remote temperature/humidity sensor** (I²C or RS-485, mounted with the mmWave head) | Shares the remote sensor cable |
| D15 | **RTC + supercap**: schedules keep working offline | I²C RTC, ≥24 h hold target |

## 2. Partition

```
CORE (= SVC-100)                                   EXPANSION (+ core = SVC-200)
 24 VDC in: reverse-polarity, TVS, eFuse/fuse        OUT5..OUT8 coil drivers (I2C IO-expander → driver IN,
 3.3 V buck (AP63203, Vin 3.8–32 V)                    driver EN gated by the core keep-alive line)
 5 V buck (sensors)                                  RS-485 #3 curtain motors (protocol ≠ Modbus → own port)
 ESP32-S3-WROOM-1(U) (Wi-Fi, ext. antenna option)    IR head connector (RMT TX + RX)
 Hardware keep-alive (R7I monostable concept)         W5500 Ethernet + MagJack
   → gates ALL coil-driver enables (core + exp)      (optional) more DI
 OUT1..OUT4 high-side coil drivers, current-limited
 RS-485 #1 RoomBus (24V/0V/A/B, in + out)
 RS-485 #2 field Modbus (meter, A/C thermostat)
 Water pulse ×2 (PCNT), keycard DI, wall DI ×4 (I2C IO-expander + INT)
 mmWave UART + 5 V, T/RH sensor (remote head)
 RTC + supercap (I2C), SET (GPIO0), status LED, 24 V sense
 Board-to-board connector to the expansion (I2C, SPI, UARTs, INT, KEEPALIVE_EN, 24V, 3V3, GND)
```

## 3. ESP32-S3 GPIO budget (check, not a pinout)
- Available: 36 GPIO on the WROOM-1 **N8 (no octal PSRAM)**, minus USB D−/D+ (19/20, kept for service flashing), minus straps 3/45/46.
  - GPIO0 is used as the SET/boot button.
  - That leaves **31**.
- **Core needs 20:**
  - 4 driver IN, 1 keep-alive arm;
  - 2 + 2 RS-485 (auto-direction transceivers);
  - 2 water pulse, 2 mmWave UART, 2 I²C;
  - 1 LED, 1 24 V sense, 1 output-fault (shared open-drain);
  - 1 IO-expander INT, 1 expansion-present/INT.
  - Keycard and wall DI are on the I²C IO-expander.
- **Expansion needs 9:**
  - 4 W5500 SPI + 1 INT (W5500 reset is on the expander);
  - 2 IR (RMT);
  - 2 RS-485 #3.
  - OUT5–8 are on an I²C IO-expander.
- **Total 29 / 31 → margin 2.** Tight. The pinout must be fixed with Codex before the schematic. **N8R8 (octal PSRAM) cannot be used**: it takes GPIO 35–37.

## 4. Safety and robustness (dedicated engineering review items)
- **S1 Fail-safe outputs.** OFF at reset, brown-out and firmware stall.
  - The R7I hardware keep-alive principle is kept and gates the **driver enables** on both boards.
  - An IO-expander glitch therefore cannot turn an output ON without a live keep-alive.
  - Firmware lessons F1–F3/F16 apply.
- **S2 Output short circuits.** High-side, current-limited driver with diagnostics (e.g. TI TPS27S100 / Infineon BTS-class smart switch).
  - A short of OUT to 0 V is limited, not energizing.
  - A short to 24 V energizes the coil and cannot be prevented by the board: list it in the FMEA.
- **S3 Coil turn-off energy**: the smart-switch clamp or a TVS. Size it from the real coil data (S4).
- **S4 Contactor coil data — BLOCKER for sizing.** NCH8-Z 24 V AC/DC coil: pull-in/hold power, inrush, electronic coil behaviour on DC. This goes into the CHINT inquiry.
- **S5 Supply.** Reverse polarity, surge TVS, per-board eFuse/fuse, so one faulty board cannot take down the bus PSU. Calculate the PSU budget per site (coils + boards).
- **S6 Bus behaviour.** RS-485 failsafe bias, selectable 120 Ω termination, ESD/surge on all RS-485 and field lines. Defined output state on bus or server loss (per the RoomBus spec). Wall switches keep local control (D12).
- **S7 Field inputs.** All SELV, long cables: series R + TVS/clamp + RC debounce. The opto-isolation decision is made per input in the schematic review.
- Mains safety now sits in the certified PSU and contactors. The boards' certification scope becomes EMC + SELV. **The assessor must confirm this scope.**

## 5. What carries over from R7I
- AP63203 buck, TLV803 supervisors, keep-alive monostable concept, THVD1406 RS-485, DIN enclosure learning, DFM/test-jig/traceability process.
- **Dropped:** PS1, RV1, F1/F2, mains terminals, K1–K4, the MAINS clearance rules, the LAN adapter/WIZ850io, USB-C + CH340C (S3 native USB via pads/pogo instead), the classic ESP32 module.

## 6. Cost target (to be verified by a real BOM)
- **SVC-100 (core): $12–18 per board at 100 units** (4-layer, one-sided SMT if possible).
- SVC-200 = core + expansion.
- Plus the shared 24 V PSU and the contactors per site.

## 7. Open questions
1. **RoomBus specification**: document name, version and location (in the SVC-200 project). It blocks the connector pinout, bus power and termination.
2. Is SVC-100 a RoomBus **device** only, or can it be a room master like SVC-200?
3. Contactor coil data (S4) and the CHINT model/coil variant to standardize on.
4. Curtain motor family to support first (protocol), and whether dry-contact motor control is also needed.
5. IR head: one cable/connector shared with mmWave + T/RH (one "room sensor head"), or separate? A shared head is recommended: one cable to the room.
6. A/C Modbus thermostat models to support first, and the electricity meter model / Modbus map.
7. HMI: keep the separate R7I HMI board, or button + LED on the core only?
8. Enclosure sizes: SVC-100 in the consumer unit slot; SVC-200 (core + expansion stacked or side-by-side).

## 8. Firmware handoff (Codex)
- Port the target from ESP32 to **ESP32-S3**.
- The bus layer follows the RoomBus spec. New drivers: IO-expander DI/outputs, Modbus master (meter + A/C), RTC, T/RH, IR (RMT), RS-485 #3 curtain, W5500 (expansion).
- Expansion detection at boot.
- Keep-alive / output fail-safe semantics stay as hardened in FW-03.
- The GPIO pinout is agreed jointly before the schematic (§3).

## 9. R7I EVT order
- R8 removes the mains supply and the relays, which are the core of R7I. The R7I EVT would mostly validate firmware, which can also be done on a dev board.
- **Recommendation:** keep the R7I JLC order on hold (quote $345.74 for 5 main boards: not ordered, not in the cart) until the product owner decides.

## 10. Next steps
1. Independent review of this document together with a revised SVC-200 architecture.
2. RoomBus spec + contactor coil data.
3. GPIO/pinout agreement with Codex.
4. Core schematic → review.
5. Expansion schematic → review.
6. Layout (core 4-layer) → review.
7. EVT.
