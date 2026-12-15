# SVC-100 DIN EVT-R6 - Main PCB manual-routing handoff (RD-58)

## Blocker (stated explicitly per RD-58)
The tools available in this session can place individual track segments and vias at explicit coordinates and run native KiCad DRC. They have **no interactive router**: no push-and-shove, no live ratsnest, no on-the-fly DRC while drawing. Routing ~100 SELV nets on a dense 4-layer board this way means computing every segment against every obstacle by hand. That is not a credible method for a production-quality layout. Whole-board autorouting is stopped by RD-58. The main PCB therefore needs routing by a layout engineer in the KiCad GUI (KiCad 10.0.4 on the project Mac), starting from this package. Routing completion is **not claimed**.

## Board state handed over (branch hardware/svc100-din-evt-r6)
| Item | State | Evidence |
|---|---|---|
| Placement | clean baseline 0b3f6bc, verified byte-identical before R6 edits | md5 5cfa070f... |
| R6 mechanical edits (RD-55) | H3 hole (145.5, 84.5) -> (146.0, 121.0); J9 pin 1 (141.0, 95.5) -> (141.0, 93.0) | native DRC 0 errors |
| Copper | only the approved EVT-R3 MAINS copper (99 segments + 4 vias), unchanged | mains_identity.py IDENTICAL |
| Rules | .kicad_dru md5 2ff14115 (8.5 mm reinforced, F1/F2, H* 8.5 mm, J1 spacers); .kicad_pro min hole 0.2 / hole clearance 0.15 | restore the .kicad_pro from git if KiCad rewrites it |
| Zones | GND F/B pours, In1 GND plane, In2 +3V3 pour, MAINS_ISO keep-out (all layers), enclosure-support keep-outs (B) | do not edit MAINS_ISO |
| Stack-up | JLC04161H-7628 1.6 mm (STACKUP-R5.md) | |

## Layer plan
- F.Cu / B.Cu: SELV signals and parts. MAINS copper stays outer-only and untouched.
- In1.Cu: continuous GND under all SELV circuits. **No tracks on In1.** The only openings allowed are via anti-pads.
- In2.Cu: +3V3 pour plus low-speed signals only. No USB, SPI or buck switching node on In2.

## Milestones (route and lock in this order) - ROUTING-MILESTONES-R6.csv lists every net, its pads with side/x/y, and the constraint
1. **M1 USB D+/D- (RD-56):**
   - W 0.30 mm / S 0.15 mm on F.Cu over In1. A 2-D field solver (fd_diffpair.py) gives Zdiff 90.7-92.4 ohm for Er 4.4-4.6 without solder mask, so with mask it should sit near 90 ohm (C). Fab calculator or coupon confirmation is still M.
   - Length mismatch < 1 mm. Bridge J5 A6/B6 and A7/B7 with one via pair. Route through D20, then to U3 pins 5/6 on the left side of U3.
   - Keep >= 3 mm from SW, COILx and RS485 nets.
2. **M2 buck loop:**
   - Keep the U1 / C3 / L1 / C5-C6 loop on F.Cu, with GND vias at every capacitor GND pad.
3. **M3 power:**
   - +3V3 and the 5 V rails; one via per decoupling-cap GND pad.
4. **M4 ESP32 fan-out, SPI to U18/J9, UART/CH340C, PSU_SENSE:**
   - SPI runs at <= 20 MHz (start at 8 MHz). R124/R125 stay within 5 mm of U18.
5. **M5 relay drivers, inhibit and RELAY_ARM watchdog:**
   - Keep coil loops minimal.
6. **M6 RS485.**
7. **M7 DI / pulse protection.**
8. **M8 remaining low-speed nets:**
   - The KiCad autorouter is allowed here **only** after M1-M7 are routed and locked, and only for M8 nets.

## Acceptance (RD-54 / RD-58)
- `conn_check.py` reports 0 missing links and KiCad shows 0 unconnected items.
- Native DRC: 0 errors, with no starved thermals, dangling tracks or vias, or unintended isolated islands.
- `mains_identity.py` against EVT-R3 reports IDENTICAL, and creepage/clearance shows 0 errors.
- `check_netlist.py` passes 154/154, and the netlist matches `docs/svc100_din_evt_r5/EXPECTED-PIN-NETS.csv`.
- USB pair: measured width/gap, mismatch < 1 mm, and the via count recorded.
