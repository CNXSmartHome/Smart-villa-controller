# SVC-100 DIN EVT-R2 - enclosure re-check (RD-28, RD-29)

`hardware/enclosure/svc100_din_evt/gen_case_evt.py` (R1.2 enclosure geometry unchanged except the parts noted) with the v4 positions. Updated STEP: `svc100_din_assembly.step`, `svc100_din_base.step`, `svc100_din_cover.step`; `interference.json`, `run.log`.

Changes in the model: HMI harness now starts at the new J6 (plug over J6, 2.6 mm bundle up to z 40 mm, across to the HMI header); RV1 Formex barrier opening follows RV1 (`PLACE['RV1'] x + 8.25`); antenna coax segment near PS1 lowered 2 mm (PS1 moved 2 mm).

**Solid-to-solid interference: none (M).** Selected gaps (M, mm):
- F2 to RV5                        4.05 mm
- F2 to screw1                     9.78 mm
- HMI harness to K3                10.31 mm
- HMI harness to K4 (relay body)   1.64 mm
- J1 to cover                      0.70 mm
- J2 to PS1                        5.70 mm
- J4 to USB overmold               0.51 mm
- J4 to cover window               0.63 mm
- PS1 pins to base floor           1.94 mm
- PS1 to cover                     2.40 mm
- RJ45 boot to cover               1.90 mm
- RV1 (TMOV max height) to cover   1.90 mm
- RV1 barrier to F1                1.50 mm
- RV1 barrier to J1                1.50 mm
- RV1 barrier to PS1               1.95 mm
- RV1 barrier to cover             0.97 mm
- RV1 to F1                        2.05 mm
- RV1 to J1                        2.05 mm
- RV1 to J1 (after move)           2.05 mm
- RV1 to K1                        2.35 mm
- RV1 to K1 (RD-29)                2.35 mm
- RV1 to PS1                       2.50 mm
- RV1 to RV2 (RD-29)               2.15 mm
- SMA to PS1                       4.25 mm
- USB overmold to RJ45 boot        1.78 mm
- USB plug to base                 0.75 mm
- USB plug to cover                0.77 mm
- blanking plug to USB plug        1.12 mm
- coax to HMI harness              4.82 mm
- coax to PS1                      2.00 mm
- coax to cover                    7.75 mm
- harness to K2                    15.90 mm
- harness to cover                 3.00 mm
mains bodies to metal/SELV accessories: [('screw1 M3x14', 'F2', 9.78), ('screw2 M3x14', 'RV1', 55.1), ('screw3 M3x14', 'F2', 24.39), ('SMA bulkhead', 'RV1', 52.

RD-29: RV1 3D body gaps K1 2.35, RV2 2.15, J1 2.05, F1 2.05, PS1 2.50 mm (target 2 mm met; engineering target, not a normative value). Barrier to J1 / F1 1.50 mm, to cover 0.97 mm. Abnormal-heating and barrier material assessment remain OPEN (independent).
RD-28: harness to K4 relay body 1.64 mm (plastic body; harness is SELV; nearest MAINS body RV1 at 17.9 mm). J6 insertion access: the plug is inserted from above before the cover is fitted; nothing taller than the plug within 3 mm of J6 on the top side (placement) — to be confirmed on the EVT sample.

## Bottom-side heights (all 142 bottom parts)
| Package | Qty | Max height mm | Class | Air to floor mm | Result |
|---|---|---|---|---|---|
| SMDIP-4_W9.53mm | 5 | 4.00 | A | 1.00 | OK |
| BatteryHolder_Keystone_3000_1x12mm | 1 | 3.38 | M | 1.62 | OK |
| SW_SPST_B3U-1000P | 1 | 2.50 | A | 2.50 | OK |
| D_SMA | 4 | 2.44 | A | 2.56 | OK |
| C_1206_3216Metric | 3 | 1.80 | A | 3.20 | OK |
| C_0805_2012Metric | 2 | 1.45 | A | 3.55 | OK |
| SOT-23-6 | 1 | 1.45 | A | 3.55 | OK |
| D_SOD-123 | 5 | 1.35 | A | 3.65 | OK |
| SOT-23 | 8 | 1.12 | A | 3.88 | OK |
| D_SOD-123F | 2 | 1.10 | A | 3.90 | OK |
| TSSOP-8_3x3mm_P0.65mm | 1 | 1.10 | A | 3.90 | OK |
| C_0603_1608Metric | 22 | 1.00 | A | 4.00 | OK |
| D_SOD-323F | 5 | 1.00 | A | 4.00 | OK |
| Fuse_1206_3216Metric | 3 | 1.00 | A | 4.00 | OK |
| R_2512_6332Metric | 4 | 0.75 | A | 4.25 | OK |
| R_1206_3216Metric | 1 | 0.70 | A | 4.30 | OK |
| R_0603_1608Metric | 44 | 0.55 | A | 4.45 | OK |
| TestPoint_Pad_D1.5mm | 30 | 0.05 | A | 4.95 | OK |

Worst air gap: 1.00 mm (criterion >= 1.0 mm)

The opto maximum height is still the 4.0 mm assumption (distributor data: 3.5 mm nominal). The Lite-On Rev.U package drawing gives the dimensions only as a figure; the value must be read from the drawing (or confirmed by Lite-On / the assembler) before the 1.00 mm air gap can be accepted (RD-33).
