# RD-182 — Electrical safety: evidence per safety gate (R7G)

**CAD screening, manufacturer data and independent approval are kept in separate columns. No gate is closed by this document.** AI or CAD checks are not an independent safety assessment.

## 1. Gate register
| Gate | Requirement (project, RD-27; unchanged) | CAD screening (R7G) | Manufacturer evidence | Independent approval | Physical test | Status |
|---|---|---|---|---|---|---|
| G1 MAINS ↔ SELV copper (M1) | reinforced, 5.5 mm clearance / 6.4 mm creepage; layout 8.5 mm | ≥ 8.5 mm all 6 layers (R7E iso_check). R7G changes MAINS only at the RV1 drill, and RV1 pads to SELV are ≥ 8.845 mm | — | **not given** | — | OPEN (assessor) |
| G2 Relay coil ↔ contact, internal (M2) | reinforced | — | G5NB-EL datasheet: reinforced coil–contact, 6.0/6.0 mm, PD 3, OVC III, 250 V, RT III, 4 kV/1 min, 10 kV impulse; "EN61010 reinforced"; **VDE 137575** | **not given** | — | OPEN: 6.0 mm creepage < 6.4 mm project value; certificate text not obtained |
| G3 Relay pads (M3) | 8.5 mm | ≥ 8.5 mm | — | not given | — | OPEN |
| G4 Relay case → off-board SELV (M4: J6, HMI harness, U2, U.FL) | reinforced | strict FAIL / Level-C PASS (per item, RD-178 §3; unchanged in R7G CAD) | not rated by Omron | **assessor decision** | test-finger/hi-pot on a sample | OPEN |
| G5 PS1 input ↔ output (M5) | reinforced, OVC III | — | IRM-10 datasheet 2025-08-08: IEC/EN 61558-1/-2-16 OVC III (≤ 2000 m); 62368-1 OVC II; 4.2 kVAC I/P–O/P. Mean Well PCN: TÜV EN 61558-1 label added (Suzhou plant, est. 2025-10…12) | not given | incoming label check | OPEN: certificate text not obtained, purchase condition |
| G6 PS1 pads (M6) | 8.5 mm | ≥ 8.5 mm | — | not given | — | OPEN |
| G7 Field-wiring segregation J1 ↔ J2/J3 (M7) | separation | opposite edges about 75 mm, separate windows | — | not given | — | OPEN (installation instructions) |
| G8 Accessible surfaces / IP20 (M8) | reinforced, test finger | CAD openings only | — | not given | **required** | OPEN |
| G9 Accessible SELV ports (M9) | via G1 + G5 | RJ45 15.48 mm to the K4 contact half | — | not given | — | depends on G2/G5 |
| G10 Screws (M10) | reinforced for accessible metal | screw2 5.25 mm to the PS1 case, 27.48 mm to the input half | — | **assessor decision** | — | OPEN |
| G11 Materials / GWT (M11) | GWT 750 °C where > 0.2 A | — | relays GWT 750 / GWFI 850 (-HA); terminals, fuse, enclosure: not documented | not given | glow-wire | OPEN |
| G12 Electric strength, finished unit (M12) | per standard | — | — | not given | **required** | OPEN |
| G13 RV1 fit (R7G) | fabricable | drill 1.1 mm imported, ring ≥ 0.235 mm worst | Littelfuse lead 0.76–0.86 mm | R7G request: candidate approved by the reviewer, subject to the RD-180 checks | solder inspection | CAD CLOSED / physical OPEN |
| G14 Fusing (F1/F2) | breaking capacity ≥ prospective current at the unit | — | Schurter UMT-H 3.15 A T, 277 VAC, 1.5 kA | not given | — | OPEN: prospective short-circuit current in a consumer unit vs 1.5 kA to be confirmed by the assessor |

## 2. Manufacturer certificates — retrieval status (2026-12-20)
| Document | Status | How to close |
|---|---|---|
| Omron VDE 137575 (G5NB-EL) | number confirmed in the Omron datasheet; **certificate text not retrieved**. The VDE catalogue search page needs cookie consent, which was not given on the owner's behalf | owner runs the VDE search (No. 137575) and saves the PDF, or approves sending `OMRON-VDE-137575-REQUEST.txt` |
| Omron UL E41515 conditions | not retrieved | request with the above |
| Mean Well IRM-10 TÜV EN 61558 certificate | **not retrieved**. Mean Well publishes a "62368 ES/PS/LPS, 61558 OVC, 60335" model list and TÜV certificates through distributors | download the IRM-10 certificate from Mean Well or a distributor portal; check that the factory on the certificate matches the unit's laser code |
| Mean Well IRM-10 datasheet | read: 2025-08-08 (RD-174) | — |
| Littelfuse TMOV datasheet | read: rev 2010-06-10 (RD-175) | ask Littelfuse for the current revision |
| Schurter UMT-H datasheet / approvals | distributor data: 1.5 kA, cURus/VDE/CQC | attach to the technical file |

## 3. What changed for safety in R7G
- RV1 drill only (G13). Every other MAINS copper item is identical to R7F/R7E (126/126).
- Enclosure: the USB-C window is wider by 0.25 mm per side, on the SELV face. The USB plug insulation result is unchanged (40.4 mm to K4).
- Interface spec H1: the relay gate lines on the HMI cable are a functional-safety FMEA item, not an insulation item.

**Fabrication, energisation and 230 VAC: NO-GO.**
