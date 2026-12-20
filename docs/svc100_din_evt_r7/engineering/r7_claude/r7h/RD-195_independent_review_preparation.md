# RD-195 — Independent electrical-safety review preparation (R7H)

This document **prepares** material for an independent assessor. **It is not an approval and not an assessment result.**
"ห้ามถือว่าการตรวจโดย AI หรือ CAD เป็นการรับรองความปลอดภัยอิสระ" (an AI or CAD check is not independent safety approval).
Every item keeps three results apart: **CAD screening**, **physical testing** and **independent approval**.
At R7H, **physical testing = not done for every item** and **independent approval = not given for every item**.

## 1. Submission pack for the assessor (local files, uploaded nowhere)

| # | Document | Where |
|---|---|---|
| 1 | Product description, intended use (DIN rail, consumer unit, 230 VAC, OVC III, PD2 in the enclosure, 4 × relay outputs, SELV I/O) | `docs/SVC100-HARDWARE-INTERFACE.md` §1–§3 |
| 2 | Schematic PDF + netlist (R7G baseline) | to be exported to the pack on request (KiCad `sch export pdf`) |
| 3 | Gerber / drill / assembly drawings / BOM / CPL | `_review_export/R7H_mfg_pkg/` (sha256 in `R7H_SHA256SUMS.txt`; zip `b750a7f4…1510`) |
| 4 | Insulation coordination matrix (R7H) | `R7H_insulation_coordination_matrix.csv` (M1–M14) |
| 5 | Safety gates G1–G14 + R7H status | §3 below |
| 6 | CAD clearance/creepage evidence (iso_check R7E, RV1 R7G) | `r7f/evidence`, `r7g/RD-180` |
| 7 | Component evidence: PS1, K1–K4, F1/F2, RV1 | RD-174, RD-175, RD-192 (register EV-PS1-01…05, EV-K-01/02) |
| 8 | Single-fault analysis of the relay drive (H1) + candidate | RD-191 |
| 9 | Relay fail-safe architecture (EN / '123 keep-alive / RLY_INH) + firmware findings | interface spec §4–§6, RD-193 |
| 10 | Mechanics: enclosure, openings, screws, IP20 | R7G RD-184 + mech package R7G |
| 11 | Test plans: SELV jig (RD-187, amended R7H), type tests needed (§5) | RD-187, RD-189 |
| 12 | Open questions for the assessor | §4 |

## 2. Questions the assessor must settle first (they change everything after them)

1. **Which product standard?** For example EN 60730-1 (automatic electrical controls), EN 60669-2-1 (electronic switches for household installations), or EN 62368-1. This decides creepage values (6.4 mm vs others), PD, the material group, GWT and the type tests.
2. Is the installation **OVC III** inside the consumer unit, or does an SPD/upstream device allow OVC II?
3. Is the relay case (K1–K4) **not** to be counted as insulation to the outside (current project assumption), and what does the assessor need for M4?
4. Is PS1 accepted as a component on the strength of the CB certificate (once held), or does it need a separate test in the final product?
5. F1/F2 1.5 kA breaking capacity vs the prospective short-circuit current at the installation point.

## 3. Safety gates G1–G14 (R7H)

| Gate | Item | CAD screening | Physical testing | Independent approval | What R7H changed |
|---|---|---|---|---|---|
| G1 | MAINS ↔ SELV copper (M1) | PASS-SCREEN ≥ 8.5 mm | not done | not given | — (baseline unchanged; candidate C does not touch MAINS) |
| G2 | Relay coil ↔ contact internal (M2) | n/a | n/a | not given | Request for VDE 137575 updated (**not sent**) |
| G3 | Relay pads (M3) | PASS-SCREEN | not done | not given | — |
| G4 | Relay case → off-board SELV (M4) | per item, strict FAIL / Level-C PASS | **required** | assessor decision | Candidate C removes the relay gate nets from the HMI cable (functional; does not fix insulation) |
| G5 | PS1 input ↔ output (M5) | n/a | incoming label | not given | CB DE 2-043198 / CN244P0C 001 recorded as **cited, not held**; applicability checklist P1–P9 |
| G6 | PS1 pads (M6) | PASS-SCREEN | not done | not given | — |
| G7 | Field wiring J1 ↔ J2/J3 (M7) | PASS-SCREEN | n/a | not given | + new rule: J3.8 5V field is an output only (no back-feed) |
| G8 | Accessible surfaces / IP20 (M8) | openings only | **required** | not given | — |
| G9 | Accessible SELV ports (M9) | PASS-SCREEN (CAD part) | not done | not given | depends on G2/G5 |
| G10 | Screws (M10) | screw2 needs a decision | not done | assessor decision | — |
| G11 | Materials / GWT (M11) | n/a | glow-wire | not given | — |
| G12 | Electric strength, finished unit (M12) | n/a | **required** | not given | — |
| G13 | RV1 fit | CAD CLOSED | solder inspection | not given | — |
| G14 | Fusing F1/F2 | n/a | n/a | not given | — |

**Count:** CAD PASS-SCREEN / CAD CLOSED for 6 items (G1, G3, G6, G7, the CAD part of G9, G13). G4 CAD is analysed per item and needs a decision. **Physical tests closed: 0/14. Independent approvals: 0/14.**

Items outside the 14 gates that the assessor should see (functional safety / single fault):
- **M13 / H1** relay gates on the HMI cable — candidate C (RD-191).
- **M14** PS1 back-feed through +5V_FIELD (RD-192).
- Firmware release blockers F1/F2/F3 (RD-193): remote/local relay control during failsafe, and the safe-off race and OTA acceptance. These affect safety functions that rely on software.

## 4. Priority order for closing before **approving a prototype build** (EVT PCB order)
"Approving a prototype build" here means only the permission to order bare boards and assemble for an **SELV-only bench**. 230 VAC stays NO-GO until the later steps.

| Priority | Item | Why it comes first | Owner | Closing evidence |
|---|---|---|---|---|
| P0-1 | **H1 decision (RD-191):** adopt candidate C or another option. After that, tidy the routing, then DRC/ERC/copper diff again | Changes copper → must be settled **before** ordering boards, or it costs a respin | User + reviewer + Codex (interface) | Approved candidate + DRC/ERC report |
| P0-2 | **M1 fiducials (RD-194):** add or not (copper/mask change) | Same: must be decided before ordering | User / assembler | Decision + DRC again |
| P0-3 | Independent review of the MAINS layout (G1, G3, G6, G4 CAD) by the assessor, **before ordering** | Mains layout errors are expensive and dangerous if found later | Independent assessor | Assessor's written report |
| P0-4 | Product standard + OVC (§2 Q1–Q2) | Sets the numbers for every gate | Assessor | Written answer |
| P1-1 | PS1 certificate DE 2-043198 + report CN244P0C 001 into the evidence register, check P1–P7 | Needed before any mains test | User / Mean Well | PDF + checklist |
| P1-2 | Omron VDE 137575 (G2, M4 data) | Same | User (send the draft when approved) / Omron | PDF |
| P1-3 | Mean Well back-feed answer (M14, jig T3) | Decides the jig and the installation rules | Mean Well | Written answer |
| P1-4 | Firmware F1/F2/F3 closed by Codex + FW-03 bench evidence (SELV) | Before any real load | Codex | Review + bench log |
| P2-1 | SELV bench (jig T1–T15, PS1 not fitted / T3b), keep-alive timing, H3 C13 spread | Proves the SELV part of the safety functions | Bench (qualified person) | Bench record |
| P2-2 | Physical tests G8, G12, G4 sample, G11 | Only at a test house, after P0/P1 | Test house | Test reports |
| P2-3 | F1/F2 prospective current (G14), GWT for the enclosure/terminals | Installation and materials | Assessor | Report |

**Minimum before an SELV prototype order:** P0-1 … P0-4 closed. **Before 230 VAC:** all of P1 and P2-1 closed, plus independent approval.

## 5. Statement
Nothing in R7H closes a safety gate. CAD screening and calculations support the review but replace neither physical testing nor independent approval.
