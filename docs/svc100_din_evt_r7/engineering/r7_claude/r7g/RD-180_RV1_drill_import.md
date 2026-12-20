# RD-180 — RV1 1.1 mm drill: verification and import into the R7G baseline

Branch `hardware/svc100-din-evt-r7g-claude` (from R7F `4ced635`). **CAD evidence only — no board was built.**

## 1. What was imported
| Item | Before (R7F) | After (R7G) |
|---|---|---|
| RV1 footprint | `svc_din:RV_Disc_D15.5mm_W11mm_P7.5mm` (drill 0.8) | `svc_din:RV_Disc_D15.5mm_W11mm_P7.5mm_Drill1.1_TMOV14` (drill 1.1) |
| Library | — | footprint added to `hardware/kicad/rd140_claude/svc_din.pretty/` |
| Schematic | `sheets/01_POWER.kicad_sch` RV1 Footprint field | updated to the new footprint (parity) |
| Board | R7F board | the RD-175 candidate board, which differs from R7F **only** in the two RV1 pads (verified) |

Pad Ø1.8 mm, `remove_unused_layers no` (full pad on all 6 layers), position, tracks and zones: unchanged.

## 2. Checks
| Check | Value | Result |
|---|---|---|
| Lead Ø (Littelfuse TMOV14, rev 2010-06-10) | 0.76–0.86 mm | — |
| Finished hole, nominal / with ±0.08 mm fab tolerance (to be stated in the fab notes) | 1.10 / 1.02–1.18 mm | — |
| Diametral lead clearance, worst cases | min 1.02−0.86 = **0.16 mm**; max 1.18−0.76 = **0.42 mm** | PASS (insertable, solder fill expected; IPC-2222 practice 0.15–0.5 mm) |
| Annular ring, nominal | (1.8−1.1)/2 = **0.35 mm** | PASS |
| Annular ring, worst case (hole +0.08, registration 0.075 mm) | 0.35 − 0.04 − 0.075 = **0.235 mm** | PASS (> 0, no breakout; ≥ 0.05 mm IPC-6012 class 2 external) |
| Copper diff R7F → R7G (all tracks, arcs, vias, zone outlines, every pad) | only RV1 pad 1 and pad 2 drill 0.8 → 1.1 | as intended |
| MAINS identity R7F → R7G | 126/126 items, the only difference is the two RV1 drills | as intended |
| Clearance RV1 pads → SELV copper (all layers) | ≥ **8.845 mm** (GND, F.Cu/In1/In3/In4), 9.29 mm (+5V, B.Cu) | PASS-SCREEN vs 8.5 mm layout rule |
| Clearance RV1 pads → other MAINS nets | ≥ 3.65 mm (AC_N ↔ OUT1, F.Cu); unchanged from R7F because pad outlines are unchanged | unchanged |
| Creepage (surface) | pad outlines and solder mask unchanged → identical to R7F/R7E screening | unchanged |
| DRC (KiCad 10.0.4, project rules) | 0 errors; same 6 intentional warnings; no RV1 warning; 0 unconnected; 0 parity errors | PASS-SCREEN |
| ERC | 0 | PASS-SCREEN |
| Solderability | 1.8/1.1 pad, 1.54 mm board, wave/selective; TMOV wave solderable | to confirm at EVT solder inspection (physical) |

Evidence: `evidence/R7G_RD180_RV1_checks.txt`, `evidence/R7G_RD180_main_drc.rpt`, script `evidence/scripts/rv1iso.py`.
Note: in the distance table, the "net None" item at 7.653 mm is the unused (no-net) position of the J1 MAINS terminal block, not SELV copper.

## 3. Status
The RD-175 blocker (0.8 mm hole) is closed **in CAD**. Fabrication, energisation and 230 VAC remain **NO-GO**; the independent safety review is not replaced by this check.
To revert: restore `svc100_din_main_evt.kicad_pcb` and `sheets/01_POWER.kicad_sch` from `4ced635`.
