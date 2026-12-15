# SVC-100 DIN R1.3c - MAINS-SAFETY-AUDIT (no change from R1.3b; SD-1, SD-2, SD-6 OPEN)

> R1.3b changes: section 4 Mersen FR10GG50V2/V4 data added (RD-11); SD-6 coil-data request issued (RD-10, see VENDOR-DATA-REQUESTS.md). No mains circuit change.
> R1.3a changes: section 4 coordination criterion corrected (RD-03); SD-6 updated (RD-02). Evidence classes: D = datasheet, N = netlist, C = calculation, S = simulation, T = physical test.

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
- **Coordination: OPEN (corrected acceptance criterion, RD-03).** The R1.3 criterion ("upstream gG total-clearing I2t < 39 A2s, so the UMT-H never has to break more than 1500 A") is **withdrawn**. Comparing upstream total-clearing I2t with the downstream melting I2t does not prove a conditional (backup) short-circuit breaking capacity: it ignores arc energy in the downstream fuse once it starts melting, the peak let-through current, and the case where both fuses melt together.
- **Evidence required before SD-1 can close** (per candidate, at the installation's prospective short-circuit current):
  1. minimum pre-arcing I2t of the downstream F1/F2 (Schurter UMT-H) and maximum total-clearing I2t of the upstream gG fuse, from published tables (D), not read off curves by eye;
  2. peak let-through (cut-off) current curves of the gG fuse at 230/250 VAC (D);
  3. time-current characteristics of both fuses on one plot, including the PS1 inrush (about 40 A, about 0.4 A2s, C) and the contactor coil inrush (SD-6, unknown) (C);
  4. **a manufacturer-supported backup / series-coordination statement** for the exact pair (Eaton or Mersen gG + Schurter UMT-H), or a test report from a qualified laboratory (D/T);
  5. the prospective short-circuit current at the consumer unit for each installation type (site survey or utility data) (D).
- **Candidates in order (RD-03):** Eaton C10G2, then C10G4, then Mersen FR10GG50V2 / V4. All three are 10x38 gG, 500 VAC, 120 kA, IEC 60269 (D). Eaton data sheet 720115 gives power loss 0.6 W (2 A) and 0.7 W (4 A); Mersen 0.5 / 0.85 W (D). **I2t, cut-off current and TCC are published only as graphs; no backup statement for a downstream 5x20 or SMD fuse was found from Eaton, Mersen or Schurter.** Status: data requested, nothing CLOSED.
- **RD-11 Mersen data (graph-derived, provided by the independent reviewer from DS-LFCY10GG-08-0322_EN p.15; not re-read by the design team; preliminary, not guaranteed at 230 VAC):**

| Fuse | Pre-arcing I2t | Clearing I2t 290 VAC | Clearing I2t 500 VAC |
|---|---|---|---|
| FR10GG50V2 (2 A gG) | 4.4 A2s | 5.9 A2s | 7.4 A2s |
| FR10GG50V4 (4 A gG) | 34 A2s | 44 A2s | 55 A2s |

  - **Priority: FR10GG50V2.** Its clearing I2t (5.9-7.4 A2s) is below the UMT-H melting I2t (39 A2s) and FR10GG50V4's is not (44-55 A2s). This ordering is a screening result only. **It is not evidence of conditional short-circuit breaking capacity** (RD-03/RD-11); items 1-5 above are still required.
  - **PSU cold-start inrush vs FR10GG50V2 (C):** PS1 IRM-10-5 inrush about 40 A, about 0.4 A2s (R1.2 estimate, C) = about 9 % of the 4.4 A2s pre-arcing I2t. The pre-arcing time at 40 A would be about 4.4/40^2 = 2.8 ms, longer than the inrush pulse. Repetitive-pulse withstand of a gG fuse is not published as a rule; EVT-13a (new) power-cycles PS1 1,000 times on FR10GG50V2 and checks the fuse resistance before/after.
  - **Not yet included:** the contactor coil inrush (SD-6 unknown). If the contactor coils are supplied through the same upstream fuse, their simultaneous pick-up current must be added before FR10GG50V2 can be confirmed for the 2 A rating; otherwise FR10GG50V4 or a separate coil supply fuse is needed. OPEN.
- SD-1 and SD-2 remain OPEN. Independent electrical safety input (qualified engineer or laboratory) is required to close them.
- **Fallback architecture if coordination cannot be established:** replace F1/F2 with a higher-breaking-capacity onboard fuse (for example a 10x38 or 6.3x32 ceramic fuse in a PCB holder rated for at least the prospective current). The Schurter 5x20 and SMD families checked (SMD-SPT, SP 5x20) reach at most 500-1500 A at 250 VAC (D); no 5x20/SMD part above 1500 A was found. A larger fuse changes the placement and the enclosure; this is **not implemented in R1.3a** (no layout change authorized) and is recorded as a reviewer decision.
- **Short-circuit validation must be performed by a qualified laboratory (EVT-13).** SD-1 and SD-2 remain OPEN. No PASS is claimed from calculation.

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
| SD-6 Contactor | **OPEN** (reference retained, RD-10) | Reference: CHINT NCH8-25/20 220/230 VAC (ordering code to be confirmed against the part bought). CHINT data read: pick-up 85-110 % Us, drop-out 20-75 % Us, Ui 500 V, ambient -5 to +40 C; conventional heating current for Ie 20 A derates to 20/18/16/14 A at 40/50/60/70 C (D). **Not yet found: coil pick-up VA, holding VA, inrush waveform, drop-out time.** Alternative evaluated, **not substituted**: NCH8-Z (AC/DC universal coil, coil power <= 2.5 VA AC / <= 1.2 W DC as one combined figure, ambient -25 to +55 C, Uimp 4 kV, Ui 500 V, IEC/EN 61095) (D). That coil figure is not a guaranteed pick-up inrush, and an electronic coil may not tolerate the external RC/MOV suppression option (RV2-RV5); both need the CHINT manual and EVT-14. Temperature inside the closed IP65 consumer unit must be measured (EVT-15) because the -5 to +40 C NCH8 rating may be exceeded.. **R1.3b:** written request for NCH8-25/20 220/230 V coil pick-up VA, holding VA, inrush waveform, drop-out time and ambient limits prepared (VENDOR-DATA-REQUESTS.md). If CHINT does not supply the data, EVT-14 is run in an approved laboratory. |
| SD-7 Openings | CLOSED (design) | mains-side vents closed; finger/wire test EVT-09 |
| SD-8 WiFi SKU | CLOSED (design) | blanking cover; EVT-09 |
| SD-9 Relay fail-safe | OPEN | RELAY-HEARTBEAT-ANALYSIS.md section 7 |

Note: the CHINT ambient rating (-5 to +40 C) is lower than the 70 C used for this board; the contactor sits in the same consumer unit.

## 7. PCB constraints for layout
- R, F2, F1 as in section 1, all layers; no copper pour in the mains zone on any layer; mains zone drawn as a rule area during placement.
- Slot 1.0 mm between coil and contact pins of K1-K4; all-layer keep-out under PS1 between AC and DC pins.
- MAINS copper to board edge >= 1.0 mm; to mounting holes >= 6.4 mm.
- Silkscreen L, N, C, 1-4 matching the enclosure; 230 V warning symbol.
