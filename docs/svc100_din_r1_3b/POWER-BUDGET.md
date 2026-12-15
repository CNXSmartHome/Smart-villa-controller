# SVC-100 DIN R1.3b - POWER-BUDGET

Source: `hardware/kicad/svc100_din_r1_3/design_calc.py` -> `design_calc.txt`. Classes: D datasheet, N netlist, C calculation, S simulation, T test, A assumption. **Calculation only; no measured value exists yet.**

## 1. Relay rail (K1-K4 G5NB-1A4-EL-HA, PS1 IRM-10-5 kept)
R1.3 uses the Q8 RDS(on) at VGS -4.5 V (60 mohm, D) because |VGS| >= 4.71 V at all ambients (C). R1.2 used the -2.5 V value.

| Ambient | +5V_PSU valley | Coil V min | Coil may reach | Tolerable self-heating |
|---|---|---|---|---|
| 25 C | 4.775 V | 4.725 V | 90 C | +65 K |
| 45 C | 4.745 V | 4.695 V | 88 C | +43 K |
| 50 C | 4.738 V | 4.687 V | 87 C | +37 K |
| 60 C | 4.723 V | 4.672 V | 86 C | +26 K |
| 70 C | 4.708 V | 4.657 V | 85 C | +15 K |

Coil self-heating in this enclosure is unknown. **No hot-restart guarantee.** Acceptance criteria are in EVT-07 (unchanged from R1.2).

## 2. +5V / 3V3 with PSU
Unchanged from R1.2: +5V min 4.18 V at 70 C (0.38 V above AP63203 VIN min, D); peak 0.75 A WiFi / 0.87 A LAN against PS1 1.0 A at 70 C (D curve).
**L1 Coilcraft XAL4030-472MEC (D):** 4.7 uH +-20 %, DCR max 44.1 mohm, Isat 4.6 A (30 % drop, 25 C), Irms 3.9 A (20 C rise). Normal peak 0.86 A; overload is bounded by the AP63203 HS peak limit (max 3.1 A) and LS valley limit (max 3.9 A) (D), which is 85 % of Isat at 25 C. Isat at temperature was not read (OPEN). The AP63203 table gives 3.9 uH for 3.3 V and allows 2.2-10 uH (D); 4.7 uH needs the load-step test EVT-01b.
The R1.2 entry "XAL4040-472" does not exist: the XAL4040 range starts at 8.2 uH (D).

## 3. USB = Programming / Diagnostic Mode (not a UPS)
| Rule | Implementation | Class |
|---|---|---|
| Relays OFF | no `+5V_PSU` on USB; D1 blocks +5V -> +5V_PSU; RLY_5V comes from +5V_PSU only | N |
| Field 5V OFF | F5 / J3.8 moved from `+5V` to `+5V_PSU` | N |
| Ethernet in reset from cold boot | R123 changed from 10k pull-up to **4.7k pull-down** on `ETH_RST` (GPIO15) | N |
| Wi-Fi OFF by default | firmware: in USB mode (GPIO39 `PSU_SENSE` = 0) Wi-Fi stays off unless the user opts in | firmware, OPEN |
| PSU loss -> reset | accepted by design | C |

GPIO15 is the MTDO strap. Holding it low with R123 silences the ROM boot log on U0TXD (D: strap list). Application logs are unaffected. **Needs reviewer approval** (strap behaviour change, GPIO mapping unchanged). 4.7k against the internal pull-up keeps the pin below VIL (A: internal pull-up value not read).

### Cold-boot budget (USB only, LAN SKU, before firmware)
| Load on 3V3 | mA | Class |
|---|---|---|
| ESP32, CPU active, Wi-Fi off, 240 MHz dual core | 68 (range 30-68) | D |
| W5500 in reset | 15 | A (not read) |
| CH340C | 20 | A (not read) |
| THVD1406, U16, supervisors | 2 | A |
| HMI PWR LED | 1.3 | C |
| **Total 3V3** | **106** | |

At VBUS 4.75 V and 85 % buck efficiency (A): 88 mA, plus five input LEDs closed 5.7 mA = **94 mA from USB** (C), against the USB 2.0 100 mA unit load before configuration. The margin is 6 mA and depends on two values not read, so **OPEN until EVT-02 measures it**. In R1.2 the same case was about 312 mA (W5500 running, field load on +5V).

| Other USB items | Status |
|---|---|
| CH340C bMaxPower | not found in any source; read with `lsusb -v` (EVT-02c) |
| Current limit | U8 401/446/497 mA (R3 59.0k), not raised |
| VBUS capacitance | 5.8 uF nominal incl. snubber (<= 10 uF) |
| Wi-Fi enabled on USB | 3V3 peak 0.53 A -> 548 mA > 401 mA limit: brown-out possible; not supported |
| Hot-plug, flash reliability | EVT-02, EVT-03 |

## 4. Inputs and RELAY_ARM (R1.3a)
Input stage changed by RD-05 (see REVIEWER-DECISIONS.md): feed 680R -> 330R, LED shunt 22k -> 4.7k, clamp BAT54WS -> PMEG6010CEJ. Source: `clamp_candidates_sim.txt` (S, models fitted to datasheet VF; LED/TVS models assumed).

| Case | R1.3 | R1.3a | Class |
|---|---|---|---|
| LED current, contact closed, +5V 4.18..5.125 V | 0.79..1.09 mA | 0.73..1.08 mA | S |
| +5V load, all five inputs closed | about 5.5 mA | about 5.4 mA | S |
| Powered, one input at -28 V: LED current | 5.2 mA | 10.2 mA (opto LED abs max 50 mA, D) | S |
| Powered, -28 V: series 2.2k/2512 dissipation | 319 mW | 320 mW (rated 1 W) | S |
| Powered, -28 V: feed resistor dissipation | 18 mW | 34 mW (0603 rated 100 mW) | C |
| Unpowered, all five at -28 V: +5V rail (open / 1 Mohm) | -0.15 V (BAT54WS, R1.3 sim) | -0.19 / -0.17 V | S |
| Contact-open leakage that forces a false closed reading | 44 uA (VIH) | 181 uA (VIH) | C |

R1.3b: wetting current 0.94-1.29 mA vs LED current 0.73-1.08 mA, 330R fault dissipation (worst 46 mW, clamp failed open) and CTR margin re-done with datasheet graphs: see input_margin_r13b.txt. The CTR statement below is superseded:

CTR margin falls slightly with the lower minimum LED current (0.79 -> 0.73 mA): about 2.2x instead of 2.4x (C, same CTR rank-B minimum as R1.3). RELAY_ARM: U16 changes vendor only; supply current is unchanged in the budget (under 0.1 mA, D).

## Open
| ID | Item | Closes with |
|---|---|---|
| PB-1 | Hot restart | EVT-07 |
| PB-2 | USB current before enumeration (two unread values) | EVT-02 |
| PB-3 | Enclosure temperature after closing mains vents | EVT-10 |
| PB-4 | L1 4.7 uH stability, Isat at temperature | EVT-01b, Coilcraft derating tool |
| PB-5 | Input rail with negative miswire, unpowered | EVT-06c |
| PB-6 | Y1 drive level | EVT-08 |
