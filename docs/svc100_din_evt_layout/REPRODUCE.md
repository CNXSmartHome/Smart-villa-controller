# SVC-100 DIN EVT-R2 - how to reproduce every result (RD-34)

Paths are relative to the repository root. Python 3.10+; numpy, scipy (input-stage analysis), shapely + matplotlib (layout scripts), cadquery 2.x (enclosure). KiCad 10.0.x with kicad-cli for ERC/DRC/netlist.

| Step | Command (run in the folder shown) | Output / check |
|---|---|---|
| 1 Master schematic | `hardware/kicad/svc100_din_r1_3`: `python3 gen_schematic.py` | master project `svc100_din_r1_3.kicad_sch` + `sheets/` |
| 2 Master netlist | `kicad-cli sch export netlist -o svc100_din_r1_3.net svc100_din_r1_3.kicad_sch` | `svc100_din_r1_3.net` (included in the package) |
| 3 Assertions | `python3 check_netlist.py svc100_din_r1_3.net` | `netlist_check.txt`: RESULT ALL PASS (169) |
| 4 ERC | `kicad-cli sch erc svc100_din_r1_3.kicad_sch` | 0 violations |
| 5 Split projects | `python3 make_split_projects.py` then export both netlists (step 2 in `svc100_din_main_evt`, `svc100_din_hmi_evt`) | main 221 / HMI 15 parts |
| 6 Split check | `python3 check_split.py` (needs the three .net files from steps 2 and 5) | RESULT PASS |
| 7 Input-stage analysis | `python3 input_stage_r13c.py`, `python3 rd25_input_stage.py` | `rd25_input_stage.txt` |
| 8 Placement | `hardware/kicad/svc100_din_main_evt/layout_scripts`: `python3 place_evt.py` (inputs: `main.kicad_pcb` = synced unplaced board, `main.net` = copy of the main netlist, `footprint_data.json`, `groups.json`, `placement.json`) | `positions_evt.json`, `placement_evt.txt` |
| 9 MAINS routing | `python3 route_mains_final.py` (default net order OUT2,OUT1,OUT3,OUT4,AC_N,COM,COM_F,AC_L,AC_LF; `LAYERS=FB python3 route_mains_final.py` reproduces the failed outer-only attempt) | `mains_tracks.json` |
| 10 Board file | `python3 write_board.py` → copy `svc100_din_main_evt.kicad_pcb` one folder up | board |
| 11 DRC | `kicad-cli pcb drc svc100_din_main_evt.kicad_pcb` (rules in `svc100_din_main_evt.kicad_dru`) | `drc_report_r2_unrouted.txt` |
| 12 Rule test board | `hardware/kicad/svc100_drc_testboard`: `python3 gen_drc_testboard.py`; DRC with `--format json` to `svc100_drc_testboard_drc_violations.json`; `python3 eval_drc_testboard.py` | `drc_testboard_result.md`: ALL CASES MATCH (37) |
| 13 Audits | `hardware/kicad/svc100_din_main_evt`: `python3 footprint_audit.py`, `python3 no_net_copper_audit.py` | FOOTPRINT-AUDIT.md (0 copper differences), PASS |
| 14 Enclosure | `hardware/enclosure/svc100_din_evt`: `python3 gen_case_evt.py <KiCad 3D models dir>` (needs `positions_evt.json` beside it) | STEP files, `interference.json` |
| 15 RV1 search | `layout_scripts/rv1_joint2.py`, `rv1_eval.py` (cadquery; run from a folder containing place_evt.py inputs) | chosen moves documented in PLACEMENT-R2.md |

Note: the KiCad MCP "save" used during this work rewrote `.kicad_pro` with default design settings twice; the committed `.kicad_pro` was restored from git each time. Re-check `board.design_settings.rules` (min hole 0.2 mm, hole clearance 0.15 mm) after any save from a script.
