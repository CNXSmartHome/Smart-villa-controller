# R8-A8 preliminary PCB placement (KiCad 10) — PCB A and PCB B

Status: **preliminary placement only.** No routing, no zones and no release. Fabrication stays NO-GO.
Placement follows the PO sourcing decision (`R8_PO_DECISION_SOURCING_A8.md`): own 3D-printed DIN enclosure, PCB width 100.0 mm.

## Files
| File | Content |
|---|---|
| `hardware/kicad/r8_claude/svc_pwr.kicad_pcb` | PCB A 100.0 × 81.5 mm, 4 layers, 355 footprints (88 top / 267 bottom) |
| `hardware/kicad/r8_claude/svc_cpu.kicad_pcb` | PCB B 100.0 × 35.7 mm, 4 layers, 59 footprints (15 top / 44 bottom) |
| `gen/a8_pcb_blank.py` | board outline and mounting holes |
| `gen/a8_place.py` | scripted placement by function zone (repeatable) |
| `gen/a8_fix_pad_nets.py`, `gen/a8_pcb_net_parity.py` | pad nets from the native KiCad 10 netlist, plus the parity check |
| `gen/a8_overlap_check.py` | same-side courtyard check used during placement |
| `reports/a8/A8_PLACE_{pwr,cpu}_{top,bottom}.svg` | KiCad 10 plots (bottom views mirrored) |
| `reports/a8/DRC_A8_PLACEMENT_{pwr,cpu}.rpt` | native KiCad 10 DRC reports |
| `reports/a8/PLACEMENT_A8_{pwr,cpu}.md` | zone fill table |

## How it was made
1. Created the blank boards: outline and M3 holes.
2. Ran KiCad 10 "Update PCB from Schematic" on the Mac (MCP `sync_schematic_to_board`).
3. Re-applied every pad net from the KiCad 10 netlist (see Finding P-1).
4. Ran the scripted placement.
5. Ran native DRC and plots on the Mac.
6. Checked the file staged back from the Mac byte-for-byte against the generated file.

## Placement rules applied
- **Terminals:**
  - Edge 1 (y = 0) carries the 5.08 mm parts, wire entry outward: J3 OUT56_AUX3, J2 OUT_DI, J1 PWR_AUX2. J1 sits next to the power corner.
  - Edge 2 (y = 81.5) carries the 3.81 mm parts: J4 PULSE_IR, J7 BUS3, J6 BUS2, J5 RB. J5 sits next to the eFuse corner.
- **B2B-1:**
  - J8 socket on PCB A, rotated 90°, pad 1 at (4.05, 52.6).
  - J2 header on PCB B **bottom side**, rotated 270°, pad 1 directly over J8 pad 1 (PCB B sits 23.0 mm into PCB A).
  - KiCad's PinSocket pad pattern is the mirror of the PinHeader pattern, so bottom-side header + 270° matches the socket at 90° pin for pin. B2B parity in the netlist is 72/72, and the pad positions coincide by construction.
- **PCB B:**
  - ESP32-S3-WROOM-1 on top at the right end, antenna pointing to the +X board edge (enclosure side wall, plastic).
  - B2B row in the lower part of PCB B, so no THT pins sit under the module.
  - Pad 72 (x 92.95) is the pin closest to the antenna area.
- **Stack holes (shared):** PCB B (3.5, 3.5), (68, 3.5), (3.5, 24), (96.5, 24) = PCB A (x, y + 23). Stack: enclosure insert ← PCB A ← 11 mm M3 standoff ← PCB B ← M3 screw. Two extra PCB A supports at (95, 5) and (95, 76.5). All are standard M3 parts (PO rule 2).
- **Function zones on PCB A:**
  - Edge-1 corner: power input, buck, LDO, OVP.
  - Band left: outputs (TPS4H160, rail switches, filters).
  - Band middle: I/O expanders.
  - Band right: safety logic.
  - Edge-2 corner: eFuse and field protection.
  - C1 10×10 stays outside the PCB B band, as required by the B2B-1 height rule.
- **Sides:**
  - ICs, connectors and power parts are on the top side.
  - 0603/0805/1206 passives, SOD-323, LEDs and test points are on the bottom side. Test points on the bottom also suit a bed-of-nails fixture.
  - 7 low-profile ICs (SOT/VSSOP) on PCB A could not find top-side room and sit on the bottom. PCB A is therefore **double-sided SMT** (cost and assembly impact: see OI-A8-31).

## Native KiCad 10 results
| Check | PCB A | PCB B |
|---|---|---|
| Footprints placed | 355/355 | 59/59 |
| Pad net parity vs KiCad 10 netlist | 1102 pads, 0 mismatches | 284 pads, 0 mismatches |
| Courtyard overlaps (DRC) | **0** | **0** |
| DRC errors left | 25 `clearance`: pad-to-pad 0.15 mm inside VSSOP-8 (U5, U15, U19, U22, U25) vs the 0.20 mm default board rule | 4 `hole_clearance` inside USB4105 (0.194 mm vs 0.25 mm), 12 `drill_out_of_range` (ESP32 EP thermal vias) |
| Warnings | silk overlap / silk over copper (fab value texts, not yet tidied), 8 silk-to-edge | silk, 1 `lib_footprint_mismatch` (U1, caused by rotation of pad angles; footprint not changed) |
| Unconnected | all (not routed) | all (not routed) |

The remaining DRC errors come from library footprints measured against the **default** board rules. They are not placement errors. The rules were **not** changed to make them pass. The board rules must be set from the chosen fab's documented capability (JLC), then re-checked (OI-A8-32).

## Findings
- **P-1 (important):** the KiCad MCP `sync_schematic_to_board` put **wrong nets** on 33 pads of PCB A and on 136 pads of PCB B. Examples:
  - J8 pin 2 got `FA_B_T` (netlist: NC);
  - U2 (LDO) NC pin got `EXP_POR_N`;
  - on PCB B, U1 pin 1 got `BUCK_CB` — a PCB A net name.

  All pad nets were rewritten from the native KiCad 10 netlist, and the parity check now shows 0 mismatches on both boards. Rule for later work: run `a8_pcb_net_parity.py` after every sync.
- **P-2:** PCB A single-sided is impossible. Courtyard area without connectors is about 3,170 mm² against about 3,770 mm² usable on the top side. Double-sided SMT is the normal answer: passives on the bottom.
- **P-3:** PCB B pins 69–72 of the B2B row sit about 10 mm below the module body, near the antenna end. RF check needed in layout (ground clearance under the antenna, distance to metal).
- **P-4:** buttons, DIP switches and USB on PCB B are on the top side, so they can be reached through openings in the cover. Their exact positions are set when the enclosure is drawn (OI-A8-28).
- **P-5:** text on bottom-side parts was mirrored in the file. Silkscreen text positions are not tidied yet.

## Not claimed
No routing, no thermal or EMC result, no mechanical fit (enclosure not drawn yet), no production readiness.
