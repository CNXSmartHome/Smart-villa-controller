# A11-04 ECO-DEC-1 merge report

- baseline items kept unchanged: 2570 (byte-identical)
- items added from candidate section 9: 126
- C62-C86 symbols: 25
- section-9 box (mm): x 810.7-1180.6, y 419.6-560.9
- new reference designators outside section 9 (must be zero; regenerated copies of baseline items are ignored): 0
- baseline items inside the box (overlap, must be zero): 0
- UUID collisions: 0; power-symbol reference collisions: 0 []
- root path rewritten c4551dd4-8b3a-47f1-9c40-7dc825211c43 -> d5475d57-dee4-4e4b-878e-99cdc1f5dc91
- rev field: R8-SCH-C6-A8+DEC1

## Verification (2026-12-22)
- KiCad 10 ERC on the merged sheet (Mac, scratch copy without fp-lib-table): **0 errors**, 7 warnings all "footprint library 'CNX' not in configuration" - an artefact of the scratch copy; ERC is rerun in the project location after Mac sync.
- Fresh native netlist `a11_svc_pwr_net.xml`: check_netlist 380 comps / 233 nets, 0 errors / 0 warnings (intent map = ECO-DEC-1 generator map).
- Parity vs A10 netlist: +25 parts (C62-C86), 0 removed, 0 value changes, 0 existing nets changed, 0 new nets.
- CPU netlist unchanged (copied as a11_svc_cpu_net.xml).
- BOMs regenerated from the A11 netlists: SVC-100 / SVC-200 +25 lines each (variant fit per ECO_DEC_1_BOM_DELTA.csv).
- test_bom_integrity rev 5 on A11 netlists: 0 failures; mutations 40/40 caught.
- V-7 and ECO-PI are NOT merged (topology not approved).
