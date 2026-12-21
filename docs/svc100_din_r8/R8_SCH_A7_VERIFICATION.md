# R8-SCH-C6-A7 — Deliverable index (response to the Independent A6 Review)

Branch `hardware/svc100-din-r8-claude`, based on `82cd18e`.

| Reviewer deliverable | File(s) | Status |
|---|---|---|
| A7 schematic + ECO disposition | `svc_pwr/svc_cpu.kicad_sch`, `reports/a7/R8_A7_*.pdf`; `R8_SCH_A7_ANALYSIS.md` §1 | MODE open (CB candidate), J_PWR EVT text |
| Ground-integrity + seen-latch verification | `R8_SCH_A7_ANALYSIS.md` §2–3 | Analysis; bench B-14/B-16 open |
| Complementary-command feasibility comparison | `R8_SCH_A7_ANALYSIS.md` §5 | Contention finding |
| RoomBus circuit-breaker analysis | `R8_SCH_A7_ANALYSIS.md` §4 | Estimates, not bounds |
| Crowbar / OVP feasibility | `R8_SCH_A7_ANALYSIS.md` §6 | Feasibility |
| Alternative terminal comparison + BOM | `a7/R8_A7_TERMINAL_SUPPLIER_COMPARISON.md`, `calc/terminal_cost_a7_out.txt` | KEFA two-level candidate |
| Vendor STEP mechanical fit | — | **Blocked (no STEP from PO)** |
| Native ERC, netlist parity, FMEA | `reports/a7/FOOTPRINT_LOAD_CHECK_A7.md` (ERC section), `NETCHECK_*`, `B2B_PARITY.md`; FMEA updates in Analysis §2–3, §7 | ERC 0/0; parity 0; 72/72 |
| Firmware handoff + DFT | `R8_CODEX_HANDOFF_BUS_MANAGER.md` §16; Analysis §7 | — |
| Footprint loading independent of ERC | `reports/a7/FOOTPRINT_LOAD_CHECK_A7.md` | 5/5 load with kicad-cli 7 |
