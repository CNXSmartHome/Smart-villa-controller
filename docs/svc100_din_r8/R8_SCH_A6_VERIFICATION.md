# R8-SCH-C6-A6 — Deliverable index (response to the Independent A5 Review)

Branch `hardware/svc100-din-r8-claude`, based on `292e16a`.

| # | Reviewer A6 deliverable | File(s) | Status |
|---|---|---|---|
| 1 | Updated schematic + ECO disposition | `svc_pwr/svc_cpu.kicad_sch`; `reports/a6/R8_A6_*.pdf`; `R8_SCH_A6_SAFETY_ANALYSIS.md` (disposition per D-item); `R8_SCH_A6_REVISED_ECO_PROPOSALS.md` | Drawn: D-02 rev (GSENSE), D-05 seen-latches, T6 terminals, B2B 2×36 |
| 2 | Revised B2B + ground-loss FMEA | `R8_SCH_A6_SAFETY_ANALYSIS.md` §1–2; `calc/b2b_a6_check_out.md` | A5 error corrected |
| 3 | CNX footprint library (actual files) | `footprints/CNX.pretty/*.kicad_mod`, `cnx_fp_gen.py`, `fp-lib-table` | 5 of about 14 footprints |
| 4 | T6 vendor CAD fit | — | **Blocked: PO to provide STEP** |
| 5 | Terminal MPN + wiring access | `a6/R8_A6_TERMINALS_MECHANICAL.md` | MPNs and ratings done; access needs CAD |
| 6 | SOA, power, thermal | `a6/R8_A6_SOA_POWER_THERMAL.md` | Updated |
| 7 | OVP + bus-protection feasibility | `R8_SCH_A6_REVISED_ECO_PROPOSALS.md` | Concept / feasibility |
| 8 | BOM 100/500 incl. T6 price | `R8_SCH_A6_BOM.csv`, `calc/bom_a6_out.txt`, `calc/t6_price_impact_out.txt` | SVC-100 ≈ $58 / $47; SVC-200 ≈ $74 / $61 [ESTIMATE] |
| 9 | Native ERC, netlist parity, B2B parity | `reports/a6/ERC_NETLIST_A6.md`, `NETCHECK_*`, `B2B_PARITY.md` | 0/0; 0 mismatches; 72/72 |
| 10 | Codex handoff + open items | `R8_CODEX_HANDOFF_BUS_MANAGER.md` §15; `R8_SCH_A6_OPEN_ITEMS.md` | — |
