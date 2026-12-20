# EVT Manufacturing Coordination — SVC-100 DIN (R7I, Wi-Fi only, 5 units)

Claude's role from 2026-12-21: **EVT Manufacturing Coordinator** (no longer hardware designer).

| Duty | Document |
|---|---|
| Keep R7I unchanged (change control) | `R7I_CHANGE_CONTROL.md` |
| DFM pack for the factory (prepared, **not sent**) | `DFM_PACK_INDEX.md`, `FAB_AND_ASSEMBLY_NOTES_EVT.md`, `STENCIL_CLOSURE_EVT.csv` → staging folder `_review_export/R7I_DFM_pack/` |
| Pre-build safety assessment | `PRE_BUILD_SAFETY_PACK.md` |
| Parts purchasing plan for 5 units | `PROCUREMENT_EVT5.md`, `PROCUREMENT_EVT5.csv` |
| Prototype assembly and test steps | `ASSEMBLY_AND_TEST_EVT.md` |
| Support Codex on interface conflicts | `INTERFACE_CONFLICT_LOG.md` |
| Overall gates | `../r7i/EVT_RELEASE_CHECKLIST.md` (single list) |

Rules that stay in force:
- No PCB order, no 230 VAC, nothing sent outside without the user's approval.
- No new functions. Safety requirements are not lowered.
