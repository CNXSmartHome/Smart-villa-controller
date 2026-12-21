# R8-SCH-C6-A4 — Verification summary and deliverable index

Branch `hardware/svc100-din-r8-claude`, based on `5b2324e`.
Common platform: DIN 6M, two stacked 4-layer PCBs. SVC-100 = 4 outputs, SVC-200 = 6 outputs, with separate assembly variants.

| # | Reviewer deliverable | File | Result |
|---|---|---|---|
| 1 | A4 schematic PDF, both PCBs | `hardware/kicad/r8_claude/reports/a4/R8_A4_PCB_A_Power_Output_Safety.pdf`, `R8_A4_PCB_B_CPU_Comm.pdf` | Generated from the ERC-checked files |
| 2 | ECO disposition with traceability | `R8_SCH_A4_ECO_DISPOSITION.md`; revised ECO-3R/5R/9R in `R8_SCH_A4_REVISED_ECO_PROPOSALS.md` (not incorporated) | ECO-1/2/4B/6/7, CPU_PRESENT and variants implemented; 3/5/9 open; 8 firmware-only; 10 open |
| 3 | FMEA / single-fault | `R8_SCH_A4_FMEA.md` | Delta on A3; latent SFL-path faults listed for review |
| 4 | Timing and worst-case calculations | `calc/eco1_timing_a4.py` (+out), `calc/eco4b_shdn.py` (+out) | Datasheet-limit arguments; T1–T4 open |
| 5 | Native ERC + netlist parity | `reports/a4/ERC_NETLIST_A4.md`, `NETCHECK_*.md`, `B2B_PARITY.md` | KiCad 10: 0 errors / 0 warnings on both; parity 0; B2B 40/40 |
| 6 | Common PCB placement, both variants | `a4/placement_A4_PCB_{A,B}_SVC{100,200}.png`, `a4/placement_mockup_a4.py` (+out) | Area: PCB A 60 % / 74 %, PCB B 36 % / 37 % (single side, ×1.8 routing factor) |
| 7 | 6M mock-up with connector access evidence | `a4/mockup_a4_svc200.stl`, `_boxes.json`, `mockup_a4_iso.png`, out §2–3 | **SVC-200 terminals do not fit one level (T-FIT)**; LC-1 DIP access; plug path 2.27 mm with PCB B 58 mm |
| 8 | BOM + cost 100/500 | `R8_SCH_A4_BOM.csv`, `calc/bom_a4_out.txt` | SVC-100 ≈ $33 @100 / $26 @500; SVC-200 ≈ $39 @100 / $31 @500 [ESTIMATE, not a quote] |
| 9 | Thermal and power budget | `a4/thermal_power_a4_out.txt` | +7…+18 K housing; F1 over at 0.5 A/coil (PWR-1) |
| 10 | Codex handoff | `R8_CODEX_HANDOFF_BUS_MANAGER.md` §13 (FW-A4-1…8) | — |
| 11 | Open-item register | `R8_SCH_A4_OPEN_ITEMS.md` | — |
| — | SVC-X4 spec | `R8_SVC_X4_INTERFACE_SPEC.md` (unchanged, interface study only) | — |

Schematic changes made during A4 that were not explicitly requested, each with its reason:
- PCB B length 64 → 58 mm, to keep the plug withdrawal path clear.
- B2B pin map re-ordered so that CPU_PRES1/2 are guarded by GND pins.
- RB_PWR_FLT now read on TCA #2. In A3 it was a test point only.
- RAIL_RB_X naming defect fixed (found by ERC).

Not done, and not claimed:
- Production layout, CNX footprints, vendor STEP fit, real quote.
- Any bench evidence.
- Any PASS of a safety gate.
