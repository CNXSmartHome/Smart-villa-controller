> **Scope decision 2026-12-21:** Prototype First / Time to Market — see `R7H_PROTOTYPE_FIRST_PLAN.md` (blockers by gate A–D, future improvements frozen, EVT×5, market trial).

# EVT-R7H summary (Claude — hardware / DFM / BOM / safety prep)

Branch `hardware/svc100-din-evt-r7h-claude`, from `49433c6`. No tag. Nothing uploaded or sent to anyone. No firmware edits. Canonical, SVC-200 and RoomBus untouched. The R7G baseline PCB is unchanged (sha `117a9748…f38c`).
Fabrication, energization and 230 VAC: **NO-GO**.

| RD | Result | Commit |
|---|---|---|
| 190 BOM integrity | Per-reference tool + regression tests. C4 is in the BOM. D39 DNP rationale = RD-30. HMI J8 DNP attribute fixed. R7F BOM marked SUPERSEDED / DO NOT USE | 390a3c7 |
| 191 HMI relay safety | Calculation: an adjacent cable short puts **1.60 V** on the gate of the OFF relay → unintended ON likely, and the GPIO sees 55–110 mA. Compared resistor / buffer / disconnect. **Candidate C** (J6.7–10 NC): DRC 0 errors / 6 warnings (= baseline), ERC 0, copper diff changes only RLY1–4_CTRL, MAINS untouched. A 1k series resistor needs a re-layout of the J6 area (the auto-route gave 18–22 mm stubs and was rejected). **Not merged — awaiting approval** | 3741967 |
| 192 Certification evidence | DE 2-043198 / CN244P0C 001 recorded as **cited, not held**. IRM-10 applicability checklist P1–P9. PS1 back-feed: USB is blocked by D1; **jig T3 back-feeds → split into T3a/T3b**; +5V_FIELD back-feed risk (new M14). Mean Well and Omron drafts **not sent** | 4b58d8a |
| 193 Firmware handoff | F1/F2/F3 release blockers (F2 probably fixed by Codex FW-03 — to confirm). F4 split into a–f. U2 = WROOM-32UE-N4, 23/23 pins match. **New F16** (DIN target guard) | d0e670e |
| 194 Mfg revalidation | Real exports of all 3 boards. Gerber/drill identical to R7G. Per-variant CPLs. bom_integrity PASS on 4 runs plus the negative control. DRC as-is. **No fiducials** (M1). THT = selective/hand. SHA-256 manifest + zip `b750a7f4…` | f5da245 |
| 195 Review prep | Pack index, matrix M1–M14, gates G1–G14: **0/14 physical, 0/14 independent**. Priority list P0 → P2 | e2841ba |

**Decisions needed from the user:**
1. RD-191: adopt candidate C (the HMI relay LEDs go dark until the HMI board gets an I2C expander), or re-lay the J6 area for 1k resistors.
2. RD-194 M1: add fiducials before ordering boards.
3. Approve sending the Mean Well and Omron drafts, and the earlier CHINT / Nexperia drafts. **None of them have been sent.**
4. Provide the PDFs of DE 2-043198 / CN244P0C 001, if you have them.
