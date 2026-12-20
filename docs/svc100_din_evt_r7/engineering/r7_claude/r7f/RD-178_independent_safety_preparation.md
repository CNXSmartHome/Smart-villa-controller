# RD-178 — Independent safety review: evidence pack and questionnaire

**Status: preparation only. No safety gate is closed by this document.** Every item that needs a decision is marked
**ASSESSOR DECISION** or **PHYSICAL TEST REQUIRED**. CAD screening results are kept apart from physical tests and from
the independent approval (column "Evidence class").

Fabrication, physical energisation and 230 VAC remain **NO-GO**.

## 1. F4 evidence pack (what the assessor receives)

| # | Evidence | File | Class | Status |
|---|---|---|---|---|
| E1 | Insulation coordination matrix (M1–M12) | `r7f/R7F_insulation_coordination_matrix.csv` | CAD + ratings | current (M5 updated in RD-174) |
| E2 | F4 relay package and questions | `r7e/RD-168_F4_independent_review.md` | ratings | unchanged |
| E3 | F1 per-item CAD verification (J6, harness, U2, U.FL, screw2, LAN) | `r7e/RD-167_F1_insulation_verification.md` | CAD | unchanged |
| E4 | Copper isolation check, all layers, MAINS ↔ SELV ≥ 8.5 mm | `r7e/evidence/R7E_final_iso_check.txt` | CAD | R7F copper unchanged on MAINS (RD-173 changed SELV J9 drill only) |
| E5 | DRC/ERC/parity of the R7F boards | `r7f/R7F_RD173_main_drc.json`, `…_adapter_drc.json`; RD-179 final run | CAD | see RD-179 |
| E6 | Omron G5NB-EL datasheet K270-E1-05 (public) | to be attached as PDF by the reviewer request | manufacturer | available |
| E7 | **VDE certificate 137575** (scope, standard edition, conditions, model list) | — | certificate | **NOT RETRIEVED** (see §2) |
| E8 | UL E41515 conditions of acceptability (G5NB-EL) | — | certificate | NOT RETRIEVED |
| E9 | Mean Well IRM-10 datasheet 2025-08-08 + PCN (61558 label) | `r7f/RD-174_PS1_OVC3.md` | manufacturer | datasheet read; certificate text not retrieved |
| E10 | RV1 TMOV lead/drill finding and MAINS candidate | `r7f/RD-175_RV1_TMOV.md`, `hardware/kicad/candidates/R7F_RD175_RV1_drill1p1/` | CAD | candidate awaits approval |
| E11 | Relay control / keep-alive design (functional, not insulation) | `r7f/RD-176_firmware_board_profile.md` | design | bench pending |

## 2. VDE 137575 — retrieval attempt (2026-12-20)
- Public web search: no copy of certificate 137575 found; Omron's IA "VDE certification" pages cover industrial-automation relays, not the G5NB PCB relay.
- VDE online catalogue (`vde.com/tic-en/marks-and-certificates/vde-approved-products/search`): reachable, but a cookie-consent dialog blocks the search form. Consent was **not** given on the owner's behalf, so the search did not run. The owner can run it in a browser: Certificate No. `137575` → detail → save the page/PDF to `r7f/evidence/`.
- Omron request text: `r7e/OMRON-VDE-137575-REQUEST.txt` — **still DRAFT, NOT SENT.**
- Consequence: M2 (coil ↔ contact creepage 6.0 mm vs 6.4 mm, PD of the reinforced rating) stays **ASSESSOR DECISION**. The datasheet statement "VDE 137575" is not used as a blanket PASS (R7E rule).

## 3. Off-board SELV items — one by one (CAD, R7E assembly, worst case after tolerance)

Criteria (from RD-167):
- **Strict:** ≥ 8.5 mm from the SELV part to any MAINS housing and pin, no credit for any housing.
- **Level-C:** ≥ 8.5 mm to the *live (contact) half* of the relay/PS1 housing and to its pins, i.e. the coil-end half of the sealed relay case and the encapsulated DC-output end of PS1 are credited as insulation.

| Item | Nearest MAINS part | Housing (strict) | Live half | Pins | Strict | Level-C | Mitigation if Level-C is not accepted (SELV side only) | Evidence class |
|---|---|---:|---:|---:|---|---|---|---|
| **J6** JST PH 10-pin (HMI) | K4 case, coil end | 1.35 | 11.60 | 12.88 | FAIL | PASS | ≥ 0.4 mm insulating barrier (PC/Formex, V-0) between K4 coil end and J6, or rotate/move J6 | CAD |
| **HMI harness** | K4 case top, coil end | 1.34 | 11.55 | 13.65 | FAIL | PASS | specify 300 V-rated wire (e.g. UL1007/1061) + barrier; dress away from K4 | CAD |
| **U2** ESP32 module (shield = GND) | K2 case, coil end | 3.50 | 13.75 | 15.00 | FAIL | PASS | barrier, or move U2 (SELV-only layout change) | CAD |
| **U.FL / antenna cable** | K4 case, coil end | 5.30 | 15.55 | 17.38 | FAIL | PASS | re-route higher using the FPC clips; jacket not credited | CAD |
| **screw2** M3×14 (accessible, rear) | PS1 case, DC-output end | 5.25 | 27.48 | 45.05 | FAIL | PASS | nylon screw or insulating cap on the head | CAD |

None of these five is closed by the relay certificate or the PS1 certificate (R7E rule).

## 4. Conditions under which the Level-C screening was made (must all hold for it to mean anything)
1. Relays are the **fully sealed** G5NB-1A4-EL-HA (RT III) — no internal air path from contacts to the case exterior; the coil end of the case carries only the coil pins.
2. The relay case material is UL94 V-0, PTI ≥ 250 (datasheet) and is intact (no cracks, no flux ingress) — a production/incoming-inspection condition.
3. PS1 is a **fully encapsulated** Class II module (IRM-10-5), AC pins at the far end; only the DC-output end faces screw2.
4. Pollution degree 2 inside the closed DIN enclosure (to be confirmed by the assessor; PD3 would change creepage, not the clearance screening).
5. Altitude ≤ 2000 m; OVC III mains with RV1 fitted.
6. Distances are CAD values from the R7E assembly model with stated tolerances; harness and cable positions assume the dressing in the work instruction. **No measurement on a built unit.**
7. Basic-vs-reinforced: the off-board SELV parts must be separated from contacts by **reinforced** insulation; Level-C credits the relay/PS1 housing as part of that, which is exactly the question for the assessor.

## 5. Safety review questionnaire (for the independent assessor)

Product: SVC-100 DIN EVT, 230 VAC 50 Hz, DIN-rail controller in a consumer unit, 4 relay outputs (G5NB-1A4-EL-HA DC5), PS1 IRM-10-5, SELV logic (ESP32), optional LAN.
Candidate standard: IEC 60730-1 (with -2-x as applicable); alternative 60669-2-1 — **Q0 asks which.**

| # | Question | Context / our data | Needed to close |
|---|---|---|---|
| Q0 | Which product standard and edition apply (60730-1 vs 60669-2-1 vs other)? | DIN unit, switches lighting/loads | all gates |
| Q1 | Is G5NB-1A4-EL-HA accepted as a certified component providing reinforced coil↔contact insulation with 6.0/6.0 mm (project value 6.4 mm creepage)? Which standard edition must certificate 137575 cite? | RD-168 §1; E7 not retrieved | M2 |
| Q2 | PD2 or PD3 inside the closed enclosure? Does RT III change it? | §4.4 | M2, M4 |
| Q3 | Can the sealed relay case (coil-end half) be credited for J6, HMI harness, U2, U.FL (Level-C), or is distance to the contact pins / a barrier required? | §3 | M4 |
| Q4 | Can the PS1 encapsulation be credited for screw2 (5.25 mm to the case, 27.48 mm to the AC half)? | §3 | M10 |
| Q5 | PS1: is IEC/EN 61558-1/-2-16 OVC III (datasheet 2025-08-08) sufficient, and must we verify the 61558 label/date code on delivered units? | RD-174 | M5 |
| Q6 | RV1: is the TMOV14RP300E acceptable as the OVC III argument, and is the drill change (candidate, RD-175) required before fabrication? | RD-175 | M5, DFM |
| Q7 | Required physical tests and order: insulation resistance, electric strength (value?), impulse, creepage/clearance measurement on samples, test finger/IP20, glow-wire/GWT for terminals & enclosure, temperature rise at 4 × rated load | M8, M11, M12 | physical gates |
| Q8 | Is a functional-safety argument needed for the relay keep-alive / fail-safe (software Class B/C under 60730-1 Annex H)? | RD-176 | firmware gate |
| Q9 | Field-wiring segregation: is the installation-instruction requirement enough for J1 vs J2/J3? | M7 | M7 |
| Q10 | Which documents must be in the final technical file (BOM with MPNs, certificates, layout reports, test reports)? | this pack | release |

## 6. Open — owner actions (not done by Claude)
- Run the VDE catalogue search for 137575 in a browser and save the result (or approve sending the Omron request).
- Approve or reject the RV1 MAINS candidate (RD-175).
- Choose the independent assessor and send this pack (no upload was made).
