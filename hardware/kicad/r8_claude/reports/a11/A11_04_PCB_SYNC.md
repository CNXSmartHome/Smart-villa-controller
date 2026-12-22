# A11-04 PCB A update for ECO-DEC-1 (C62-C86)

1. KiCad MCP "Update PCB from schematic" was run once. Its result was **rejected**: it assigned nets to 9 pads that the schematic leaves unconnected (J3-6 → GND, J4-4 → SHLD3, J8-2/3/4 …), giving parity of 9 mismatches. That board was not kept.
2. Instead, `gen/a11_pcb_add_dec.py` took the pre-sync board (parity 0 mismatches vs A10) and appended only the 25 new 0603 footprints (pads on +3V3/GND).
3. The caps were placed by KiCad `move_component` next to each IC's VCC pad (1.5–9.3 mm from the pad; C65/C84 on B.Cu with U13/U44). The board was then saved by KiCad 10. The save reformats the file; all 6,405 existing UUIDs are kept and none of the 355 existing footprints moved.
4. Parity vs the fresh A11 netlist: 1,152 pads, **0 mismatches**, 0 footprints missing.
5. Courtyards (KiCad MCP check, which does not separate layers): 54 overlaps involve C62–C86. Most are small (< 0.2 mm²) against the IC they decouple. Larger ones are C17/C64, C17/C67, C39/C76, C68/R35, C78/D11, C83/D7, C84/D35 and C86/D24, at 2–4 mm². The board already had 351 overlaps from the A8 preliminary placement → **placement is not converged; NOT for fabrication**.
6. Decoupling distance > 5 mm for C71 (9.3), C72 (6.3), C74 (7.3), C75 (6.3) → re-place when the logic area is reworked.
