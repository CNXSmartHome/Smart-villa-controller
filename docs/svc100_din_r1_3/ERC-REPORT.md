# SVC-100 DIN R1.3 - ERC REPORT and NETLIST ASSERTIONS

Date 2026-12-15 | KiCad 10.0.4 | `svc100_din_r1_3.kicad_sch` (root + 6 sheets, 205 parts, 134 nets)

## ERC (N)
| Item | Count |
|---|---|
| Errors | 0 |
| Warnings | 0 |
| Excluded rules | 0 |

Unresolved warnings: none.

## Netlist assertions (N, `netlist_check.txt`, run on the netlist exported by KiCad)
**160 assertions, 0 failures** (R1.2: 123).

Added in R1.3:
| Group | Checks |
|---|---|
| RELAY_ARM | U16 pins 1-8 against the TI pin table; A = GND; CLR = EN; Rext from +3V3; Cext between pins 6 and 7; Q drives Q10 with R9 pull-down; C14 and D38 absent; ARM_B touches only R7 and U16 |
| Inputs | for DI1-DI4 and PULSE: terminal net = J3 pin + TVS + 2.2k series R; `*_C` node = opto cathode + 22k shunt + series R + clamp cathode; clamp anode = GND; no direct rail on `*_C`; no R/D/L/F path from a terminal to +3V3; DI pull-ups 47k |
| USB mode | F5 fed from +5V_PSU; +5V reaches +5V_PSU only through D1; R123 4.7k pull-down on ETH_RST |

ERC and assertions show that the circuit is connected as intended. They do not show that it works, that it is safe, or that it may be connected to 230 V.
