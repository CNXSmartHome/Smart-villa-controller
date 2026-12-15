# EVT layout scripts (main + HMI)
Generated layout = scripts, so the reviewer can re-run every step. Run from this folder with python3 + shapely + numpy (+ matplotlib for plots).
1. `place_evt.py` -> positions_evt.json, placement_evt.txt (needs footprint_data.json, groups.json, placement.json, main.net)
2. `route_mains_final.py` -> mains_tracks.json, mains_route_report.json
3. `write_board.py` -> svc100_din_main_evt.kicad_pcb (needs the synced, unplaced board saved as main.kicad_pcb in this folder)
4. `write_hmi.py` -> svc100_din_hmi_evt.kicad_pcb (needs hmi.kicad_pcb, hmi.net)
5. `check_pos.py`, `plot_evt.py`, `plot_insulation_map.py`, `bottom_height_check.py` -> checks and figures
These scripts were run in a Linux workspace; paths are now relative to this folder. route_mains.py is the earlier router version kept for traceability.
