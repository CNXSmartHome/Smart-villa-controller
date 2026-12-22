# RD-A13-04 — logic cluster and decoupling re-placement (PCB A)

Evidence: `gen/a13_logic_compact.py`, `gen/a13_tp_relocate.py`, `gen/a12_dec_place.py`, and the plans `reports/a13/a13_dec_plan*.json` / `a13_compact_plan.json`.

## Method
1. **Joint IC + cap moves** (each IC moved ≤ 2 mm, rotation and side kept). This gave only 2 small gains: the logic cluster is boxed in by its neighbours, not by its own pin positions. So no IC was moved.
2. **Obstacle analysis.** Around the VCC pins of the long-loop ICs, B.Cu was mostly occupied by EVT **test points** (TP9, TP13–16, TP19–22, TP24, TP25, TP27). Those have no electrical function besides probing.
3. **Test points moved** out of a 3 mm keep-free zone around those VCC pins. They stay on B.Cu with the same net. Two of them first landed near the mounting hole at (168, 126.5), and DRC flagged copper-edge clearance; they were re-moved with a hole keep-out. TP13 moved 1.75 mm; TP9, TP14, TP15, TP16, TP19–22, TP24, TP25 and TP27 moved 3–14.5 mm. Every test point stays accessible from the bottom side.
4. **Decoupling planner re-run.** Most caps now sit on B.Cu directly under their IC, with a 1 mm via penalty in the score. 16 caps were moved with KiCad `move_component` (C62, C64, C66–C77 except C69 re-placed for U19, C79, C80).

## Result (PCB A, KiCad 10, rules unchanged)

| metric | A12 | A13 |
|---|---|---|
| caps with decoupling loop > 6 mm | 13 | **3** (C78/U36 8.7, C81/U39 8.1, C86/U47 9.7 — next to J1/J2 THT and the U47 output-driver area) |
| mean loop (cap +3V3 pad → VCC pad + cap GND → IC GND) | 6.4 mm | **4.2 mm** |
| DRC errors | 25 (A12 VSSOP) | **0** |
| same-side/THT courtyard overlaps | 0 | 0 (the MCP checker lists 364 pairs; all are opposite-side SMD or pre-existing layer-agnostic hits) |
| pad-net parity vs A13 netlist | 0/1152 | 0/1152 |

## Open
- Loop length is measured pad-to-pad in the plane. Via placement and the GND return to the inner plane are decided at routing (A15).
- The remaining 3 long loops need U36/U39/U47 to move away from the B2B/terminal area. That is part of the routing-driven placement in A14/A15.
- Pad polarity on flipped caps is [VERIFY in the editor].
- Not for fabrication.
