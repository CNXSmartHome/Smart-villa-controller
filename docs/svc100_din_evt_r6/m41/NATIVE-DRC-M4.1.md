# SVC-100 EVT-R6 M4.1 PARTIAL — native KiCad results (run on the user's Mac)

Trial branch `hardware/svc100-din-evt-r6-m41-trial` from 1f2043f (M4 branch untouched; M4 PCB copy in route/m41_backup/).
Input: SVC100_EVT_R6_M4_1_PARTIAL.zip — SHA256SUMS all OK; apply_patch.py replay is byte-identical to board/ (md5 20a5653d…);
the base PCB in the repo matched patch.json (md5 9ffc0211…, sha256 73d325cd…). Only the main .kicad_pcb was replaced;
.kicad_pro/.kicad_dru/schematic/libraries are the repo's own (same md5 as the reference files in the ZIP).
Native KiCad 10.0.4 (pcbnew SWIG via MCP): refill all zones → save → DRC. Saved filled board md5 facba282…

## Native DRC (drc_m41.json)
| | M4 (1f2043f) | M4.1 |
|---|---|---|
| errors | 4 starved_thermal | **4 starved_thermal** (B.Cu 1 × actual 1; F.Cu 1 × "1 spoke to isolated island"; F.Cu 2 × actual 1) |
| clearance / short / unconnected-type errors | 0 | **0** |
| isolated_copper (warning) | 80 | **0** |
| silk_over_copper | 128 | 130 (+2) |
| silk_overlap / lib_footprint_mismatch / silk_edge | 135 / 127 / 3 | 135 / 127 / 3 |
Native marker coordinates are not exposed by this MCP (all at zone corner 149.5, 40.5). spokes.py candidates, unchanged
from M4: J3.7 F, J9.8 F, J9.10 F (through-hole), D20.2 B (M1 relocation).

## Post-refill audits (filled board)
- Unconnected (independent conn_check / plane_audit v2): **194 links in 78 nets** (M4 filled: 196 in 80) → EN and LAN_RST closed.
  Still open in M4 scope: PSU_OK (R12.1), CH_TX, CH_RX, U0RXD, U0TXD (deferred to M1); GND: D20.2.
- strict_signal_audit: EN 8/8, LAN_RST 3/3, ETH_MISO 3/3 PASS. netlist_check: PASS (542 pins, 0 mismatches).
- Mains identity vs R3: IDENTICAL 103/103.
- copper_diff vs M4 (fills ignored): only EN, LAN_RST, ETH_MISO, +3V3, GND copper changed; footprint C21
  (99.05, 93.2, 90°) → (99.0, 92.5, −90°); pad nets unchanged; the zone diff shows only `island_removal_mode 1 → 0` on
  GND_FCu, GND_BCu, GND_In1Cu (no outline, net, clearance or thermal change).
- Fill islands: 62, ISOLATED 0. Removed copper is exactly the former isolated islands: F.Cu GND 3341 → 2712 mm²
  (M4 isolated F.Cu islands totalled 628.6 mm²), B.Cu 3248 → 3082 mm² (157 mm² isolated + the new LAN_RST B.Cu route),
  In1 sliver 0.3 mm² gone. Note: outer-layer copper balance falls (F.Cu GND −19 %).
- In2 +3V3 plane bottleneck (geometric, same method as M4): L1.2→U2.2 ≈ 2.7 mm, →U3.16 ≈ 3.2 mm, →C60/U17 ≈ 1.6 mm (unchanged from M4).
- Courtyard tool: no same-side overlap for C21. The tool's bbox check reports C20 (B.Cu) over C21/U2 (F.Cu): opposite sides,
  not a KiCad courtyard DRC violation.
