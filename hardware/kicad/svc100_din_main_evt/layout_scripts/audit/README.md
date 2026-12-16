# layout_scripts/audit — SVC-100 EVT-R6 verification scripts (RD-77 / RD-78)

Self-contained: Python >= 3.9 + `pip install -r requirements.txt` (shapely only). No KiCad install needed,
no absolute or /tmp paths. Run them on a board that KiCad has refilled and saved.

| script | purpose |
|---|---|
| pcbgeom.py | shared reader: pads (real outline + rotation), tracks/arcs, vias (layer span), zones (uuid, fills), electrical union-find |
| copper_diff.py | before/after copper geometry diff per milestone; flags changes to nets outside `--allow`, zones, pad nets, rules |
| plane_audit.py | zone inventory, fill-island electrical status (reproduces KiCad isolated_copper with coordinates and zone uuid), missing links per net, plane bottleneck (limitations in the header) |
| taps.py | adds stub + through via from listed pads to their plane (used in M2/M3); checks clearance, no via-in-pad, holes, MAINS_ISO |
| tie.py | joins a pad to the nearest same-net via/pad with one straight stub (clearance-checked) |
| make_routing_copy.py | builds the TEMPORARY routing board: MAINS_ISO hard keepout + optional reserved corridors (never committed) |
| spokes.py | lists pads whose thermal connection to an outer-layer zone has < 2 spokes + tracks (from KiCad's fill) |

External tool used for routing (not needed for audits): KiCadRoutingTools v0.24.18 (MIT),
https://github.com/drandyhaas/KiCadRoutingTools — routing is run only on a temporary board with MAINS_ISO
set to a hard keepout on all layers; only authorized nets are imported (netsync.py / transplant.py).
