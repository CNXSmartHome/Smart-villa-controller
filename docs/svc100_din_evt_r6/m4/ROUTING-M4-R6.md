# SVC-100 DIN EVT-R6 — M4 (ESP32 / SPI selective routing) + RD-77/RD-78 — review evidence

Branch hardware/svc100-din-evt-r6 · parent 7543efc · no tag · PCB fabrication NO-GO · 230 VAC NO-GO
Status: **M4 CANDIDATE — not proposed for lock** (open items below). Evidence tags: D = measured from the board file /
native KiCad output; A = assumption; R = reviewer decision needed.

## RD-77 — routing regression control (implemented)
- `layout_scripts/audit/copper_diff.py`: before/after diff by geometry of tracks/arcs/vias per net, footprints,
  pad nets, zones (all settings, fills ignored), .kicad_dru md5, .kicad_pro rules/net classes. Nets outside
  `--allow` are flagged UNAUTHORIZED (exit 2).
- Retro-check (copper_diff_M2.txt / _M3.txt): M2 PASS (TP18/TP19 moves reported); **M3 flags BUCK_EN as UNAUTHORIZED**
  (the router re-route reported in M3), which confirms the RD-77 finding (D).
- The same diff now runs after **every routing pass**, allowing only that pass's nets. In M4 it caught the router
  ripping **ETH_SCLK** (routed in pass 1) during pass 2 (D). That candidate was discarded and M4 was redone as one
  pass of all 21 nets plus one completion pass, both PASS (D). Router: KICAD_RIP_PREEXISTING=0, `--keep-input-copper`.
- Canonical 7543efc → M4: only M4 nets + GND (taps/ties) + +3V3 (U2.2 decoupling) changed; footprints, pad nets,
  zones, .kicad_dru and .kicad_pro rules unchanged; BUCK_EN, SW, BST, +5V and mains copper unchanged (D).

## RD-78 — plane_audit v2 (implemented)
- Self-contained (`pcbgeom.py` + shapely; requirements.txt; no /tmp or absolute paths). It uses real pad outlines and
  rotation, via layer spans, and **electrical union-find connectivity** (no proximity). The bottleneck LIMITATIONS
  are written in the script header.
- **isolated_copper investigation:** the MCP DRC reports every marker at (149.5, 40.5), which is the bounding-box
  corner of the four plane zones (query_zones), not the island position. plane_audit v2 reproduces KiCad's
  count exactly with coordinates and zone uuid: M3 21/21; M4 80/80 (F.Cu GND f8b5f5d8, B.Cu GND 2e11ccee, one
  0.30 mm² sliver on In1 at (142.19, 101.15)) (D). Not suppressed. Options (R): stitch the larger islands, or
  island-removal on the outer GND pours (a zone-setting change → needs approval).

## M4 work
1. **Pre-route GND taps:** 54 GND tap vias on GND SMD pads in the M4 area that relied on the outer pour alone,
   plus ties for J6.6, J9.14 and J5.SH. This stopped the M4 tracks from cutting GND pads off (first attempt: 13
   GND links lost) (D).
2. **USB corridor reservation (routing copy only, not in the canonical board):** F.Cu keepout from under U3
   (x 94.6–97.2) south to y 116.8–118.0 and east to J5. No M4 copper is inside it (D).
   **Existing conflicts inside the corridor** that M1 must resolve (D): the M2 +5V 0.8 mm track (y 115.8–116.6,
   crossing the south leg), the +3V3 tap of U3.4, the R91.1 +3V3 tap and the J5.A1 GND tap. R57/R58 (CH340 TXD/RXD
   series resistors) sit on the corridor edge → CH_TX, CH_RX, U0RXD and U0TXD are **deferred to M1** (R).
3. **U2.2 decoupling (RD-80):** direct 0.4 mm F.Cu path U2.2 → C21.1 (+3V3, ~4 mm), plus a GND via at C21.2
   (98.10, 92.97). This uses the only escape channel of **U2.3 (EN)**: EN is left open. No via spot exists
   (searched) (R: decouple via C20 on B under U2.2 and keep EN, or move/rotate C21).
4. Routed: 21 nets, F.Cu preferred (layer cost F 1.0 / B 2.0), width 0.2 mm. Per-net length/layer/vias:
   m4_net_layers.txt.

## Results
| Check | Result |
|---|---|
| Native KiCad DRC after refill — **errors** | **4 starved_thermal** (3 F.Cu, 1 B.Cu); 0 clearance, 0 shorts (D) |
| DRC warnings | isolated_copper 80, silk_overlap 135, silk_over_copper 128, lib_footprint_mismatch 127, silk_edge 3 (D) |
| starved_thermal candidates (spokes.py) | J3.7 F, J9.8 F, J9.10 F, J9.14 B (through-hole, also joined through In1), D20.2 B (D). Adding stub tracks did not change KiCad's count for these through-hole pads, so the ties were removed. Native marker positions cannot be read through this MCP (get_drc_violations times out) |
| **Unconnected (separate from DRC)** | **196 missing links in 80 nets** (M3: 237) (D) |
| M4 nets still open | EN (U2.3), PSU_OK (R12.1), LAN_RST (R127.1), CH_TX, CH_RX, U0RXD, U0TXD (deferred to M1); GND: D20.2 (ESD, M1 relocation) (D) |
| Mains identity vs R3 | IDENTICAL 103/103 (D) |
| Native netlist vs board | PASS — 542 pins, 0 mismatches (D) |
| Zones / rules / footprints | unchanged (D) |

## Deviations / for reviewer (R)
- **SPI on B.Cu:** a F.Cu-only attempt failed (5/9). B.Cu segments reference In2 (+3V3), not In1 GND, which deviates
  from the "continuous In1 reference" constraint. Length per layer: m4_net_layers.txt (e.g. ETH_MOSI 37.8 mm on B,
  LAN_SCLK 20.6 mm on B).
- **F.Cu tracks under the ESP32 module body** (WROOM-32UE, U.FL antenna, no PCB-antenna keep-out): solder-masked;
  needs a decision.
- **Routing quality:** ETH_MISO 160 mm with 8 vias, ETH_INT 121 mm with 8 vias — this is router output, not the
  final geometry. Manual clean-up recommended before lock.
- +3V3 plane necks after M4 (plane_audit, geometric only): L1.2→U2.2 ≈ 2.7 mm, →CH340C ≈ 3.2 mm, →LAN/U17 ≈ 1.6 mm
  (M3: 5.2 / 6.2 / 4.3 mm). The new via antipads narrowed the plane (D).
- USB corridor conflicts with M2/M3 copper (listed above).

## Package contents (EVT-R6-M4-REVIEW.zip)
board/ (canonical .kicad_pcb, .kicad_pro, .kicad_dru, .kicad_sch, native netlist .net),
scripts/ (layout_scripts/audit/* + requirements.txt + legacy conn_check.py, mains_identity.py),
evidence/M2, M3, M4 (DRC JSON, connectivity, mains identity, plane audit, spokes, copper diffs, screenshots),
COMMIT.txt (exact hash).
