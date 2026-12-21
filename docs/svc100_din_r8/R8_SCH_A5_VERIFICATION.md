# R8-SCH-C6-A5 — Deliverable index (response to the Independent A4 Review)

Branch `hardware/svc100-din-r8-claude`, based on `a138d0e`.

| # | A5 deliverable (reviewer Group F) | File | Status |
|---|---|---|---|
| 1 | Revised ECO-3R / 4B→4C / 5R / 9R | `R8_SCH_A5_REVISED_ECO_PROPOSALS.md`, `calc/eco4c_uvlo*` | 4C drawn as candidate; 3R/5R/9R concept only |
| 2 | A5 schematic candidate | `hardware/kicad/r8_claude/svc_pwr.kicad_sch`, `svc_cpu.kicad_sch`, PDFs in `reports/a5/` | 3 ERC iterations, final 0/0 |
| 3 | B2B pinout + single-fault matrix | `gen/a5_common.py`, `calc/b2b_a5_check_out.md`, `reports/a5/B2B_PARITY.md` | 2×34; 0 adjacency failures, 0 diagonal residuals; 68/68 parity |
| 4 | Corrected FMEA + ECO-6 equivalence | `R8_SCH_A5_FMEA.md` (D-01…D-05, REQ-RB-1) | A4 contradictions corrected |
| 5 | CNX footprint library | `hardware/kicad/r8_claude/footprints/CNX_FOOTPRINT_LIBRARY_SPEC.md` | Build sheet only, 0 footprints |
| 6 | Vendor-based 6M mechanical study | `a5/R8_A5_MECHANICAL_STUDY.md` | Vendor data used; no fit claimed |
| 7 | Dual-level terminal placement + wiring access | `a5/terminal_plan_a5.py` (+out) | Plan T6, PO decision |
| 8 | Thermal, SOA, power | `calc/eco7_soa_a5_out.txt`, `calc/rail_monitor_a5_out.txt`, `calc/ka_trigger_a5_out.txt`, A4 `a4/thermal_power_a4_out.txt` | SOA calc done with provisional values |
| 9 | BOM + variants | `R8_SCH_A5_BOM.csv`, `calc/bom_a5_out.txt` | SVC-100 ≈ $34 @100 / $27 @500; SVC-200 ≈ $40 / $32 [ESTIMATE] |
| 10 | Native ERC + netlist parity | `reports/a5/ERC_NETLIST_A5.md`, `NETCHECK_*.md` | KiCad 10: 0/0; parity 0 |
| 11 | DFT + bench plan | `R8_SCH_A5_DFT_PLAN.md` | PT-01…PT-10, B-13…B-15 (not executed) |
| 12 | Codex handoff | `R8_CODEX_HANDOFF_BUS_MANAGER.md` §14 | FW-A5-1…6 |
| — | Open items | `R8_SCH_A5_OPEN_ITEMS.md` | — |

**A5 schematic changes**
- **D-01:** KA trigger AC-coupled.
- **D-02:** NOR presence, GND-referenced.
- **D-04:** B2B 2×34 with guard pins.
- **D-05:** two rail supervisors feed TRIP_OK. Blanking now starts from KA_EN1·KA_EN2 and has fast discharge.
- **ECO-4C:** eFuse enabled through its UVLO pin.
- **LC-1:** termination/bias DIP switches moved to PCB B.
- **DFT:** new test points.
- **ECO-7 sequencing:** driver enables gated by RAIL_OK_x.

**Not done / not claimed:** footprints, vendor CAD fit, layout, quote, any bench result, any closed safety gate.
