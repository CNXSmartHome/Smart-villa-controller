# SVC-100 DIN — EVT-R2 delta report (RD-27 … RD-35)

Branch `hardware/svc100-din-evt-r2` (from b89a9b6; reviewed baseline ca31aae). No tag. Fabrication, mains operation and production: **NO-GO**. No SVC-200 / RoomBus features.
Evidence classes: D datasheet, G graph, A assumption, C calculation/script, M measured in CAD, S simulation.

| RD | Request | Status | Evidence |
|---|---|---|---|
| RD-27 | creepage rule correction, explicit J1.6/J1.8, review J1/H* exclusions, new DRC test cases | **DONE** — rules rewritten; test board 37/37 cases match | `svc100_din_main_evt.kicad_dru`, DRC-TESTBOARD-REPORT.md, `no_net_copper_audit.py` |
| RD-28 | move J6, DI2-DI4 protection near J3, TVS return, harness re-check | **DONE (placement)** — J6 moved; first-stage protection 5-12 mm from J3 (was 18-20 mm); harness re-modelled, no interference | PLACEMENT-R2.md, ENCLOSURE-INTERFERENCE-R2.md |
| RD-29 | RV1 body gaps, Formex opening, abnormal heating | **DONE for geometry** — all RV1 3D body gaps >= 2.05 mm; barrier opening follows RV1. Abnormal-heating / material assessment: **OPEN** (independent) | ENCLOSURE-INTERFERENCE-R2.md, `rv1_*.py` |
| RD-30 | DNP rail clamp GND->+5V, schematic/netlist/PCB/BOM/assertions | **DONE** — D39 (DNP, D_SMA, part TBD) added; ERC 0; assertions 169/169; split PASS; placed next to D36 | `netlist_diff_EVT_R1_R2.md`, `netlist_check.txt` |
| RD-31 | IEC 60730-1:2024 primary; IEC 60669-2-1 + Thai; keep G5NB / IRM-10; outer-layer mains evaluation | **PARTIAL** — basis recorded; outer-only MAINS routing evaluated and **not achievable** with the current MOV row (2 inner track chains remain: AC_N on In1, COM on In2) → solid-insulation approval needed or MOV row re-design; SD-2A, SD-1, SD-6 **OPEN** | SAFETY-BLOCKERS-EVT.md (R2 section) |
| RD-32 | manual routing of critical circuits; placement of C3/C4/L1/Y1/D12/Q3/D13; manufacturer stack-up + Ethernet impedance | **PARTIAL** — placement items done (flyback D 3.1 mm from each relay, buck cluster kept as v3 group: C3 pad 2.5 mm from VIN); **routing not done** (board is unrouted except MAINS); manufacturer stack-up and impedance: **OPEN** (needs PCB maker data) | PLACEMENT-R2.md |
| RD-33 | 58 parts near THT, 142 mismatches, 42 evidence rows, fiducials, silkscreen, panel, quotes, opto height, flipped footprints | **PARTIAL** — footprint audit: **0 copper differences in 224 footprints** (with positive control); mismatch cause identified (non-copper only). Opto max height: Lite-On drawing is an image, value not obtained (still assumed 4.0 mm; 1.00 mm air). Fiducials, silkscreen, panel, PCBA quotes, 42 land-pattern rows, THT keep-out: **OPEN** | FOOTPRINT-AUDIT.md |
| RD-34 | master schematic + netlist, reproducible scripts | **DONE** — master project included in the package; REPRODUCE.md | REPRODUCE.md |
| RD-35 | final layout review deliverables | **NOT READY** — see the list in the brief; the board is not routed | LAYOUT-REVIEW-BRIEF-R2.md |

## Findings worth the reviewer's attention
1. **KiCad 10 creepage rules are net-based.** A creepage rule whose condition uses an item property (`Type`, `Name`, `memberOfFootprint`) or even `true` is **silently disabled** — the main board then shows 0 errors even with a tightened limit. Proven by a positive control (limit raised to 9.5 mm: 27 errors with a net-only condition, 0 with the item term). Therefore floating conductors are checked by the item-level clearance rule (flat-board surface path >= straight line), and every rule has a positive control on the test board.
2. **Mounting holes:** the screw shank fills the hole and is accessible metal. The hole rule was raised from 6.4 mm to **8.5 mm** (reinforced layout value). F2 was 8.33 mm from the H1 hole edge — moved 0.8 mm down, now 9.01 mm (copper) / 9.78 mm (body to screw, CAD).
3. **Relay row moved 2.75 mm** (all four relays, so the K1 contact does not approach the K2 coil: a K1-only move gave 7.78 mm MAINS-to-SELV). PS1 moved 2.0 mm, RV2 1.25 mm. Antenna coax route lowered 2 mm to clear PS1.
4. Main board DRC (placement + MAINS copper, SELV unrouted): **0 errors**; warnings: 145 lib_footprint_mismatch (explained by the audit), 290 silkscreen, 3 silk-edge.
