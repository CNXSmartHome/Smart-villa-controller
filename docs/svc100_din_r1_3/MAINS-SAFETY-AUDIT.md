# SVC-100 DIN R1.3 - MAINS-SAFETY-AUDIT

**Result: 230 VAC operation NOT approved.** ERC, netlist assertions and calculations in this pack are not evidence of electrical safety. Classes: D datasheet, N netlist, C calculation, M 3D model, T test, A assumption.

## 1. One insulation matrix (used in this document, `pcb_rules_proposed.kicad_dru`, `mains_pad_gaps.py` and the net classes)
The product has no protective earth (Class II construction). There is therefore no stand-alone "basic" insulation: MAINS-to-SELV and MAINS-to-accessible metal are **reinforced**; insulation between mains conductors is **functional**. R1.2 called L-N spacing "basic"; that label is withdrawn.

OVC III, pollution degree 2, 230 V L-N, <= 2000 m (values from IEC 60664-1 / UL 840 tables; the reviewer must confirm them against the product standard, SD-2).

| Code | Between | Net classes | Requirement | Layout target | Basis |
|---|---|---|---|---|---|
| R | MAINS and SELV / GND / accessible metal | any MAINS_* to non-MAINS | 5.5 mm clearance (6 kV), 6.4 mm creepage | **8.0 mm** to SELV copper; **6.4 mm** to holes / screw heads | reinforced |
| F2 | Different MAINS classes, and across F1 (AC_L-AC_LF) | MAINS_L, MAINS_N, MAINS_SW pairs | functional | **3.2 mm** clearance and creepage | sized to the basic values (4 kV, 320 V row) because COM may be on another phase and a short is a fire risk |
| F1 | Inside the switched group: COM, COM_F, OUT1-OUT4 | MAINS_SW - MAINS_SW | functional | **3.0 mm** clearance and creepage | a short only operates a contactor or bypasses F2; accepted **only with the short-circuit fault test EVT-13** |

Net classes in `svc100_din_r1_3.kicad_pro`: MAINS_L (AC_L, AC_LF) 3.2, MAINS_N (AC_N) 3.2, MAINS_SW (COM, COM_F, OUT1-4) 3.0; the custom rules add R (8.0) and F2 (3.2 between classes).

## 2. J1 spacing vs DRC (reviewer item)
R1.2: J1 pad 1.8 x 2.8 gave 3.00 mm worst case, while the proposed DRC demanded 3.20 mm for every MAINS pair: inconsistent.
R1.3:
- J1 adjacent pads are COM-OUT1, OUT1-OUT2, OUT2-OUT3, OUT3-OUT4 = **F1 (3.0 mm)**. COM-N and N-L have an unused position between them (F2, 8.4 mm).
- Pad changed to oval **1.7 x 3.0 mm** (drill 1.3): adjacent gap **3.38 mm nominal, 3.10 mm** after +-0.14 mm fabrication tolerance (C, A). Annular ring in X 0.20 mm: the PCB maker must confirm (OPEN).

| Pair (`mains_pad_gaps.txt`, pads + netlist + proposed placement, no tracks yet) | Min (mm) | Code | Target |
|---|---|---|---|
| MAINS - SELV | 8.47 (K4.13 - BT1.1) | R | 8.0 |
| L - N at J1 | 8.46 | F2 | 3.2 |
| AC_L - AC_LF | 7.58 | F2 | 3.2 |
| N - COM | 3.40 (RV5 pad, part not fitted) | F2 | 3.2 |
| COM - OUT, OUT - OUT at J1 | 3.38 | F1 | 3.0 |
| MAINS pad - H1 screw head | 7.13 | R | 6.4 |

## 3. Parts crossing MAINS-SELV (N: only PS1 and K1-K4)
Unchanged from R1.2: IRM-10-5 4.2 kVAC I/P-O/P, OVC III per IEC 61558, surge immunity 1 kV L-N (D); G5NB-1A4-EL-HA reinforced coil-contact 6.0 mm, OVC III, 10 kV impulse (D).

## 4. Fuses and upstream protection (SD-1)
- F1/F2 Schurter 3403.0279.11: melting I2t 39 A2s (current table), breaking capacity 1500 A at 277 VAC (D). 4 kV surge without SPD uses 98 % of I2t (C).
- Upstream: one gG 10x38 fuse feeding both J1 L and J1 C. Candidates confirmed to exist: Eaton Bussmann C10G2 / C10G4 (500 VAC, 120 kA, gG/gL) and Mersen FR10GG50V2 / V4 (500 VAC, 120 kA) (D).
- **Coordination still OPEN:** pre-arcing and total-clearing I2t, cut-off current and the 40 A melting time are only in the manufacturers' PDF curves, which could not be read. What must be shown: (a) gG total-clearing I2t at the prospective fault current < 39 A2s, so the UMT-H never has to break more than 1500 A; (b) the gG fuse does not melt on the PS1 inrush (40 A, about 0.4 A2s, C) or the contactor coil inrush (unknown, SD-6). Action: request I2t tables from Eaton or Mersen, or test (EVT-13).

## 5. MOV and suppressors
| Ref | R1.3 | Status |
|---|---|---|
| RV1 TMOV14RP300E | unchanged; moved and barrier added in R1.2 | SD-4 OPEN until EVT-13 |
| RV2-RV5 | not fitted (option SUPP). Footprints kept until the external suppressor is confirmed (reviewer item) | SD-5 OPEN |

## 6. Safety design decisions
| ID | Status | Remaining |
|---|---|---|
| SD-1 Upstream protection | OPEN | I2t data or test (section 4) |
| SD-2 Product standard | **OPEN** | expert to name the standard; kept open as instructed |
| SD-3 SPD | OPEN | Type 2, Uc >= 275 V, In >= 5 kA, Up <= 1.5 kV, in the same consumer unit; EVT-12 |
| SD-4 RV1 | OPEN | EVT-13 |
| SD-5 Suppressor at contactor | OPEN | external suppressor across A1-A2 of each contactor kept as the approach. CHINT does not list an accessory in the pages read. Once a part is chosen, RV2-RV5 footprints will be deleted |
| SD-6 Contactor | **OPEN** | model used in the design: CHINT NCH8-25/20 220/230 V. CHINT data read: pick-up 85-110 % Us, drop-out 20-75 % Us, Ui 500 V, IEC/EN 61095 and 60947-4-1, ambient -5 to +40 C (D). Coil pick-up and holding VA, Uimp and installation category: **not found**. The owner must confirm the model bought; VA to be measured in EVT-14 |
| SD-7 Openings | CLOSED (design) | mains-side vents closed; finger/wire test EVT-09 |
| SD-8 WiFi SKU | CLOSED (design) | blanking cover; EVT-09 |
| SD-9 Relay fail-safe | OPEN | RELAY-HEARTBEAT-ANALYSIS.md section 7 |

Note: the CHINT ambient rating (-5 to +40 C) is lower than the 70 C used for this board; the contactor sits in the same consumer unit.

## 7. PCB constraints for layout
- R, F2, F1 as in section 1, all layers; no copper pour in the mains zone on any layer; mains zone drawn as a rule area during placement.
- Slot 1.0 mm between coil and contact pins of K1-K4; all-layer keep-out under PS1 between AC and DC pins.
- MAINS copper to board edge >= 1.0 mm; to mounting holes >= 6.4 mm.
- Silkscreen L, N, C, 1-4 matching the enclosure; 230 V warning symbol.
