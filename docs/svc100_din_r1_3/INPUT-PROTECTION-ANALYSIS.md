# SVC-100 DIN R1.3 - INPUT-PROTECTION-ANALYSIS (DI1-DI4 and PULSE)

**Evidence classes:** D datasheet, N netlist, C calculation (`design_calc.txt`), S simulation (`input_poweroff_dc_sim.py`, diode models assumed), T physical test, A assumption. **No PASS is claimed.** GPIO14/27/26/25 (DI) and GPIO34 (PULSE) are unchanged; the inputs remain dry-contact.

## 1. The R1.2 defect
In R1.2 the LED loop ran `+5V` - R111 - D55 - LED - terminal. A negative voltage on the terminal is the LED's forward direction, so with the board unpowered the external source drew its current **out of the +5V rail**, through D3/D36 from GND. Simulation: rail at -0.52 V (at -5 V) to -0.60 V (at -28 V), 11.6 mA out of the rail at -28 V (S). The R1.2 estimate of about -0.8 V came from a cruder hand calculation.

## 2. R1.3 stage (all five inputs identical; pulse used as the example)
`+5V` - R111 680R - D55 1N4148W - U15 LED (R113 22k across it) - node `PLS_C` - **R114 2.2k 2512** - J3.5 `PLS_T` (D35 SMF28CA to GND)
**D65 BAT54WS: anode GND, cathode `PLS_C`**

| Input | Feed R | Blocking D | Opto | Shunt | Node | Series R | Clamp | Terminal TVS | Pull-up |
|---|---|---|---|---|---|---|---|---|---|
| DI1 | R70 680R | D51 | U11 | R72 22k | `DI1_C` | R73 2.2k/2512 | D61 | D31 | R71 47k |
| DI2 | R80 | D52 | U12 | R82 | `DI2_C` | R83 | D62 | D32 | R81 47k |
| DI3 | R90 | D53 | U13 | R92 | `DI3_C` | R93 | D63 | D33 | R91 47k |
| DI4 | R100 | D54 | U14 | R102 | `DI4_C` | R103 | D64 | D34 | R101 47k |
| PULSE | R111 | D55 | U15 | R113 | `PLS_C` | R114 | D65 | D35 | R110 47k |

Netlist assertions: each `*_C` node has only the opto cathode, shunt, series R and clamp; clamp anode = GND; no R/D/L/F path from any terminal to `+3V3`; field 5V (J3.8, F5) now from `+5V_PSU` (N).

With a negative terminal the clamp holds the node at about -0.3 V and the current comes **from GND, not from a rail**. To pull current from `+5V` the rail would have to sit above node + VF(D) + VF(LED), which an unpowered rail cannot.

## 3. Simulation, board unpowered (S, `input_poweroff_dc_sim.txt`)
| Terminal | R1.2 +5V rail | R1.3 +5V rail (rail open, worst) | R1.3 rail with 100 kohm load | R1.3 clamp current |
|---|---|---|---|---|
| -5 V | -0.52 V | -0.13 V | - | 2.2 mA |
| -12 V | -0.57 V | -0.14 V | -0.05 V | 5.3 mA |
| -28 V | -0.60 V | -0.15 V (-0.18 V with clamp IS/10) | -0.06 V | 12.6 mA |

The remaining -0.15 V with an open rail is set by about 0.1 uA through R113 and D55 into an unloaded rail; any real load on the rail reduces it. Abs-max of parts on `+5V` (AP63203 VIN, TPS2553 OUT) is -0.3 V class (not re-read for this revision). Diode model parameters are assumptions, so this is **S, not T**: EVT-06c must measure it.

## 4. Supported miswire voltage
| Condition | Rating |
|---|---|
| Normal use | volt-free contact or open-collector to J3 GND, no external source |
| Miswire, continuous, powered or unpowered | **-28 V to +28 V DC on any one or all five inputs** |
| Beyond | above about 31 V the SMF28CA conducts (VBR 31.1 V min, D); not rated |
| AC or mains | **not supported** |

## 5. Numbers
| Item | Value | Class |
|---|---|---|
| Wetting / LED current, closed contact | 0.71-1.27 mA (C); 0.83-1.14 mA with diode models (S) | C, S |
| Required contact type | reed or gold-plated; 0.7 mA is too low for silver power contacts | A |
| CTR margin, rank B 130 % (D), x0.5 low IF, x0.75 at 70 C, x0.5 ageing (A) | 2.4x against 47k pull-up + dark current 100 nA (D) | C |
| +28 V | clamp reverse IR 2 uA at 25 V (D); D5x/D55 reverse; no current into a rail | D, C |
| -28 V, one input | 12.7 mA from GND, 0.35 W in the 2512 | C |
| -28 V, all five | 1.76 W total inside the enclosure | C |
| -28 V, powered | LED 4-5.4 mA (LED max 50 mA), R 0.32 W | S |
| 2512 rating | 1 W per distributor listing; Yageo table and derating curve not read | OPEN |
| Response | DI 47k x 100 nF = 4.7 ms; pulse min 15 ms closed / 25 ms open, 25 Hz max | C |
| Pull-up change | R71/R81/R91/R101 22k -> 47k to keep CTR margin at the lower LED current | C |

## 6. Open
| ID | Item | Closes with |
|---|---|---|
| IP-1 | Rail voltage with -28 V on all inputs, board unpowered | EVT-06c (T) |
| IP-2 | 2512 power derating at 70 C enclosure, five inputs at -28 V | Yageo datasheet + EVT-06d thermal |
| IP-3 | BAT54WS lifecycle: Diodes lists an EOL PCN that may cover it; Mouser stock 0, 44-week lead time | name a second source |
| IP-4 | Water-meter model and contact type | customer |
