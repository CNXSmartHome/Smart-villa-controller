# R8 A7 — Alternative terminal supplier comparison and PCBA cost

**Reviewer A6 requirements**
- Phoenix T6 stays the reference candidate; it is not locked as the production supplier.
- Evaluate qualified alternatives from DEGSON, KANGNEX, KEFA, DORABO or other suitable manufacturers.
- PCBA cost at 100 units must be ≤ $40 (SVC-100) and ≤ $48 (SVC-200), with no loss of safety, ratings, installation quality or function.
- J_PWR loop-through is not rated for EVT; the 7.5 A request is withdrawn and power is distributed externally.

## 1. Candidates

| Supplier / family | Concept | Data found (source) | Ratings | Mating pair | Status |
|---|---|---|---|---|---|
| **Phoenix PST + PTDA** (T6, reference) | Single-level header, plug with 2 push-in connections per position | PST 1,3/6-5,0: 12 A, 320 V; PTDA 2,5: 13.5 A, 400 V; PST 1,0 + PTDA 1,5 @ 3.5: 8 A, 240 V (Phoenix pages) | 5.0 mm: 12 A / 320 V; 3.5 mm: 8 A / 240 V | Same manufacturer | Reference |
| **KEFA KF2EDGRH-3.81-2×nP** (two-level header) | Two independent levels per header: double the positions in the same length; RB/bus in and out on separate positions (no shared contact) | JLC DB: 300 V, 8 A, right angle, 2×2…2×10 P; stock e.g. C577690 (2×8P, 928 pcs), C577686 (2×4P, 956 pcs) | Header 8 A / 300 V | Plug KF2EDGKDR-3.81 (spring, top entry): JLC DB 7 A, 160 V → **pair rating 7 A / 160 V** | Candidate, datasheet + drawing [VERIFY] |
| **KEFA KF2EDGRH-5.08-2×nP** | Same, 5.08 mm | LCSC listing C577726 (2×8P): 300 V, 15 A | Header 15 A / 300 V | Plug KF2EDGK-5.08 (screw) or push-in variant **[VERIFY]** | Candidate |
| **KEFA KF2EDGRH-3.5-2×nP** | Same, 3.5 mm | JLC DB: 300 V, 10 A | 10 A / 300 V | KF2EDGKDR-3.5 spring plug: 8 A / 300 V (JLC DB) → **8 A / 300 V** | Candidate |
| **KANGNEX WJ2EDGKA-5.08** (plug) | Single-level plug | Kangnex drawing (LCSC): UL 300 V / 10 A, IEC 320 V / 15 A, 2.5 mm², contact resistance 20 mΩ | 10 A UL | Kangnex header family **[VERIFY two-level header]** | Data only |
| **DEGSON 2EDGKDF-5.0** | Plug with push button, 2.5 mm² | TME listing: 2.5 mm², 26–12 AWG, −40…105 °C, UL / CE | **[VERIFY A / V]** | DEGSON header **[VERIFY]** | Data only |
| **DORABO** | DB2EK-style pluggable | Not yet found for two-level | — | — | Not evaluated |

**Qualification rule.** Header and plug must come from the same manufacturer as a mated pair, with that manufacturer's drawing and rating for the pair. Each candidate needs:
- the pair rating;
- contact resistance;
- wire range and strip length;
- retention force;
- UL / IEC files;
- a 3D model for the U22 fit.

None is qualified yet. KEFA two-level is the most complete candidate found in JLC stock.

## 2. Electrical check: KEFA two-level plan versus needs

| Group | Pitch | Positions (SVC-100 / SVC-200) | Worst current | Pair rating | OK? |
|---|---|---|---|---|---|
| J_PWR (24 V in, 0 V), J_OUT, J_DI, J_AUX, J_OUT56 | 5.08 two-level | 14 / 22 | 4.5 A (F1) | 15 A header; plug **[VERIFY]** | Pending plug |
| J_RB in + out, J_BUS2 in + out, J_BUS3 in + out, J_PULSE, J_IR | 3.81 two-level | 23 / 31 | 1.2 A (RoomBus eFuse) | 7 A / 160 V | Yes; 160 V ≫ 24 V SELV |

**Functional difference from T6.** RoomBus and bus daisy-chains use **separate positions** for in and out (A4 style), not two connections on one position. Neither the twin-ferrule nor the shared-contact concern applies.

## 3. PCBA cost against targets (`calc/terminal_cost_a7_out.txt`, all [ESTIMATE])

PCBA here = PCB-mounted parts + both PCBs + assembly. Field plugs and housing are listed separately.

| Variant | @100 PCBA, Phoenix PST headers | + PTDA plugs | @100 PCBA, KEFA two-level headers | + plugs | Target |
|---|---|---|---|---|---|
| SVC-100 | $32.37 | +$16.88 | **$29.70** | +$4.44 | ≤ $40 → both OK for PCBA |
| SVC-200 | $40.81 | +$24.83 | **$36.77** | +$6.36 | ≤ $48 → both OK for PCBA |

**Note.** If the plugs count as part of the PCBA cost, the Phoenix T6 total is $49.25 (SVC-100) and $65.64 (SVC-200), over both targets. KEFA with plugs is $34.14 and $43.13, under both targets.

**Price inputs are estimates.** Needed: LCSC/JLC unit prices for KEFA, and a Phoenix quote.

## 4. Recommendation [REVIEW / PO]

- **A8 schematic:** keep Phoenix T6 as the reference footprint set, and add KEFA two-level as a footprint-compatible **alternate layout variant**.
- Pitches differ (5.0/3.5 vs 5.08/3.81), so the layout cannot be shared without a dedicated choice.
- **PO decision required:** which pitch family to lay out for EVT.
- Fit in the BC 107,6 U22 housing must be proven with vendor STEP files for **both** candidates.
