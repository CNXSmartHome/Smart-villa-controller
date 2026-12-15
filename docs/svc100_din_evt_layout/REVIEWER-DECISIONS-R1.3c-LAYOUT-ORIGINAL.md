<!-- Verbatim reviewer text received 2026-12-15 19:20 (Asia/Bangkok). Archived unchanged. -->
SVC-100 DIN R1.3c — Prototype Layout Authorization
Independent Reviewer Decision:

* Netlist assertions independently executed: RESULT ALL PASS.
* input_stage_r13c.py independently executed successfully.
* PCB inspected: 235 footprints, zero routed segments.
* Architecture: GO.
* Prototype schematic baseline: CONDITIONAL GO.
* Placement optimization and prototype layout development: GO.
* Final layout approval, PCB fabrication, mains operation and production: NO-GO.

RD-21 — Schematic baseline
Retain the current R1.3c schematic.
Keep Option A (47k/100nF) as the baseline and Options B (68k/68nF) and C (100k/47nF) as EVT assembly alternatives.
Do not select the production input BOM before physical validation.
No major redesign or new features are authorized.
RD-22 — PCB layout development
Optimize the preliminary placement on the existing 100 x 85 mm board.

1. Resolve RV1-K1 and J4-J5 courtyard overlaps.
2. Group each DI/Pulse input protection circuit near its associated connector.
3. Optimize AP63203 switching loops and decoupling placement.
4. Follow the W5500 manufacturer reference layout for PHY signals, crystal, power and magnetics.
5. Minimize relay driver and flyback current loops.
6. Establish dedicated mains isolation zones and all-layer copper keep-outs.
7. Do not treat the reported 8.01 mm pad separation as sufficient manufacturing margin.
8. Confirm bottom-side component clearance against the enclosure and mounting hardware.
9. Separate the Main PCB and HMI PCB into independent manufacturing projects.
10. Review test-point accessibility for a production fixture.

Evaluate a four-layer stack-up against two-layer alternatives. Select the stack-up based on routing feasibility, EMC, safety and assembly cost.
RD-23 — Assembly and sourcing
Double-sided SMT assembly is accepted for EVT.
Request PCBA quotations and DFM feedback, including through-hole assembly, optocoupler land patterns and bottom-side clearance.
Confirm procurement of U16 and critical components before EVT assembly.
Provide the actual footprint libraries and manufacturer land-pattern evidence.
RD-24 — Safety design basis
Split SD-2 into:
SD-2A: applicable product standard and safety design requirements, required before final routing.
SD-2B: physical compliance validation, required before production.
Do not postpone the entire safety design decision until Stage 5.
SD-1 fuse coordination and SD-6 contactor characteristics remain OPEN.
Assess whether unresolved safety decisions could require changes to the existing footprint or architecture before layout freeze.
Validate the proposed KiCad custom rules with a dedicated test board.
RD-25 — Input analysis limitations
Document that the present simulation contains assumptions rather than guaranteed component limits.
Add the combined pessimistic ICEO and clamp leakage case.
Sweep edge timing over all temperature corners.
Review the CTR extrapolation below 0.1 mA.
Review the unpowered rail model across temperature and component tolerance.
The simulated -0.273 V rail excursion fails the proposed -0.25 V acceptance criterion.
Evaluate optional DNP protection footprints as an EVT contingency. Do not populate or change the schematic baseline without review.
RD-26 — Deliverables
Prepare an EVT Layout Review Package containing:

* Main PCB KiCad project
* Separate HMI PCB project
* Actual footprint libraries
* PCB stack-up specification
* Placement and routing rationale
* Mains/SELV insulation map
* DRC test-board evidence
* PCB DRC report
* DFM/DFT review
* Updated enclosure STEP and interference report
* BOM and assembly alternatives
* Supplier quotations
* Updated safety blockers
* Updated RELEASE_GATES.md
* LAYOUT-REVIEW-BRIEF.md

Do not order PCB fabrication or energize mains without the required independent approval.
Keep SVC-200 and RoomBus development separate.
The objective is now an EVT-ready PCB layout, not another speculative schematic revision.
