# SVC-100 EVT-R6 — RD-106..112 engineering report (Claude, C4-partial)

Status: **NOT routing complete. NOT natively verified. No PASS claimed.**
PCB fabrication: NO-GO. 230 VAC operation: NO-GO. Physical energization: NO-GO.
No production-release tag. No new product features. SVC-200 / RoomBus untouched.

Baseline: C3b, commit `bd15d28`, board SHA-256 `d542e4e2…f512` (natively verified: DRC 0 errors, 28 open). C3b stays the HEAD board on branch `hardware/svc100-din-evt-r6-c2-claude`; the C4 candidate is stored separately under `boards/I3.kicad_pcb`, so C3b stays recoverable without a revert.

Candidate I3 board SHA-256: see `SHA256-I3.txt`.

## RD-106 Placement — result: hand placement kept

| Candidate | Method | RUDY p95 | Open after 15-pass route (F/B) | Open with In2 low-speed |
|---|---|---|---|---|
| C3b (baseline hand placement) | — | 1.71 | 46 | 26 → **17 (I3)** |
| A | SA anneal, cohesion 0.15 | 2.50 | 68 | — |
| B | SA blocks, cohesion 0.30 | 1.81 | not routed (RUDY worse) | — |
| C | SA blocks, cohesion 0.08 | 2.17 | not routed (RUDY worse) | — |
| D | SA anneal, cohesion 0.40 | 2.08 | 89 | — |
| E | region-constrained floorplan (`regions_E.txt`) | 2.03 | 68 | 57 |

Notes:
- All candidates keep the 26 fixed parts (MAINS, connectors, U2, buck U1/L1/C3/C4/C5/C6), with 176 movable SELV parts. Legality covers courtyards, THT pads, MAINS 8.7 mm, MAINS_ISO, holes and enclosure keepouts. E kept 3 illegal parts (Q4, U12, U15); it was routed for comparison only.
- No unrestricted autorouting was run on a saturated placement. Every run was fanout + Freerouting with KEEP copper fixed (MAINS 103 objects + buck SW/BST).
- **Finding:** the automated block floorplans were all worse than the existing placement on both RUDY and open count. The bottleneck is layer capacity, not placement. The largest gain came from allowing low-speed nets on In2, which ROUTING-HANDOFF-R6 permits: "+3V3 pour plus low-speed signals only". USB, SPI, buck SW, coil, BST, FIELD and TERM nets stayed off In2.
- I3 footprint positions are identical to C3b. The only difference is C21 at rot 0 vs 360, which is equivalent. verify.py reports "moved 117" because of a formatting difference in the comparison; a coordinate diff gives 0.000 mm.

## RD-107 Critical routing — partial

- MAINS copper 103/103 IDENTICAL. Buck SW/BST copper 9/9 IDENTICAL (C4 bootstrap geometry preserved). Zone definitions IDENTICAL. Pad-net changes: 0.
- Container clearance screen (0.2 mm / 0.3 mm FIELD): 0 violations. No clearance or width rule was reduced.
- The +5V CIN segment U1.3→C3.1 was re-added at 0.8 mm.
- **Still open (17 container-side):**
  - +5V: C3/U1 group ↔ rest; R90/R100/R111 ↔ U8.6.
  - +5V_PSU: C11/R5 ↔ F5/U9; Q8.2 ↔ R6.1.
  - RLY_5V: D13/D14/K3/K4 ↔ rest; Q8.3.
  - ARM_Q: TP30 (38 mm).
  - ETH_MISO: R132.
  - ETH_SCLK: U18.2.
  - GND: J5 shell ×2, C30.2, J6.6 (0.00 mm, expected to be closed by the GND pours; must be confirmed natively).
- Power/inhibit nets (+5V group, RLY_5V, ARM_Q) are therefore **not complete**. This is the P0 work left.

## RD-108 USB / SPI — NOT met

- I3 USB: DP 67.1 mm, DM 71.9 mm, skew 4.8 mm, 10 vias in total, F.Cu + B.Cu. This **fails** the RD-108 / R6 target: coupled W0.30/S0.15 on F.Cu over In1 (90.7–92.4 Ω per fd_diffpair.py), at most one via pair, mismatch < 1 mm.
- A dedicated hand-routed pair is needed. It requires a reserved F.Cu corridor U3→D20→J5 and a decision on D20 (currently on B.Cu: flip it to F.Cu, or accept one via pair).
- SPI lengths are in `evidence/I3_metrics.txt`. SPI is not on In2. No length/return review was done beyond that.

## RD-109 Power integrity — calculation done, plane check pending

- `evidence/pi_calc_output.txt`:
  - +5V peak 0.80 A against IRM-10-5 2.0 A (60 % margin).
  - 3V3 peak 0.70 A.
  - 0.8 mm outer track carries 2.03 A at ΔT 10 °C.
  - +5V drop 34 mV over 60 mm.
  - Via rule: ≥ 2 × 0.6/0.3 vias or 1 × 0.8/0.4 via per 1 A.
- Figures are datasheet assumptions (A), not measurements.
- **Open item:** I3 puts 368 In2 segments (32 low-speed nets) into the +3V3 plane layer. The In2 neck values above came from C3b and **must be re-checked after native refill** (plane_audit.py). In1 GND carries no tracks.

## RD-110 Assembly — partial

- Footprint measured against the ESP32-WROOM-32UE datasheet:
  - 38 pads of 1.5 × 0.9 mm, pitch 1.27 mm.
  - Pad row spacing 17.10 mm.
  - EPAD envelope 3.8 × 3.8 mm, nine-grid paste.
  - Courtyard 19.5 × 20.2 mm.
  - Module 18.0 × 19.2 × 3.2 mm.
- The datasheet says EPAD soldering is optional and that excess paste raises the module. The segmented paste is consistent with that.
- Row spacing and EPAD size could not be confirmed against the datasheet drawing text: status **M (to be checked against the drawing)**.
- The mechanical re-check against the LAN adapter, HMI and enclosure was **not repeated** for I3. Placement is unchanged from C3b, so the C3b result should still hold, but this was not re-run.

## RD-111 Verification

| Check | Result |
|---|---|
| Fresh schematic netlist (kicad-cli, 2026-12-18) vs I3, strict bidirectional | **PASS**: 0 mismatches, 0 missing, 0 extra (542 pins / 549 pads) |
| MAINS identity vs C3b | 103/103 IDENTICAL |
| Container clearance screen | 0 |
| Container open links | **17**: NOT zero |
| Native refill + DRC | **NOT RUN**: the KiCad MCP on the Mac is in a broken state ("SWIG proxy is dehydrated… restart the MCP server") |
| Isolated copper / plane continuity | NOT RUN (needs native refill) |

## RD-112 Handoff

- C3b (bd15d28) unchanged on the branch. The I3 candidate and evidence are committed only under `docs/svc100_din_evt_r6/engineering/rd106_claude/`. The canonical branch (f2e5add) and the Codex EVT-R6-ENG lock were not touched.
- Reproduction (container): `route_candidate_in2.sh`, then `winroute.py … --global_ --in2 --shuffle 7 --passes 25`, then add the CIN segment. Scripts are in `scripts/`. Freerouting 1.9.0 runs under xvfb.

## Next steps (in order)

1. Restart the Claude desktop app / KiCad MCP. Then run native open, refill, save and DRC on `I3`, plus plane_audit for In2 +3V3.
2. Hand-route the P0 power links (+5V, +5V_PSU, RLY_5V, ARM_Q) at 0.8 mm / via rule.
3. Reserve an F.Cu USB corridor and hand-route the coupled pair; decide on D20.
4. Close ETH_MISO / ETH_SCLK, then repeat native DRC and the netlist check.
