# RD-174 — PS1 (Mean Well IRM-10-5) at OVC III

**Status: document check only. Safety gate M5 stays OPEN until the independent assessor confirms.**

## 1. Identity

| Item | Value | Source |
|---|---|---|
| BOM MPN | Mean Well **IRM-10-5** (PS1), 5 V / 2 A, 10 W | R7E BOM export |
| Footprint | KiCad `Converter_ACDC_MeanWell_IRM-10-xx_THT`, pad 3.0 / drill 1.5 | library |
| Datasheet checked | **IRM-10 SPEC, file date 2025-08-08** (title "IRM-10-20250808"), 3 pages, read on meanwell.com | Mean Well |
| Earlier datasheet | IRM-10 SPEC 2024-10-30 lists only IEC/UL/EN 62368-1 (as quoted in R7E RD-168). That is the reason for the R7E finding | distributor copy |

## 2. What the 2025-08-08 datasheet states

| Item | Value |
|---|---|
| Insulation | Isolation Class II; withstand I/P-O/P **4.2 kVAC**; isolation resistance 100 MΩ / 500 VDC |
| Overvoltage category | **IEC/EN 61558-1/-2-16: OVC III, altitude up to 2000 m**; IEC/EN/UL 62368-1: OVC II, altitude up to 5000 m |
| Safety standards | IEC 62368-1, IEC 61558-1/-2-16, UL 62368-1, TUV BS EN/EN 62368-1, TUV BS EN/EN 61558-1/-2-16, EAC, BSMI. CB marks for IEC 62368-1 and IEC 61558-1/-2-16 on page 1 |
| Input | 85–305 VAC, 120–430 VDC; leakage < 0.25 mA at 277 VAC |
| Operating altitude | 2000 m (derate 3.5 °C / 1000 m above) |
| Temperature derating | 100 % load to 50 °C, falling to about 75 % at 60 °C and to about 10 % at 85 °C |
| Pins | Ø1.0 mm; AC/L and AC/N 10.75 mm apart at one end; −V/+V at the other end (38.5 mm away) |
| Note 6 | the PSU is a component; the final equipment must be re-confirmed (EMC) |

## 3. Certificate and production status

| Item | Status |
|---|---|
| TÜV / CB certificate text for IEC/EN 61558-1/-2-16 covering IRM-10 | **NOT retrieved.** Mean Well publishes certificates per series, but the certificate PDF was not found in this session. To request from Mean Well or the distributor: certificate no., standard editions, model list, factory, conditions of acceptability |
| Production change | Mean Well product change notice: "IRM-01/02/03/05/10/15/20/30/45/60 — label adds TUV EN61558-1 (Suzhou plant), est. 2025.10–12". Units made **before** that change may carry only the 62368 approvals |
| Consequence | **Installation condition 1:** buy and accept only IRM-10-5 units whose label shows the TÜV EN 61558 approval (or a date code after the change, confirmed by Mean Well). Add it to the BOM note and incoming inspection |

## 4. Conditions of use in SVC-100 DIN

| # | Condition | Our design | Status |
|---|---|---|---|
| C1 | 61558 label / date code (above) | BOM note to add | OPEN (purchasing) |
| C2 | altitude ≤ 2000 m for OVC III | Thailand installations | met (state in the manual) |
| C3 | load vs ambient derating | ≈ 1 A peak / 2 A (50 %); allowed up to ≈ 70 °C | met on paper; **temperature-rise test needed** |
| C4 | PCB creepage/clearance around PS1 (input ↔ output pads) | ≥ 8.5 mm (iso_check) | CAD PASS-SCREEN |
| C5 | input protection ahead of PS1 | F1/F2 Schurter UMT-H T3.15 A, RV1 TMOV 300 VAC | present; surge coordination is part of the product test |
| C6 | the end product standard accepts a 61558-2-16 component for reinforced insulation at OVC III | — | **ASSESSOR** |

## 5. Matrix update

`R7F_insulation_coordination_matrix.csv`, row **M5** is now "component rating found (61558 OVC III); certificate text and label check open; assessor confirmation required". In R7E it read "62368 only, OVC II". **The gate is not closed.**
