# SVC Family R8 — Architecture (SVC-100 Core + SVC-200 Expansion) — Draft v4

**v5 (2026-12-21): the reviewer's ACCEPT WITH CHANGES on this v4 is answered in `R8_V5_REVIEW_RESPONSE.md`, which overrides this file where they differ** (SFL/THER = HIGH, path-2 split per board, freewheel diodes, second monostable, rail P-MOS SO-8/DPAK class, J_EXP pin 2 = 24V_RAIL, I²C 0x24/0x20/0x51, GPIO 28/30, RoomBus V1 baseline).

**Status:** DRAFT v4, 2026-12-21. It answers the independent reviewer's decisions on v3 (`53546d5`), items R1–R14 below. This draft is for review **before Architecture Freeze**.
- **R7I** stays the frozen reference and is not modified.
- **PCB fabrication: NO-GO. Energizing: NO-GO** until the review gate.

**Priority:** Time to Market → Prototype 5 units → Reliability → Safety.
**Out of scope:** LAN, and any function not needed for EVT.

**Notation:**
- **[APPROVED]** = an approved Product Owner/Reviewer decision.
- **[PROPOSED]** = a Claude proposal.
- **[VERIFY]** = must be checked against the datasheet or on the bench in the schematic/EVT phase.
- Prices: JLC/LCSC catalogue at qty 100, read 2026-12-21. These are estimates, not quotes.

## 0. Reviewer decisions → where they are answered
| # | Reviewer decision | Section |
|---|---|---|
| R1 | Keep 24 V DC SELV; no 230 V and no load-switching relays on any SVC PCB | §1 |
| R2 | Study KinCony AIO / KC868-A128 MOSFET outputs as reference; SVC is 24 V only | §2 |
| R3 | Support 24 V DC contactor coils **and** 24 V DC slim interface relays (driving external AC contactors) | §3 |
| R4 | Total installed-cost comparison (PSU, relay, contactor, DIN space, wiring) | §4 |
| R5 | Compare ≥ 3 output-driver types | §5 |
| R6 | Fix the TPS27S100 IN/EN/IMON/FLT errors; design hardware keep-alive gating | §6 |
| R7 | Safety truth table for I²C hang, expander stuck ON, short, brown-out, reset — not firmware-only | §7 |
| R8 | Expansion connector 2 × 9 with separate OUT_FAULT_N and IOX_INT_N | §8 |
| R9 | RoomBus 24 V separation (no PSU back-feed) | §9 |
| R10 | Field Bus A/B independently configurable; mmWave via RS-485 | §10 |
| R11 | Re-check the GPIO budget; reconcile RoomBus with the original SVC-200 spec before the protocol freeze | §11, §12 |
| R12 | Outputs OFF during reboot; critical loads use an external system; no safety bypass | §7 row 14, §13 |
| R13 | Core BOM + PCB + PCBA target **$18–20 @100**; separate EVT 5-unit estimate | §14 |
| R14 | Codex may start Bus Manager, drivers and host-side unit tests now; hardware pin map not frozen | §15 |

---

## 1. Fixed architecture (unchanged from v3) [APPROVED]
- **D1:** 24 VDC SELV from external certified DIN-rail PSU(s). **No mains on any SVC PCB.**
- **D2/D3:** Outputs switch **24 V coils only**: 24 V DC contactor coils or 24 V DC slim interface relays. No relays and no load switching on the boards.
- **D4:** ESP32-S3-WROOM-1-**N8**, with Wi-Fi, MQTT and native USB.
- **D8′:** No LAN on either product.
- **D6:** SVC-100 = Core. SVC-200 = Core + Expansion.
- **D7:** Core 4-layer.
- **D17–D22:** RS-485 #1 RoomBus, #2 Field Bus A (Core), #3 Field Bus B (Expansion). Field buses are independently configurable. mmWave, T/RH, meter, A/C and curtain are all RS-485 field devices. Presence sensor optional.

---

## 2. Reference study: KinCony KC868-A series / AIO (architecture only)
> We study **architecture** from public product information and forum answers. **No KinCony PCB files, schematics or geometry are copied.** Commercial boards are **not** evidence of regulatory compliance.

| Observation (KinCony public info) | Relevance to SVC |
|---|---|
| A-series MOSFET outputs are **P-MOS high-side**: the output sources 12/24 V when ON (admin answer for KC868-A16; the parameter sheet lists "MOSFET PNP" outputs for A128/A64) | Same topology as SVC: high-side switch, coil returns to 0 V. Confirms the market-accepted wiring |
| Outputs drive **"extend relay or DC contactor"** coils; AC loads are switched by those external devices (B24M, A16 answers) | Same split as SVC D2/D3 |
| Boards were updated to accept **DC 12–24 V**. Output voltage = supply voltage | SVC is **24 V only**: one coil-voltage family, simpler stock and FMEA |
| A freewheel/snubber diode is present across the outputs (forum redraw of the KC868 output) | SVC: the smart driver's internal clamp plus an external TVS per channel [VERIFY] |
| Inputs are **opto-isolated** on A-series | SVC field inputs are SELV-only. Opto is optional; protection is decided per input (S7) |
| With 2 PSUs, KinCony advises **tying the GNDs** | SVC §9: common 0 V by design; PSU earthing rule |
| B24M uses a "max 10 A driver IC" per channel | SVC coils need ≤ 1 A, so smaller drivers suffice |
| Not seen in the public info: hardware keep-alive gating, current-limited outputs on A128/AIO, a rail cut-off | **SVC adds these** (§6, §7): the main safety differentiator |

---

## 3. Supported coil loads [APPROVED R3]
| Load | Typical coil (24 V DC) | Driver requirement |
|---|---|---|
| A. 24 V DC (or AC/DC electronic) modular contactor, e.g. CHINT NCH8-Z 24 V AC/DC | Pull-in/hold power **TBD from CHINT** (inrush of electronic coils can be several × hold) [VERIFY] | ≥ 1 A per channel at inrush, current limit above the inrush, inductive turn-off |
| B. 24 V DC slim interface relay 6.2 mm (switches an external 230 V AC contactor coil, or a small load ≤ 6 A directly) | ~10–14 mA (e.g. Finder 38 series 10.4 mA; Murrelektronik 12–14 mA) | ≥ 50 mA. Any driver in §5 is enough |

**Design rule:** every channel is sized for **Load A** (worst case), so the installer can choose A or B per channel without a board variant.

---

## 4. Total installed-cost comparison per room (4 channels) [R4]

**Model** (THB, per channel unless noted). The prices must be replaced with CNX's real purchase prices: the formulas stay valid.
- C_AC = AC-coil (230 V) modular contactor.
- C_DC = 24 V DC/AC-DC contactor ≈ **2 × C_AC** (Product Owner input).
- R_S = slim 24 V DC interface relay.
  - Retail reference: RS Thailand RS PRO 6.2 mm 24 V DC relay, pack of 5 ≈ ฿2,525 → **≈ ฿505 each**.
  - Generic/volume brands are expected to be lower [VERIFY local supplier price].
- L = extra wiring/termination labour per slim relay (2 extra terminations + 230 V coil wiring).
- PSU: coil power drives the 24 V PSU size.

| Item | Option A: 24 V DC contactor | Option B: slim relay + 230 V AC contactor | Option B′: slim relay alone (small loads ≤ 6 A, e.g. lighting circuits) |
|---|---|---|---|
| Switching parts / channel | C_DC = 2·C_AC | R_S + C_AC | R_S |
| DIN width / channel | contactor only (≈ 18 mm) | contactor + 6.2 mm | 6.2 mm |
| Extra wiring | none | L (230 V coil loop from relay contact to contactor A1) | none (load wired to the relay contact) |
| 24 V coil power (4 ch) | 4 × P_coil(A) (unknown: several W each at pull-in) | 4 × ~0.25 W ≈ 1 W | ≈ 1 W |
| PSU per cabinet | larger (e.g. 30–60 W class) | small (e.g. 15 W class) | small |
| Board driver needed | ≥ 1 A/ch | ≥ 50 mA/ch | ≥ 50 mA/ch |

**Break-even per channel:** B is cheaper than A when **R_S + L < C_DC − C_AC = C_AC** (with the 2× ratio), before the PSU saving. B′ is always cheapest where the load fits the relay rating.

**Worked example** (illustrative only: C_AC = ฿400, C_DC = ฿800, R_S = ฿250 generic, L = ฿60):
- A = ฿800/ch → **฿3,200** per room.
- B = ฿710/ch → **฿2,840** per room, plus a PSU saving of roughly ฿200–400.
- Mixed (2 × B′ for lighting + 2 × B) = 2 × 310 + 2 × 710 = **฿2,040** per room.

**Recommendation [PROPOSED]:** offer **B/B′ as the standard installation** and A as an option for customers who want contactor-only cabinets. The board supports both (§3 design rule).

**Open:** real CNX prices for C_AC, C_DC and R_S (local supplier), and the NCH8-Z coil power (CHINT inquiry, still not sent).

---

## 5. Output driver comparison (4 channels) [R5]
| | (1) Single-channel smart high-side ×4: **TPS27S100A** | (2) Multi-channel smart high-side ×1: **TPS4H160B** (quad) | (3) Protected discrete ×4: 40 V P-MOSFET + NPN level shift + PTC/limiter + TVS + readback |
|---|---|---|---|
| Ratings | 3.5–40 V, 80 mΩ, current limit 0.5–6 A by resistor (ILIM), 50–70 V inductive clamp, thermal shutdown | 3.4–40 V, 165 mΩ, 2.5 A/ch nominal, current limit by one CL resistor (all channels), 50–70 V clamp, thermal (THER: auto-retry or latch) | e.g. SI2319CDS 40 V 3 A P-MOS. Limit only via PTC/discrete limiter. Clamp = external TVS |
| Control pins | **EN** = channel control; **IN** = supply pin (!); DIAG_EN | **IN1–IN4** = channel control (internal pull-downs); DIAG_EN | gate drive from GPIO via NPN |
| Diagnostics | A: **FLT** open-drain per channel. B: **IMON** current-monitor output | A: **ST1–ST4** per channel. B: **CS** (muxed by SEL/SEH) + global **FAULT** | readback divider only |
| JLC stock / price @100 | A: C2879389, 333 pcs, **$1.69** ×4 = $6.75 | B: C471053, 2 888 pcs, **$3.07** (A version: 3 pcs in stock) | ≈ $0.35–0.50/ch → $1.4–2.0 |
| Parts / area | 4 ICs + 4 resistors | **1 IC** + 1 resistor | ~8–10 parts per channel, more area |
| Short circuit | fast trip < 1 µs, current limit, thermal | same class | PTC: slow (seconds). FET stress. Needs validation |
| EVT risk / time | low | **low** | **higher** (validation of limit/thermal, more placements) |
| Fit to Load A and B | yes | yes (2.5 A/ch) | B yes; A only with a validated limiter |

**Decision [PROPOSED]: (2) TPS4H160B** for Core OUT1–4 and Expansion OUT5–8:
- one IC per 4 channels;
- cheapest smart option ($3.07 vs $6.75);
- integrated limit, clamp and thermal protection;
- global FAULT → OUT_FAULT_N;
- CS available for per-channel current readback via ADC (optional, see §11).

(3) stays a **post-EVT cost-down candidate**, only if field data shows margin.

---

## 6. Correction of the v3 TPS27S100 error + hardware keep-alive gating [R6]

### 6.1 Errata (v3 was wrong)
v3 said "TPS27S100**B**", "EN = KA_EN", and used FLT for diagnostics. Per the TI datasheet:
- **IN** is the **power-supply** pin, not a logic input. **EN** is the channel enable/control input.
- **FLT** (open-drain fault) exists on **TPS27S100A only**. **IMON** (current monitor) exists on **TPS27S100B only**.
- **DIAG_EN** enables the diagnostic outputs; protections remain active with EN on.

v3 therefore combined a B part with an A-only pin and called the logic input "IN". **v4 no longer uses TPS27S100 as baseline** (§5). The errata is kept here for traceability.
- If TPS27S100 is ever used: **EN** = gated command, **IN** = switched 24 V, **A version** for FLT.
- GPIO signals are renamed **OUTx_CMD** (they were "OUTx_IN") to avoid the IN-pin confusion.

### 6.2 Hardware keep-alive gating — two independent OFF paths
```
 ESP32 KA_ARM (GPIO toggled by the supervisor task in software — NEVER by LEDC/RMT/timer hardware)
        │ edges
        ▼
 74LVC1G123 monostable (retriggerable, t_W ≈ 100 ms) ── Q = KA_EN
        ▲ CLR (active low) ◄── wired-AND of: PG_3V3 (TLV803 RESET#) , PG_24V (24 V UV supervisor, threshold ≈ 19 V, hysteresis)
        │
 PATH 1 (logic gate):  OUTx_CMD (ESP32 GPIO, 100 k pull-down) ─┐
                                                               AND (74LVC08) ─► TPS4H160B INx (internal pull-down)
                       KA_EN ──────────────────────────────────┘
 PATH 2 (rail cut):    KA_EN ─► NPN ─► 40 V P-MOS (e.g. SI2319CDS class, [VERIFY] current/SOA) ─► 24V_OUT_SW ─► TPS4H160B VS
                       24V_RAIL ─────────────────────────────────┘
```
- **Either path alone forces all outputs OFF.** Path 1 covers a driver input held high. Path 2 covers a stuck AND gate, a TPS4H160 input fault, or a stuck expander.
- KA_EN can only be active when 3V3 is good, 24 V is above UV, and software is actively toggling KA_ARM.
- The supervisor task arms KA_ARM **only if** every output path is healthy:
  - I²C transactions to the output expander succeed within a timeout;
  - output readback matches the command;
  - no unexpected FAULT;
  - the control loop is alive.
- A failed health check **stops KA_ARM** → hardware turns all outputs OFF within t_W.
- **Expansion:** OUT5–8 use the same scheme: TCA6416A outputs AND KA_EN → TPS4H160B, VS from the Core's switched **24V_OUT_SW** (J_EXP), and the TCA6416A **RESET# = KA_EN**, so the expander resets to inputs whenever KA drops.

---

## 7. Output safety truth table v4 (Core OUT1–4 and Expansion OUT5–8) [R7]
**Output ON requires all of:**
- 24 V ≥ UV threshold;
- 3V3 good / reset released;
- KA_EN active;
- command ON (GPIO, or TCA6416A output);
- driver not in fault.

**"HW"** = enforced in hardware, independent of firmware.

| # | Condition | Path 1 (AND) | Path 2 (rail) | Output | Enforced by | Detection / report |
|---|---|---|---|---|---|---|
| 1 | 24 V absent | — | — | **OFF** | HW (no supply) | — |
| 2 | **Brown-out**: 24 V < UV (≈ 19 V) | KA_EN cleared | rail OFF | **OFF** | **HW** (24 V supervisor → monostable CLR) | V24_SENSE alarm after recovery |
| 3 | **3V3 brown-out / reset asserted** (TLV803) | KA_EN cleared; CMD pulled down | rail OFF | **OFF** | **HW** | reset reason |
| 4 | ROM / bootloader, firmware not armed | KA_EN = 0 | rail OFF | **OFF** | **HW** | — |
| 5 | Running, command OFF | 0 | on | **OFF** | — | readback |
| 6 | Running, command ON, healthy | 1 | on | **ON** | — | readback |
| 7 | **Firmware/task hang** (KA_ARM stops) | KA_EN → 0 within t_W | rail OFF | **OFF ≤ t_W (≈100 ms)** | **HW** | WDT reset follows |
| 8 | **I²C bus hang** (SDA held low, transaction blocks) | supervisor stops KA_ARM (I²C timeout or loop blocked) | rail OFF | **OFF (all channels)** | **HW after detection**: a blocked loop stops KA_ARM by itself. A timeout makes the supervisor stop it | I²C error; bus-clear (9 SCL pulses) attempted before re-arm |
| 9 | **Expander output stuck ON** while firmware healthy (OUT5–8) | readback ≠ command → supervisor stops KA_ARM | **rail OFF** (independent of the expander) | **OFF (all channels)** | **HW enforces**; detection by readback | mismatch alarm. Fault latched until service |
| 10 | Expander stuck ON **and** firmware hung | KA stops | rail OFF | **OFF** | **HW** | — |
| 11 | AND gate or driver input stuck high | path 1 lost | **rail OFF when KA drops** | ON only while KA is valid **and** CMD would be ON; **OFF** whenever KA drops. Readback mismatch (CMD = OFF but output on) → supervisor stops KA | HW (path 2) + detection | mismatch alarm |
| 12 | **Short OUT → 0 V** | — | — | **OFF/limited** (TPS4H160 current limit < 1 µs trip, thermal; THER = auto-retry or latch, chosen at schematic) | **HW** (driver) | FAULT → OUT_FAULT_N |
| 13 | **Short OUT → 24 V** | — | — | **Coil ON: cannot be prevented by the board** | — | FMEA item. Wiring rule: separate coil return, labelled terminals |
| 14 | **Reboot / OTA / esp_restart** | GPIOs reset → CMD = 0; KA stops | rail OFF | **OFF during reboot** [APPROVED R12]; restored by policy after boot | **HW** | coil drops once. **Critical continuous loads must use an external system** (not this board). No bypass of the keep-alive |
| 15 | Expansion unplugged while running | Expansion loses KA_EN / 24V_OUT_SW | — | **OUT5–8 OFF**; Core continues | HW | EXP_DETECT_N |
| 16 | RoomBus loss > T_loss | per policy | on | **hold last (default) or OFF** per channel | firmware (policy) | bus-loss alarm |
| 17 | Field Bus A/B fault | unchanged | on | **unchanged** | — | device offline |
| 18 | Wi-Fi / server loss | unchanged | on | **unchanged**; wall switches still work locally | — | — |

---

## 8. Core ↔ Expansion connector J_EXP: **2 × 9 (18 pins)**, 2.54 mm [R8]
| Pin | Signal | Dir (Core view) | Note |
|---|---|---|---|
| 1 | 24V_RAIL | out | Unswitched: Expansion logic supply (local LDO/buck → 3V3 optional) and Field Bus B device supply via PTC |
| 2 | 24V_OUT_SW → **v5: 24V_RAIL (2nd pin)** | out | v5 C5-02: Expansion has its own rail P-MOS. (v4: **Switched by KA_EN (path 2)**: VS of the Expansion TPS4H160B. Pin current ≤ 2 A [VERIFY header rating] |
| 3, 4 | 0V | — | |
| 5 | 3V3 | out | ≤ 50 mA (TCA6416A, THVD2410 logic, IR) |
| 6 | 0V | — | |
| 7 / 8 | I2C_SDA / I2C_SCL | od | |
| 9 | KA_EN | out | Gates the Expansion AND gates **and** the TCA6416A RESET# |
| 10 | **OUT_FAULT_N** | in (od) | Wired-OR of the TPS4H160B FAULT outputs (Core + Expansion) → GPIO 2 |
| 11 | **IOX_INT_N** | in (od) | Wired-OR of the expander INTs → GPIO 10 (separate from OUT_FAULT_N) |
| 12 / 13 / 14 | FB_TX / FB_RX / FB_DE | out/in/out | UART0 (GPIO 38/39/40). DE pull-down on the Expansion |
| 15 / 16 | IR_TX / IR_RX | out / in | RMT (GPIO 41/42) |
| 17 | EXP_DETECT_N | in | Tied to 0 V on the Expansion |
| 18 | 0V | — | |

Hot-plug is not supported.

---

## 9. RoomBus 24 V separation (no PSU back-feed) [R9]
**Rule:** each cabinet's board is powered **only from its own local PSU** via J_PWR.

| Element | Design [PROPOSED] |
|---|---|
| J_RB_IN / J_RB_OUT pin "24V" | **Pass-through only** (IN ↔ OUT copper link). **Not connected** to the board's 24V_RAIL by default |
| Bus-powered option (small devices only) | DNP footprint: ideal-diode controller + N-FET (or Schottky) + fuse from the bus 24V pin into 24V_RAIL. **OR-ing prevents reverse current** into the bus. Not fitted on SVC-100/200 by default |
| J_PWR input | Reverse-polarity protection (ideal diode/series FET) + TVS + fuse/eFuse. A board can never source current back into its J_PWR |
| Field connectors (24 V via PTC) | Series **Schottky/ideal diode board → field only**, so a field device with its own 24 V supply cannot back-feed the board rail |
| 0 V | **Common 0 V** along the RoomBus (signal reference). Every PSU must have a **floating (SELV) output** or be earthed at **one** point only (avoids ground loops). KinCony makes the same common-GND recommendation for multi-PSU setups |

---

## 10. Field Bus A/B (unchanged from v3 §5) [APPROVED R10]
- Independently configurable: baud, parity, stop bits, protocol, device address, response timeout, polling interval.
- Modbus RTU plus tested proprietary drivers.
- Compatible line parameters per bus. Unique Modbus addresses per bus. One protocol family per bus unless a driver certifies coexistence.
- Devices: meter, A/C, **mmWave (RS-485, optional)**, T/RH, curtain.
- Hardware per port:
  - THVD2410 (±70 V bus fault, ±25 V common mode, 1/8 UL);
  - **SMAJ30CA** on A and B (does not conduct on a 24 V miswire);
  - DIP-selectable 120 Ω termination and failsafe bias;
  - 24 V field supply via PTC + back-feed diode (§9).

---

## 11. GPIO / UART budget v4 [R11]
- **UART:** unchanged.
  - UART1 RoomBus (14/15/16).
  - UART2 Field A (17/18/21).
  - UART0 Field B (38/39/40, remapped away from GPIO43/44).
  - Console on USB-Serial-JTAG. **3/3 on SVC-200.**
- **GPIO changes vs v3:**
  - OUTx_IN renamed **OUTx_CMD** (GPIO 4–7).
  - **No new GPIO** for the gating: KA_EN, CLR, the rail switch and the expander RESET# are hardware.
  - Output readback OUT1–4 and the KA_EN state go to **spare TCA9555 inputs** on the Core. The TCA9555 has 16 I/O: keycard 1 + wall DI 4 + readback 4 + KA_EN 1 + PG_24V 1 = 11, so **5 spare**.
  - Expansion readback OUT5–8 goes to TCA6416A inputs (4 outputs + 4 readback + 8 spare).
- **Result: 27 GPIO used, 3 spare (35/36/37)**, unchanged from v3.
- Optional: the TPS4H160B CS → ADC for current readback needs SEL/SEH (2 GPIO) + 1 ADC. If adopted, **0 spare**. Recommendation: **not for EVT** (FAULT + voltage readback are enough).

---

## 12. RoomBus reconciliation status [R11] — **v5: baseline = CNX RoomBus V1 (reviewer found the spec); see v5 §7**
- The original **SVC-200 RoomBus specification could not be found**. Searched:
  - this repository (all branches pushed);
  - the attached GitHub repos;
  - the connected Mac folder (`svc-100` only);
  - past chats.
- §4 of v3 (physical layer) stays as the hardware envelope.
- The link layer (§4.4 v3, Modbus-RTU framing proposal) is **not frozen**.

**Needed:** the SVC-200 RoomBus document (file or location). Until then:
- hardware may proceed: the physical layer is independent of framing;
- Codex keeps RoomBus behind its own interface (§15);
- **protocol freeze is blocked.**

---

## 13. Reboot behaviour and critical loads [APPROVED R12]
- All outputs are OFF during reset/reboot/OTA (table rows 3, 4, 7, 14).
- There is no "hold through reboot" feature and no keep-alive bypass.
- Loads that must not drop (e.g. refrigeration, life-safety, pumps that must not stop) must be wired so they **do not depend on an SVC output**: e.g. contactor default state, an external timer/controller, or not controlled by SVC.
- This rule goes into the installation guide.

---

## 14. Cost: Core target $18–20 @100 [R13] and EVT 5-unit estimate

### 14.1 Core (SVC-100) BOM + PCB + PCBA @100 (estimate)
| Item | Part (LCSC) | $ |
|---|---|---|
| MCU | ESP32-S3-WROOM-1-N8 (C2913198) | 3.38 |
| 3.3 V buck | AP63203 (JLC stock 0) → **alternate** 3.8–32 V-class buck [VERIFY] | 0.60 |
| RS-485 ×2 | THVD2410DRBR (C5215923, 3 439 pcs) | 2.36 |
| Bus TVS ×4 | SMAJ30CA (C10755) | 0.29 |
| Output driver | **TPS4H160BQPWPRQ1** (C471053, 2 888 pcs) | 3.07 |
| Gating | 74LVC08 quad AND (≈0.12) + rail P-MOS 40 V (SI2319CDS class ≈0.09) + NPN | 0.25 |
| Keep-alive | 74LVC1G123 (C513291) | 0.29 |
| Supervisors | TLV803 (3V3) + 24 V UV supervisor (adjustable, [VERIFY] part) | 0.45 |
| IO expander | TCA9555PWR (C465732) | 0.42 |
| RTC | PCF85063ATT (C165608) + supercap | 0.80 |
| 24 V input | reverse-pol. + TVS + fuse/eFuse | 0.60 |
| Field port | PTC + back-feed Schottky | 0.20 |
| DI protection, passives, LED, buttons, DIP | — | 1.50 |
| Connectors | screw/pluggable 5.08 (fixed screw terminals preferred for cost) | 2.00 |
| PCB 4-layer (~75 × 60 mm) | est. | 1.50 |
| SMT assembly + amortised setup @100 | est. | 2.00 |
| **Core total** | | **≈ $19.8** → **within $18–20** |

Remaining risk items:
- the buck alternate;
- connectors (pluggable vs screw);
- PCB size after placement.

The TPS4H160B (vs 4 × TPS27S100 in v3) brings the estimate down from $22.7.

### 14.2 Expansion @100 (estimate)
TPS4H160B 3.07 + 74LVC08 0.12 + TCA6416A ~0.6 + THVD2410 + 2 × SMAJ30CA 1.33 + IR interface 0.4 + PTC/diode 0.2 + J_EXP/connectors 2.0 + PCB 2-layer + assembly 1.5 ≈ **$9.2**.
**SVC-200 board set ≈ $29.**

### 14.3 EVT — 5 units (separate estimate, JLC-style, incl. one-off costs)
| | Core ×5 | Expansion ×5 |
|---|---|---|
| PCB (4L / 2L, 5 pcs) | $15–30 | $5–10 |
| PCBA setup (one side) + stencil + fixture | ≈ $50 | ≈ $40 |
| Feeder/extended-part loading | ≈ $35–50 | ≈ $15–20 |
| Components (5 sets + attrition) | ≈ $70–85 | ≈ $35–45 |
| Shipping to Thailand | ≈ $20–25 (shared) | |
| **EVT subtotal** | **≈ $190–240** | **≈ $95–115** |

**Off-board EVT test kit (not in the above):**
- 24 V DIN PSU ×5;
- sample contactors (Option A) and slim relays (Option B) for the coil tests;
- room-sensor head samples (RS-485 mmWave, T/RH);
- an RS-485 meter.

**Single-side assembly** is assumed: all SMT on top, which also supports the EVT cost.

---

## 15. Firmware: Codex may start now [APPROVED R14]
See `R8_CODEX_HANDOFF_BUS_MANAGER.md` (v2):
- Bus Manager, device drivers and host-side unit tests start now.
- Pin mapping is **not frozen**: use a board-config abstraction.
- RoomBus is behind an interface until §12 is resolved.
- Output supervisor semantics per §6.2 / §7.

## 16. Open items before Architecture Freeze
| # | Item | Owner |
|---|---|---|
| O1 | **SVC-200 RoomBus document** (§12): blocks the protocol freeze | Product Owner |
| O2 | Real local prices C_AC, C_DC, R_S → finalise §4 | Product Owner |
| O3 | [RD-A16: replaced by the multi-brand qualification requirement, dc_contactor/R8_DC_CONTACTOR_STUDY.md §10 — OPEN] NCH8-Z 24 V coil pull-in/hold/inrush (CHINT inquiry not sent) → confirm the TPS4H160 current limit and the PSU size | Product Owner (send) / Claude |
| O4 | AP63203 alternate (stock) | Claude |
| O5 | 24 V UV supervisor part + threshold vs coil drop-out | Claude |
| O6 | TPS4H160 THER mode (auto-retry vs latch) for coil loads | Reviewer |
| O7 | Room-sensor head (RS-485 mmWave + T/RH): CNX accessory or third party | Product Owner |
| O8 | Enclosures (Core; Core + Expansion) | Claude / mech |
