<!-- Verbatim reviewer text received 2026-12-15 18:29 (Asia/Bangkok). Archived unchanged as the R1.3c baseline input. -->
SVC-100 DIN R1.3c — EVT Design Candidate

Independent reviewer results for R1.3b:

* Netlist assertions independently executed: 168/168 PASS.
* Independent R1.3a-to-R1.3b XML comparison: 235 components unchanged, all net connectivity unchanged, only U11-U15 footprints changed.
* Architecture: GO.
* U16 package decision: APPROVED.
* No major redesign or new features authorized.

RD-14 — U16

Retain Nexperia 74LVC1G123DP,125 on TSSOP-8.

Close RD-08 as a footprint strategy decision. Do not pursue a universal footprint.

Confirm procurement availability before EVT assembly.

RD-15 — Input pull-up decision

Retain the existing 47k / 100nF population as the EVT baseline.

Evaluate these assembly alternatives:

A: 47k / 100nF
B: 68k / 68nF
C: 100k / 47nF

Affected references:

* R71, R81, R91, R101, R110
* C31, C32, C33, C34, C35

No PCB footprint changes are required.

The 100k option improves ON-state CTR margin but reduces OFF-state leakage tolerance.

Correct false_trigger() in clamp_candidates_sim.py. The pull-up resistance is currently hard-coded to 47000 ohms.

Calculate both ON-state and OFF-state margins for all three alternatives, including:

* GPIO input thresholds and leakage
* Optocoupler dark current
* Clamp diode leakage
* TVS leakage
* CTR variation at actual LED current
* Temperature and ageing assumptions
* Supply and resistor tolerances
* Effective capacitance and pulse timing

Do not treat typical CTR curves as guaranteed minimum values.

The existing 181 uA leakage threshold is applicable only to the assumptions of the 47k model.

RD-16 — Simulation corrections

The current tolerance sweep does not vary the 2.2k series resistor or cable resistance, despite claiming all resistor tolerance corners.

Parameterize these values and rerun the analysis.

Distinguish graph-derived data, assumptions and measured limits.

RD-17 — EVT corrections

1. EVT-06c: Remove the 10k leakage sense resistor measurement option. At 90 uA it creates a 0.9 V burden and changes diode bias.
2. Use a low-burden microammeter or SMU and record actual reverse voltage.
3. Unify the unpowered rail acceptance criteria in EVT-06 and EVT-06d. Check every affected IC absolute maximum rating.
4. Clarify mandatory watchdog timeout limits versus design targets.
5. Characterize all three pull-up options at temperature before production BOM selection.

RD-18 — Optocoupler footprint

Accept the U11-U15 change to SMDIP-4_W9.53mm as a proposed correction.

Verify actual manufacturer land pattern, solder fillet allowance, assembly tolerances and placement clearances with the PCB assembler.

RD-19 — Release gates

Remove the circular dependency requiring physical EVT results before a prototype design can be released.

Separate:

1. Prototype schematic release.
2. PCB layout and independent safety design review.
3. Low-voltage prototype fabrication.
4. Low-voltage EVT.
5. Mains safety validation by an approved qualified laboratory.
6. Production design freeze.

This does not authorize final PCB routing, fabrication or mains operation before their respective reviews.

SD-1, SD-2 and SD-6 remain OPEN.

RD-20 — Vendor data

Send the existing vendor data requests to CHINT, Mersen, Nexperia and Lite-On.

Do not mark the requests as sent unless actually sent.

Deliverables

* R1.3c delta report
* Corrected input simulation and comparison table
* Updated EVT test plan
* Updated RELEASE_GATES.md
* Updated assembly BOM alternatives
* Preliminary PCB placement
* Remaining safety and vendor-data blockers

Do not add SVC-200, RoomBus, curtain or touch-panel functionality to SVC-100.

The objective is an EVT design candidate, not another major schematic redesign.
