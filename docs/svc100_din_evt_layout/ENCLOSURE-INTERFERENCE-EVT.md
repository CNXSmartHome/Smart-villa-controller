# SVC-100 DIN EVT - enclosure re-check with the EVT placement (RD-22.8, RD-26)

Enclosure geometry: R1.2 (`hardware/enclosure/svc100_din_r1_2/gen_case.py`) - **unchanged**. New script `hardware/enclosure/svc100_din_evt/gen_case_evt.py` takes the part origins from the EVT board (`positions_evt.json`, KiCad X,Y -> board x = X-100, y = 82.5-Y) and models bottom-side parts mirrored below the PCB. Updated STEP: `svc100_din_assembly.step`, `svc100_din_base.step`, `svc100_din_cover.step`, outline DXF. Run log `run.log`, data `interference.json`.

## 3D result (M = measured in the CAD model, CadQuery 2.8)
- Solid-to-solid interference between base, cover, PCB, HMI, all modelled parts and accessories (screws, harness, coax, SMA, plugs, wires, blanking plug): **none**.
- Bottom-side parts modelled in 3D: BT1, U11-U14. 
- Selected gaps: J1 to cover 0.70 mm, RV1 to J1 0.95 mm, RV1 to K1 0.70 mm, J4 to cover window 0.63 mm, USB plug to cover/base 0.77/0.75 mm, PS1 pins to base floor 1.94 mm, RV1 barrier to J1 0.40 mm.
- MAINS parts to metal/SELV accessories: nearest is F2 to screw 1 at 9.14 mm; BT1 (now bottom side) to RV1 21.4 mm.
- Known limitation: the RV1 Formex barrier cut-out position (x = -16.1 mm) is still the R1.2 value; RV1 moved 1.0 mm left - the barrier drawing must be updated before it is ordered.

## Bottom-side height check (all 139 bottom parts) - `layout_scripts/bottom_height_check.py`
Space under the PCB 5.0 mm (PCB bottom 7.5 mm, floor 2.5 mm). Criterion (A): >= 1.0 mm air.

| Package | Qty | Max height mm | Class | Air to floor mm | Result |
|---|---|---|---|---|---|
| SMDIP-4_W9.53mm | 5 | 4.00 | A | 1.00 | OK |
| BatteryHolder_Keystone_3000_1x12mm | 1 | 3.38 | M | 1.62 | OK |
| SW_SPST_B3U-1000P | 1 | 2.50 | A | 2.50 | OK |
| D_SMA | 3 | 2.44 | A | 2.56 | OK |
| C_1206_3216Metric | 3 | 1.80 | A | 3.20 | OK |
| SOIC-8_3.9x4.9mm_P1.27mm | 1 | 1.75 | A | 3.25 | OK |
| C_0805_2012Metric | 2 | 1.45 | A | 3.55 | OK |
| SOT-23-6 | 1 | 1.45 | A | 3.55 | OK |
| D_SOD-123 | 2 | 1.35 | A | 3.65 | OK |
| SOT-23 | 9 | 1.12 | A | 3.88 | OK |
| D_SOD-123F | 3 | 1.10 | A | 3.90 | OK |
| TSSOP-8_3x3mm_P0.65mm | 1 | 1.10 | A | 3.90 | OK |
| C_0603_1608Metric | 28 | 1.00 | A | 4.00 | OK |
| D_SOD-323F | 1 | 1.00 | A | 4.00 | OK |
| Fuse_1206_3216Metric | 3 | 1.00 | A | 4.00 | OK |
| R_2512_6332Metric | 3 | 0.75 | A | 4.25 | OK |
| R_0603_1608Metric | 42 | 0.55 | A | 4.45 | OK |
| TestPoint_Pad_D1.5mm | 30 | 0.05 | A | 4.95 | OK |

Worst air gap: 1.00 mm (criterion >= 1.0 mm)

Heights are generic package maxima (A) unless marked M. The 5 optos (U11-U15) sit **exactly at** the 1.0 mm criterion with an assumed 4.0 mm maximum; distributors list the LTV-817S package as 3.5 mm high (nominal) - the Lite-On drawing maximum must be read and the EVT boards measured. Fallback if it fails: move the optos to the top side (space exists in the SELV area) - a placement change, not a schematic change.
Support ribs and screw bosses: no bottom footprint lies over a rib or inside a boss radius (enforced as a keep-out during placement and as the ENCL_BOTTOM_SUPPORTS rule area).
