# RD-A12-06 — layout convergence and EVT dashboard

## ECO-DEC-1 courtyard overlaps (54 at A11)
- `gen/a12_dec_place.py` re-placed C62–C86.
  - It keeps a 0.15 mm courtyard margin to same-side parts and to all THT parts.
  - It scores the decoupling loop as the cap +3V3 pad to IC VCC pad distance, plus the cap GND pad to the nearest IC GND pad, with a 1 mm via penalty when the cap sits under the IC on the opposite side.
  - Plan: `reports/a11/a12_dec_plan.json`. KiCad `move_component` applied it, including flips.
- Results (KiCad MCP check, whole board):
  - **0 same-side or THT courtyard overlaps involving C62–C86.**
  - The checker lists 34 pairs, but all of them are SMD parts on opposite sides. The MCP check does not separate layers, so these are not physical conflicts.
  - The 4 pre-existing touching overlaps (C24/TP8, D4/U10, R109/R27, R59/U44; each < 0.04 mm²) were cleared by 0.13–0.15 mm nudges.
  - **Whole board: 0 same-side/THT courtyard overlaps.**
- Loop quality:
  - 12 caps have a loop ≤ 6 mm.
  - 13 caps have a loop of 6–14 mm (C62, C66, C67, C70–C76, C78, C81, C86). The 74LVC logic cluster is too dense to do better without re-placing the logic area itself, which is the next layout step.
  - Pad polarity on flipped parts was not re-checked against the score [VERIFY in the editor].
- Pad-net parity: 0 / 1,152.

## Pre-existing DRC (PCB A, KiCad 10, rules unchanged)
- 432 violations: **25 errors**, 407 warnings (silk 398, silk-edge 9). The warnings are silkscreen only.
- **All 25 errors are pad-to-pad clearance of 0.15 mm < 0.2 mm on the 5 × 74LVC1G74DCU (VSSOP-8, 0.5 mm pitch):** U5, U15, U19, U22, U25.
- Proposed fix without relaxing any rule: **ECO-PKG-1**, change these to SN74LVC1G74**DCT**R (C840104, Texas Instruments, SSOP-8 0.65 mm, 1,148 pcs), same die and function.
  - These are safety latches, so IR-AVL-01 requires an approved ECO. ECO-PKG-1 is entered as **Proposed**. The baseline is not changed.
  - DRC on the new footprint must be confirmed after approval [VERIFY pad width of KiCad SSOP-8_2.95x2.8mm_P0.65mm].
- Terminal blocks J1–J7 overhang the board edge by 0.495 mm (pluggable terminals at the edge, A8 design). This is noted, not an error.
- PCB B: the A9 issues (ESP32 0.2 mm vias, USB-C NPTH) still need a footprint/CM decision. No routing has started, so there is no new DRC on PCB B.

## EVT blocker dashboard (A12)

| # | Blocker | Status | A12 evidence |
|---|---|---|---|
| E0 | BOM integrity + AVL change control | **PASS (data only)** | A12-01: AVL baseline + ECO register locked; 48/48 mutations |
| E1 | V-7 RS-485 | OPEN | A12-02: CM node 69–87 V > THVD ±70 V; cold 57 V miswire 0.39–1.06 W in the TISP; TI/Bourns enquiries drafted (not sent) |
| E3 | OVP / 5× rule | OPEN → candidate | A12-03/04: LT3086 allows C9 150–180 µF, so the 5× rule can be met; C9 polymer sourcing OPEN |
| E4 | 3V3 architecture | candidate | LT3086EFE single rail (ECO-PWR-1 Proposed); split kept as fallback |
| E11 | **IR-PWR-01** buck pass-through | OPEN → candidate | C7/C8 50 V parts identified; TPS26624 input barrier; faults separated |
| E5 | ECO-DEC-1 placement | **PASS (CAD)** | 0 real overlaps; loop length on 13 caps to improve with the logic re-place |
| E6 | Pre-existing DRC | OPEN → candidate | 25 errors = 5 VSSOP latches → ECO-PKG-1 Proposed |
| E7 | Routing, Schematic Freeze | OPEN | after E1/E3/E6 decisions |
| E8 | Mating | OPEN | PO drawings/STEP |
| E10 | Width | **CONDITIONAL** | 99 mm applied on both boards; 98.5 mm deferred; printed sample pending |

**Gates: Schematic Freeze, fabrication, energizing, fault injection, 230 VAC, external upload, production tag/release remain NO-GO.**
