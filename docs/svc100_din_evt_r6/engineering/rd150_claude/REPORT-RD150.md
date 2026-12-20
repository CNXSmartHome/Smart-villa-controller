# SVC-100 DIN EVT-R6 six-layer — RD-150: closing the ETH and RTS links (engineering only)

Branch `hardware/svc100-din-evt-r6-c2-claude` (worktree `.worktrees/c2-claude`). Canonical branch, SVC-200 and RoomBus were not touched.
**Not for fabrication. 230 VAC energisation is NO-GO. This is not an independent review, a safety certification or a claim of production readiness.**

## Status (recorded 2026-12-20)

| Item | Status |
|---|---|
| **RD-144 — routing acceptance** | **PASS (routing)** at `f8b7aa4`: native KiCad 0 errors / 0 unconnected / 0 dangling / 0 isolated copper; netlist parity PASS; iso_check PASS-SCREEN; locked copper unchanged. The independent insulation and mechanical review is tracked separately under EVT and is not covered by this PASS. |
| **RD-136 — routing method** | **DEVIATION, awaiting reviewer acceptance.** Routes were made by script, with free angles, instead of KiCad's interactive push-and-shove and differential-pair routers (details below). |
| Review baseline | `f8b7aa4` on `hardware/svc100-din-evt-r6-c2-claude`. The canonical branch stays at `43c4f86` until the review decides whether to update it. |
| Manufacturing | PCB fabrication, third-party design-file upload and 230 VAC energisation: **NO-GO** |

## Checkpoints

| Checkpoint | Board | Native KiCad 10.0.4 DRC (after native zone refill) |
|---|---|---|
| F1 (start, `fc68116`) | `d65bc386…` | 0 errors / 4 unconnected (re-run as `G0-baseline-drc.rpt`) |
| G2s — ETH closed (commit `8126ac7`) | `e3d8d06e…` | 0 errors / **1 unconnected (RTS U3.14–Q5.2)** |
| H2 — ETH + RTS closed | `54978d5d…` | 0 errors / **0 unconnected** |

Every DRC run also reported 390 warnings in four classes: silk_overlap 135, silk_over_copper 125, lib_footprint_mismatch 127 and silk_edge 3. A script compared F1 and H2 (`scripts/drcwarn_cmp.py`, output in `evidence/drc_warnings_F1_vs_H2.txt`). It matched every warning by type, rule line, coordinates and reference, and found the two lists **identical**: no warning appears in only one of them. The reviewer is asked to confirm this. The reports contain no dangling-track, dangling-via, isolated-copper or starved-thermal entries.

## RD-144 acceptance evidence for H2

| Criterion | Result | File |
|---|---|---|
| Native DRC errors | 0 | `evidence/H2-native-drc.rpt` |
| Unconnected | 0 | same |
| Dangling tracks/vias, isolated copper, starved thermal | 0 | same |
| Netlist parity with a fresh schematic export | PASS: 542 nodes, 0 mismatch; H1–H3 exist only on the PCB | `evidence/netlist_parity_H2.txt` (export `hardware/kicad/rd140_claude/evidence_sch_rd150.net`) |
| Insulation screen (`iso_check`, geometric) | PASS-SCREEN: minimum 8.500 mm on all six layers, In2 8.522 mm; no non-MAINS copper inside MAINS_ISO | `evidence/iso_check_H2.txt` |
| Locked geometry against F1 | Relay inhibit/watchdog nets, DTR, +5V, +5V_PSU, VBUS, LAN_3V3, USB_P/N, GND, +3V3, buck, MAINS: **unchanged**. 202 footprint placements identical. 11 zone definitions identical. +5V on In2 is 9 segments, all 1.2 mm, 37.75 mm in total | `evidence/lockdiff_F1_vs_H2.txt` |

The independent insulation and mechanical review required by RD-144 has **not** been done. It is still an open item for EVT, together with the D20 USB branch (about 13/20 mm) and the soldering of THT pins with solid zone connections.

## What changed (F1 → H2)

Only track and via copper of SELV signal nets changed (`evidence/net_changes.txt`):

| Net | Track length | Vias |
|---|---|---|
| ETH_SCLK | – → 31.7 mm | 2 |
| ETH_MOSI | – → 41.5 mm | 2 |
| ETH_MISO | 39.6 → 88.0 mm | 2 → 6 |
| ETH_RST | 39.1 → 30.6 mm | 3 → 4 |
| PSU_OK | 18.4 → 28.3 mm | 3 → 5 |
| PSU_SENSE | 59.4 → 50.7 mm | 5 |
| USB_EN | 11.8 → 13.3 mm | 1 → 2 |
| PLS_N | 21.0 → 52.2 mm | 1 → 4 |
| RTS | 30.5 → 51.0 mm | 0 → 2 |

ETH_RST, PSU_OK, PSU_SENSE, USB_EN and PLS_N blocked the ETH lines, so their tracks and vias were removed and the tracks re-drawn. Their pads, footprints and footprint positions did not change, and each net connects the same pads as before (netlist parity). Vias were **not** kept in place: each was removed and new vias were placed. Exact coordinates are in `evidence/via_track_diff_F1_vs_H2.txt`. A via counts as "kept" only if its centre matches to 0.001 mm.

**PSU_OK in detail.** PSU_OK has five pads: R12.1, R5.2, Q9.1, U9.2 and TP25.1. All five keep the same pad and position. All 22 F1 track segments were replaced by 23 new segments.
- F1 vias removed (3): (126.025, 113.65), (126.601, 110.355), (128.875, 111.15)
- New vias (5): (121.125, 109.75), (125.125, 108.25), (126.575, 115.85), (126.925, 110.2), (131.975, 110.35)

The via at (128.875, 111.15) was removed so that ETH_MOSI can reach U18.5. No PSU_OK via stays at its F1 position.

**Vias by net, F1 → H2** (from `evidence/via_track_diff_F1_vs_H2.txt`):

| Net | Kept | Removed | New |
|---|---|---|---|
| ETH_SCLK | – | – | 2 |
| ETH_MOSI | – | – | 2 |
| ETH_MISO | 2 (R132/J9 side) | 0 | 4 |
| ETH_RST | 0 | 3 | 4 |
| PSU_OK | 0 | 3 | 5 |
| PSU_SENSE | 0 | 5 | 5 (positions near the old ones but not the same; up to 1.7 mm apart) |
| USB_EN | 0 | 1 | 2 |
| PLS_N | 0 | 1 | 4 |
| RTS | – | – | 2 |

On ETH_MISO the original 9 segments on the R132/J9 side are kept. On RTS, 3 of the 50 F1 segments are kept. On the other nets every track segment is new.

**Step 2 (moving the +5V B.Cu link) was not needed.** The ETH lines were closed without moving the +5V link, PSU_OK pads or U9.

**Step 4 (DTR):** RTS needed no DTR change. RTS leaves U3.14 on F.Cu, drops through a via at (89.5, 96.34) to In2, runs north inside the DTR In2 loop to a via at (88.25, 89.79), and joins the existing RTS copper on B.Cu. DTR and all relay/watchdog copper are unchanged, so there was no locked segment to escalate.

## Method and deviations (disclosed)

- **Not routed with KiCad's interactive push-and-shove router (RD-136).** The routes came from a scripted A* search that is not allowed to cross other-net copper (`scripts/neglib.py`, `seqtry.py`, `grow.py`). The exceptions are the ETH_SCLK path and the ETH_MOSI escape near U18, whose coordinates I set by hand. The paths were then straightened by string-pulling (`smooth.py`): end points stay fixed and every changed segment is checked for clearance.
  - As a result the traces have free angles, not strict 45° corners.
  - The straightening also applied to the earlier RTS leg and to ETH_RST, which removes the 0.05 mm staircase reported in RD-140.
- **Change to neglib.** Via placement now penalises vias next to other-net copper using the via radius rather than the track half-width (`scripts/neglib_RD150_viasoft.diff`, switched on by `NEG_VIASOFT=1`). Without this change the rip-free search reported false blocks.
- **Long routes.** ETH_MISO (88 mm), PLS_N (52 mm) and RTS (51 mm) are much longer than a manual layout would make them. Timing and signal-integrity review is recommended for SPI.
- **Under the ESP32 module.** ETH_SCLK and ETH_MOSI run on F.Cu under the body of the ESP32-WROOM module. F1 already had 116 F.Cu segments in the same area. Please confirm this is acceptable at design review.
- **Clearances unchanged.** No clearance or width rule was changed, and no warning was suppressed.

## EVT design review checklist (baseline `f8b7aa4`)

| Topic | What the reviewer is asked to confirm | Evidence provided |
|---|---|---|
| SPI and the longer routes | (a) Timing of ETH_MISO (88.0 mm, 6 vias) at the SPI clock the firmware actually uses. (b) The ETH_SCLK and ETH_MOSI routes on F.Cu under the ESP32-WROOM body, against the module's layout requirements. (c) PLS_N (52.2 mm) and RTS (51.0 mm), each assessed for what the signal does. | `net_changes.txt`, `H2_changed_nets.png`, checkpoint board |
| USB and assembly | (a) The D20 ESD branches on USB_P and USB_N, about 20 mm and 13 mm (carried over from RD-141). (b) Assembly to review soldering of the THT pins with solid zone connections: J5 shield ×4, J6.6 and R56.2 (from RD-143). | RD-140 report, checkpoint board |
| Insulation and mechanics | `iso_check` is supporting evidence only. The independent insulation review and the mechanical check are done on the same checkpoint board. | `iso_check_H2.txt`, `lockdiff_F1_vs_H2.txt` |
| DRC warnings | All 390 warnings match F1 one by one (type, position, reference). | `drc_warnings_F1_vs_H2.txt`, both `.rpt` files |
| RD-136 deviation | Accept or reject the scripted, free-angle routing on ETH_*, ETH_RST, PSU_OK, PSU_SENSE, USB_EN, PLS_N and RTS. If rejected, those nets are re-routed in KiCad's interactive router. | `scripts/`, `via_track_diff_F1_vs_H2.txt` |

## Files

- `checkpoints/G2s_ETH_native.kicad_pcb`, `checkpoints/H2_ETH_RTS_native.kicad_pcb`
- `evidence/`: native DRC reports, iso_check, netlist parity, lockdiff, `net_changes.txt`, `H2_changed_nets.png`
- `scripts/`: routing and verification scripts
- `SHA256.txt`
