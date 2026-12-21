# A8 preliminary placement and enclosure assembly (RD-A8-08) — dimension-based, NO STEP

Source: `calc/placement_a8.py` → `calc/placement_a8_out.txt`, drawing `a8/R8_A8_PLACEMENT_TOP.svg`.
Housing dimensions are A6/A7 **[ASSUMPTION]** (PCB A 107.3 × 81.5 mm at Z = 8; PCB B at Z = 30). The PO has not supplied the Phoenix BC 107,6 U22 STEP or the KEFA STEP. **Mechanical fit is not claimed.** Production routing and fabrication are not approved.

## Terminal edges (2D only)
- **Edge 1 (5.08 mm, power / output / DI):** J_PWR_AUX2 2×2, J_OUT_DI 2×6, J_OUT56_AUX3 2×3. Total 73.9 mm of 107.3 mm; 33.4 mm spare.
- **Edge 2 (3.81 mm, communication):** J_RB, J_BUS2, J_BUS3, J_PULSE_IR (each 2×4). Total 79.4 mm; 27.9 mm spare.
- J_PWR has no loop-through (EVT); its rear row is AUX2. 24 V distribution is external.
- Wire-entry rows: front row = level 1, rear row = level 2. The in/out pair of each bus (RB, BUS2/3) is split across the two levels.

## Stack — key finding
- KEFA 5.08 tops out at Z = 38.0 and KEFA 3.81 at Z = 32.3. PCB B sits at Z = 30. **Both terminal families rise above PCB B.**
- PCB B must therefore sit in the band between the two terminal bodies: 81.5 − 22.0 − 21.8 = 37.7 mm. With 1 mm clearance each side, **PCB B depth ≤ 35.7 mm** (A7 was 58 mm), i.e. 62 % of the A7 area.
- The ESP32-S3-WROOM-1 (18 × 25.5 mm) fits with its long axis across the band, antenna at the X end. The B2B 2×36 row (91.4 mm) must run along X.
- **PCB B component density is the main layout risk.** It needs a KiCad placement pass with real courtyards; double-sided SMT on PCB B is likely.
- PCB A parts under PCB B must stay below ~20 mm. The 10 × 10 mm electrolytic (≈ 10.5 mm tall) is OK.

## Items that need the STEP
- screwdriver access to the rear-row screws;
- wire bend radius (2.5 mm² / 1.5 mm²);
- plug extraction past the cover and the PCB B edge;
- label visibility;
- bosses and snaps;
- heat path.

## Heat (estimate)
| Part | Dissipation |
|---|---|
| TPS7B86 | ≤ 0.85 W |
| LMR51610 | ~0.3 W |
| TPS4H160 at 0.5 A/ch (hot RDS(on)) | ~0.25 W |
| eFuse | small |

Total ≈ 1.5–2 W **[ESTIMATE]**. Place the LDO and buck on PCB A, on the Edge 1 side, away from the ESP32. The ESP32 antenna faces away from the terminal screws.

## Next step
Create the KiCad PCB from the A8 netlist (`sync_schematic_to_board`) and place the connectors and B2B at the coordinates in `placement_a8_out.txt`. Then run a courtyard-overlap check. This is preliminary placement only — no routing.
