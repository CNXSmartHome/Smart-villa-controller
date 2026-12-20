# RD-181 — Component audit (R7G main board + LAN adapter)

Source: R7G schematic/BOM (199 refs; **4 DNP: BT1, U5, C25, D39** — see §5), board `svc100_din_main_evt.kicad_pcb` after RD-180. Offline CAD checks; availability from public distributor pages on 2026-12-20 (snapshot, not a quotation).

## 1. MPN ↔ footprint ↔ value (all fitted lines)
All 69 fitted non-test-point lines have an MPN; the MPN, value and footprint agree on package for every line except the items flagged below. Test points TP1–TP30 are bare pads (no MPN, excluded from BOM/CPL by attribute — correct).

| Ref | Finding | Severity | Action |
|---|---|---|---|
| RV1 | footprint changed to `…_Drill1.1_TMOV14` (RD-180); old BOM exports are superseded | info | use the R7G BOM |
| C8 | EEE-FK1C101P (100 µF 16 V FK): case code not confirmed from the datasheet in this round; footprint is CP_Elec_6.3x5.8 (size D). If the part is D8 (6.3×7.7) the land is the same (Panasonic D and D8 share the land pattern) but the height changes | low | confirm height vs enclosure keep-out at quotation |
| C13 | timing capacitor of the relay keep-alive monostable is X5R 1 µF (GRM188R61E105KA12D): ±10 % plus DC-bias/temperature drift → pulse width spread | low (functional) | measure at EVT; note in interface spec (RD-183) |
| D39 | DNP rail clamp, no MPN ("part TBD") | info | keep DNP; choose part before PVT |
| BOM format | MPN field contains "Manufacturer + MPN" in one string | low (DFA) | split into Manufacturer / MPN columns in the manufacturing BOM (done in RD-188 export) |
| U8 | TPS2553 FAULT (pin 4) not connected | info | intentional; firmware cannot see USB over-current |

## 2. Polarity / pin 1 (netlist-verified)
| Group | Check | Result |
|---|---|---|
| D11–D14 flyback (1N4148W) | pad 1 (cathode) = RLY_5V, anode = COILx | PASS |
| D1 B340A | cathode +5V, anode +5V_PSU (OR-ing) | PASS |
| D3, D36 SMAJ5.0A (unidirectional) | cathode on +5V_PSU / +5V | PASS |
| D61–D65 PMEG6010CEJ | cathode DIx_C / PLS_C, anode GND (reverse clamp) | PASS |
| D51–D55 1N4148W | cathode DIx_A, anode DIx_S | PASS (opto input reverse path) |
| D31–D35 SMF28CA, D21 SM712, D20 USBLC6 | bidirectional / symmetric | n/a |
| Q1–Q4, Q7, Q9, Q10 AO3400A; Q8 AO3401A | SOT-23 pin 1 G, 2 S, 3 D matches nets (S=GND for N-FETs; Q8 S=+5V_PSU) | PASS |
| Q7/Q10 series | RLY_INH pulled low only when EN **and** ARM_Q are high → Q8 on → RLY_5V | PASS (as designed) |
| U16 74LVC1G123 | 1 nA=GND, 2 B=ARM_B, 3 nCLR=EN, 4 GND, 5 Q=ARM_Q, 6 Cext, 7 Rext/Cext, 8 VCC | matches the Nexperia pinout used in R7 |
| U7 / U9 TLV803 | 1 GND, 2 RESET, 3 VDD | PASS |
| U1 AP63203 | 1 FB(+3V3), 2 EN, 3 VIN(+5V), 4 GND, 5 SW, 6 BST | PASS |
| C1, C8 electrolytics | pad 1 (+) on the rail | PASS |
| K1–K4 | coil has no polarity (Omron) | n/a |

## 3. Bottom-side assembly
- 123 bottom parts, **all SMD**; no THT on the bottom. Types: 42 R, 15 C, 18 D, 6 Q, 7 U (4× LTV-817S, U9, U16, …), 3 F, SW1, 30 TP pads, BT1 (DNP).
- Heaviest bottom parts: LTV-817S SMDIP-4 and SMA diodes — acceptable for second-side reflow (bottom first).
- Polarised bottom parts for first-article inspection: Q3, Q5, Q6, Q8, Q9, Q10, D1, D3, D11, D12, D20, D21, D32, D35, D36, D51, D53, D54, D61–D65, U9, U11–U16, SW1.
- CPL: side and rotation consistent with the board for all parts (R7F RD-179 check repeated in RD-185).
- THT on top (K1–K4, PS1, RV1, J1–J3, J6, J9, JP1) with SMD on the bottom → wave soldering needs a selective-wave pallet, or use selective/hand soldering. See RD-185.

## 4. Availability and lifecycle (critical / single-source parts)
| Part | Lifecycle | Notes | Alternate (not a drop-in approval) |
|---|---|---|---|
| Omron G5NB-1A4-EL-HA DC5 (K1–K4) | Omron lists G5NB-1A4-EL-HA as "in production" | price for this exact MPN not found; -SP (tube) is the same relay; **-CF** has Class F coil insulation | -SP: packing only. -CF / -PW: different suffix → **assessor must confirm the VDE model list** before use |
| Mean Well IRM-10-5 (PS1) | Active | 16–21 week factory lead time at some distributors | none approved (would change insulation evidence) |
| Littelfuse TMOV14RP300E (RV1) | Production / Active | 13–14 week lead time | TMOV14RP300EL2T7 (taped) — same part; other brands need assessor review |
| Espressif ESP32-WROOM-32UE-N4 (U2) | Active | ESP32-WROOM-32**U**-N4 (no E) is "Not For New Designs" — do not substitute | -N8/-N16 (larger flash) pin-compatible |
| WIZnet WIZ850io (LAN option) | Active | 6-week lead time | none (firmware dependent) |
| Schurter 3403.0279.11 UMT-H 3.15 A T (F1, F2) | Production | glass-tube SMD fuse, 1.5 kA breaking capacity | 3403.0279.23 is the same fuse, different packing |
| Amphenol 20021511 / 20021444 | verified in RD-173 | — | — |
| Passives / logic / TVS (Yageo, Murata, Nexperia, TI, Diodes, Littelfuse, ST, Semtech, WCH) | not checked one by one this round | common multi-source parts | check at quotation |

**Rule:** any alternate for K1–K4, PS1, RV1, F1/F2, J1, optos U11–U15 or the enclosure material is a safety-relevant change → assessor approval required (RD-189).

## 5. Correction of the R7F DNP list (BOM export artifact)
The R7F RD-179 report listed **21** DNP parts (BT1, U5, D39, C4, C7, C10–C12, C15, C17, C21, C23–C25, C30–C35, C63). That list is **wrong**. The KiCad BOM export grouped all 100 nF capacitors into one line (group by Value/Footprint/MPN), and the `${DNP}` column showed "DNP" for the whole group because one member, C25, is DNP.
- Verified on the board (`dnp` attribute) and in the schematic: DNP = **BT1, U5, C25, D39** only (as RD-170 already stated).
- Impact if the wrong list had been used for assembly: C4 (buck bootstrap BST–SW) missing → no +3V3; the decoupling on +3V3/+5V_PSU/VBUS/LAN_3V3 and the DI/PULSE/BTN/PSU_SENSE filter capacitors would also be missing. **This would have been a build-stopping error.**
- Fix: the R7G manufacturing BOM is exported grouped by Value + Footprint + MPN + DNP, and the DNP set is checked against the board attribute by script (RD-185/RD-188).
