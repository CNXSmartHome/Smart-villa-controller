# SVC-100 DIN R1.3c - preliminary PCB placement (not a layout)

Files: `hardware/kicad/svc100_din_r1_3/svc100_din_r1_3.kicad_pcb` (footprints and nets from the schematic, no tracks), `place_r13c.py` (generator), `placement_r13c.txt` (coordinates, side, checks), `placement_r13c_top.svg`, `placement_r13c_bottom.svg` (bottom mirrored).
Board 100 x 85 mm (enclosure R1.2). Final routing remains NO-GO.

## Method (C)
1. 26 mechanical anchors from the R1.2 enclosure check (`placement.json`): J1-J6, F1, F2, RV1-RV5, PS1, K1-K4, U2, U4, U6, U8, U11, U12, C1, BT1.
   - U11, U12 moved +1.1 mm and U6 +1.0 mm in x because the RD-18 W9.53 opto footprint is 1.9 mm wider.
   - U3, C8, U13, U14 removed from the anchor list: their R1.2 positions overlapped C1 and J4 courtyards (pre-existing R1.2 issue found now).
2. All other parts packed close to a seed point per schematic sheet on a 0.5 mm grid, courtyard + 0.25 mm spacing, rotation 0/90.
3. **Every non-MAINS pad >= 8.0 mm from every MAINS-net pad** (reinforced layout value, both sides).
4. Top side first; small SMD parts that do not fit go to the bottom side, avoiding all through-hole pads.
5. HMI board parts (sheet 06: D40-D45, R140-R145, SW2, J7, J8) belong to the separate 87 x 24 mm HMI PCB and are parked below the outline.

## Result
| Item | Value |
|---|---|
| Parts on the main board | 220 (26 anchors, 68 top, 152 bottom) |
| Unplaced | 0 |
| Closest non-MAINS pad to MAINS pad | 8.01 mm (D3.2 GND) |
| Same-side courtyard overlaps | 2, both between R1.2 anchors: RV1-K1 (0.14 mm), J4-J5 (0.21 mm, edge connectors) |

## Findings for the layout and the assembler
- **Single-sided assembly does not fit.** About 150 small SMD parts must go on the bottom side, so **double-sided reflow assembly is required**. Confirm the cost and process with the assembler (RD-18 discussion).
- The packer places parts for fit, not for signal flow. A layout engineer must regroup by function: input stages beside J3, the LAN group beside J4, and the relay drivers beside the coils.
- Test points end up on the bottom side, which suits a bed-of-nails fixture.
- The RV1-K1 and J4-J5 courtyard overlaps must be resolved in layout.
- The enclosure check must be repeated with the final placement (the R1.2 check covered the 30 large parts only).
