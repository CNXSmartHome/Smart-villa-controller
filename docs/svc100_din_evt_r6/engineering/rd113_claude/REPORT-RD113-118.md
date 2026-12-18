# SVC-100 EVT-R6 — RD-113..118 (Claude) — P0 attempt on C3b and RD-118 escalation

Status: **No candidate passes the RD-117 gates. C3b (`bd15d28`) remains the best verified board. Escalated per RD-118.**
PCB fabrication: NO-GO. Physical energization / 230 VAC: NO-GO. No production tag. No architecture change made.

## RD-113 Baseline
- Every experiment starts from C3b (`C3bn.kicad_pcb`, native-saved, 28 unconnected, 0 DRC errors).
- In every candidate, MAINS 103/103 IDENTICAL, buck SW/BST 9/9 IDENTICAL, footprints moved 0, pad-net changes 0, zone definitions IDENTICAL (`verify.py`).
- Candidates live in `hardware/kicad/rd97_claude/R115/` (untracked trial folder) and in this evidence folder. The canonical branch and the Codex lock were not touched.

## RD-114 Routing-engine corrections (done)
| Change | File |
|---|---|
| `--in2` mode removed: the router exits with an RD-114 message. +3V3 and GND are never merged; In1/In2 carry no tracks | `winroute.py` |
| New power/inner-layer gate: power track < 0.8 mm, power via < 0.6/0.3, any non-GND track on In1/In2 → FAIL | `pw_check.py` |
| The five 0.601 mm segments in I3 are detected by `pw_check.py` (3 × +5V, 2 × +5V_PSU) and rejected. C3b and all RD-115 candidates: 0 narrow power segments | `pw_check.py` |
| `(point (at x y))` anchors no longer get an angle (this caused the KiCad load failure) | `movefp.py` |
| **New defect found and fixed:** NPTH drills (J5 shell pegs, mounting NPTH) were invisible to my router and clearance screen. Native DRC caught a +5V track through the J5 NPTH. pcbgeom now loads NPTH; neglib treats them as obstacles (0.15 mm / via 0.25 mm); clr.py reports them | `pcbgeom.py`, `neglib.py`, `clr.py` |
| Controlled closer: smallest component → rest of net, F/B only, bounded rip-up (`--maxrip`), victims logged | `closer.py` |

Container connectivity is used only to steer the work. Acceptance evidence is native KiCad refill + DRC.

## RD-115 P0 routing — attempt and result
Sequence on C3b (all F.Cu/B.Cu, 0.8 mm power, 0.8/0.4 power vias):

| Step | Tool | Power result | Total open (container) |
|---|---|---|---|
| Freerouting local rip-up, radius 3 / 5 | winroute | power not closed | 53 |
| Negotiated router, 40 iterations | negotiate | power mostly closed | **88** (cascading rip-up) |
| Negotiated router, 7 iterations | negotiate | RLY_5V closed; +5V 1 link; +5V_PSU 2 links | 48 |
| + closer on +5V | negotiate | **+5V closed** | 51 |
| + closer on +5V_PSU, maxrip 25 | closer | R5.1 and Q8.2 joined to the F5/U9 group; **1 link left: Q8/F5/U9 group ↔ PS1/C1 group** | 56 |

**Native check of P2 (KiCad 10.0.4, refill + DRC):**
- **+3V3: 0 unconnected; GND: 0 unconnected.** Both planes are continuous, which confirms the RD-114 method.
- +5V and RLY_5V: closed natively. +5V_PSU: 1 link open.
- Errors: 2.
  - hole_clearance: a +5V track through the J5 NPTH. This is the NPTH defect, now fixed in the router.
  - starved_thermal: J5 shield.
- Unconnected: **57** (C3b: 28). The power links were bought by ripping 40 signal nets, and those signal nets can no longer be routed.

**Blocking geometry for the last power link:** the PS1/C1 +5V_PSU copper ends at R6.1 (93.6, 92.7). Q8.2 (96.5, 93.8) is 3.1 mm away, but U7 (TLV803S), Q8.1/Q8.3 and fixed GND/+3V3 fanout vias lie between them. A 0.8 mm track plus 0.2 mm clearance has no legal path on F or B. Remedies, none of them applied yet:
- relocate U7;
- relocate the GND/+3V3 fanout vias there;
- accept a neck-down inside the Q8 pad. That would need the reviewer's independent justification; I do not self-approve it.

RD-115 secondary nets (PSU_SENSE, ARM_Q, RLY_INH_A, GATE3, COIL3) were not closed. Closing the power nets ripped PSU_SENSE again.

**P0 block not accepted.**

## RD-116 Signal routing — not started
Blocked behind RD-115. USB corridor and impedance verification are not done.

## RD-117 Gates (best board = C3b)
| Gate | C3b | P2 (P0 attempt) |
|---|---|---|
| Unconnected = 0 | 28 ✗ | 57 ✗ |
| Electrical DRC errors = 0 | 0 ✓ | 2 ✗ |
| Isolated copper = 0 | ✓ | J5 shield island ✗ |
| Continuous GND / +3V3 | ✓ | ✓ |
| Netlist parity | ✓ (fresh kicad-cli export, strict) | pad nets unchanged (0 changes) |
| Mechanical | unchanged placement | unchanged placement |

## RD-118 Escalation: exact congested regions
Measured on the routed C3b board (`congestion.py`). Occupancy is copper + 0.2 mm clearance, averaged over F.Cu and B.Cu, in 4 × 4 mm cells:
- Mean occupancy of SELV cells: 0.49.
- 67 of 216 cells are ≥ 0.60.
- RUDY demand: p95 1.71, 256 cells over 100 %.

| Region (mm) | Function / parts | Occupancy | Open links crossing |
|---|---|---|---|
| x 98–122, y 96–108 | ESP32 U2 east and south escape, Q10/U16 inhibit timer, C15/R13 PSU_SENSE | 0.60–0.83 | 7–8 per cell |
| x 90–102, y 88–96 | Relay supply and inhibit: Q8, U7, R6, C20/C21/C22, Q1/Q5 | 0.63–0.70 | 4–5 |
| x 118–126, y 92–112 | J6 HMI header, U15/U8/R3/C10/C23/R12 (USB/VBUS + PSU monitor) | 0.68–0.78 | 3–7 |
| x 86–90, y 108–112 | DI1 / RS485 (D61, R63) | 0.56 | 4 |

The outer columns (x < 84 and x 134–146) are at 0.1–0.5, so they have spare room. All 28 open links fan out of the ESP32 / inhibit core. The problem is concentrated wiring through one core area, not board area. See `C3b_congestion.png`.

## RD-118 Six-layer alternative (comparison only, not adopted)
| Item | 4-layer now (JLC04161H-7628) | 6-layer option (e.g. SIG / GND / SIG / +3V3 / GND / SIG, 1.6 mm) |
|---|---|---|
| Routing capacity | 2 signal layers; In2 must stay a solid +3V3 plane | 4 signal layers, 2 of them inner and GND-referenced. Roughly doubles low-speed capacity in the core |
| Planes | In1 GND, In2 +3V3 | 2 × GND + +3V3. Return paths improve |
| USB 90 Ω | W 0.30 / S 0.15 over In1 (fd_diffpair) | Must be recalculated on the new stack-up; stays on L1 over L2 GND |
| MAINS isolation | 8.5 mm keepout on all layers | Same. MAINS_ISO keepout applies to all 6 layers. **No reduction** |
| Schematic / BOM / mechanical | — | No change. Same outline, enclosure, HMI and LAN adapter interfaces |
| Fab cost | baseline | Industry 2026 price comparisons put 6-layer at about **+40–65 %** over 4-layer for the same size. JLCPCB small prototype promos make 5-pc samples low cost on both. **These are not quotes; a real JLCPCB quote for the exact board is needed before deciding** |
| Lead time | baseline | JLCPCB announced +≈5 days for 6+ layer standard orders on 6 Aug 2026 (temporary) |
| Other | JLCPCB raised 4-layer resin-plugged-via pricing (Aug 2026) | JLCPCB includes via-in-pad free on 6-layer, which suits the ESP32 EPAD and dense fanout |
| Engineering effort | continue manual P0 work with relocation | re-route the SELV area once on the new stack-up. MAINS copper can be kept identical |

**Option inside 4 layers (not yet tried by hand):** move the inhibit / PSU-monitor cluster and the USB/VBUS parts east into the free columns (x 134–146), clearing space around U2. My automated block placements (RD-106 A–E) did not converge. A guided manual relocation is still possible but is a placement change that needs review.

**The decision between the 6-layer and 4-layer routes belongs to the reviewer / product owner.** Nothing was changed.

## Evidence in this folder
- `native/P2-drc.rpt`, `native/P2_drc_violations.json`
- `boards/P2.kicad_pcb` (container), `boards/P2_native.kicad_pcb` (after native refill/save)
- `r115/*.log`, `*.json` (closer/negotiate logs with victims)
- `C3b_congestion.png` / `.txt`
- `scripts/` (all pipeline scripts, including the fixes above)
- `SHA256.txt`
