# A8 preliminary placement and enclosure assembly (RD-A8-08) — dimension-based, NO STEP

Source: `calc/placement_a8.py` → `calc/placement_a8_out.txt`, drawing `a8/R8_A8_PLACEMENT_TOP.svg`.
Housing dimensions are A6/A7 **[ASSUMPTION]** (PCB A 107.3 × 81.5 mm at Z = 8). Updated 2026-12-22 for B2B-1: PCB B lowered to Z = 20.6. The PO has not supplied the Phoenix BC 107,6 U22 STEP or the KEFA STEP. **Mechanical fit is not claimed.** Production routing and fabrication are not approved.

## Terminal edges (2D only)
- **Edge 1 (5.08 mm, power / output / DI):** J_PWR_AUX2 2×2, J_OUT_DI 2×6, J_OUT56_AUX3 2×3. Total 73.9 mm of 107.3 mm; 33.4 mm spare.
- **Edge 2 (3.81 mm, communication):** J_RB, J_BUS2, J_BUS3, J_PULSE_IR (each 2×4). Total 79.4 mm; 27.9 mm spare.
- J_PWR has no loop-through (EVT); its rear row is AUX2. 24 V distribution is external.
- Wire-entry rows: front row = level 1, rear row = level 2. The in/out pair of each bus (RB, BUS2/3) is split across the two levels.

## Stack
- KEFA 5.08 tops out at Z = 38.0 and KEFA 3.81 at Z = 32.3. **Both terminal families rise above PCB B**, so PCB B sits in the band between the terminal bodies: 81.5 − 22.0 − 21.8 = 37.7 mm. With 1 mm clearance each side, **PCB B depth ≤ 35.7 mm** (A7 was 58 mm), i.e. 62 % of the A7 area.
- **B2B-1 (PO decision 2026-12-22):** the terminals do not fix the height of PCB B, so it is lowered to suit a standard, cheap socket/header pair.
  - PCB A, J8: 2.54 mm 2×36 female socket, 8.5 mm, gold, square hole — LCSC C49569848 (2044-2X36G00SA).
  - PCB B, J2: 2.54 mm 2×36 male header, 2.5 mm body, 6.0 mm mating pin, gold — LCSC C2883970 (X6521WV-2x36H-C60D30). Mounted on **B.Cu**, pin 1 directly over J8 pin 1, so the pin numbering stays as in the netlist (B2B parity 72/72).
  - Board gap 8.5 + 2.5 = **11.0 mm** → PCB B at Z = 20.6–22.2; ESP32 top Z ≈ 25.3.
  - Mating length and seating height from both drawings **[VERIFY]**. Stock: socket 17 pcs, header 983 pcs (JLC DB) — enough for 5 prototypes; socket supply needs a second source above that.
  - Four standoffs of 11.0 mm hold PCB B; the connector carries no board weight.
- **Height rule in the PCB B band:** PCB A parts ≤ 8.0 mm, PCB B bottom-side parts ≤ 2.0 mm, 1.0 mm air.
  - **C1 220 µF 50 V 10×10 (≈ 10.5 mm) must sit outside the band**, in the Edge-1 corner (x ≈ 74–103 mm, y 0–22 mm, 33.4 mm spare).
  - Buck inductor 4.5 mm, polymer 220 µF 7.7 mm, TO-252 2.3 mm and HTSSOP 1.2 mm are OK under the band.
- The ESP32 (18 × 25.5 mm) fits with its long axis across the band, antenna at the X end. The B2B row (91.4 mm) runs along X.
- **PCB B component density is still the main layout risk** (needs a KiCad pass with real courtyards; double-sided SMT on PCB B within the 2 mm bottom rule).
- Benefit of B2B-1: about 9 mm more room between PCB B and the cover; the ESP32 sits lower than the KEFA 5.08 bodies (plastic). Check the antenna against nearby terminal screws in layout.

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
