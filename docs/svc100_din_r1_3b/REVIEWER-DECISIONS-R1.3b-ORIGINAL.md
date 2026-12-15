<!-- Verbatim reviewer text received 2026-12-15 17:06 (Asia/Bangkok). Archived unchanged as the R1.3b baseline input. -->
SVC-100 DIN R1.3b — Independent Reviewer Decisions
R1.3a architecture is conditionally approved. No major redesign or new features are authorized.
RD-08 — U16 footprint strategy
Evaluate a common VSSOP-8 footprint for:

* TI SN74LVC1G123DCUR
* Nexperia 74LVC1G123DC,125

Verify exact package drawings, land patterns, pin assignments, sourcing, timing limits and startup behavior independently.
If true assembly-time compatibility cannot be established, retain Nexperia 74LVC1G123DP on the existing TSSOP-8 footprint.
Do not create an unnecessarily complex universal footprint.
RD-09 — Input clamp approval
Retain PMEG6010CEJ, feed resistor 330R and LED shunt 4.7k as conditional EVT candidates.
Independent review of Nexperia datasheet, January 2023, page 3, Figure 2:

* Reverse leakage at 4–5 V and 85°C: approximately 60–70 µA typical.
* Reverse leakage at 4–5 V and 125°C: approximately 600–700 µA typical.
* These are graph-derived typical values, not guaranteed maximum limits.

Retain the EVT-06c acceptance target below 90 µA at 85°C, pending supplier confirmation and physical characterization.
Verify CTR at actual operating current, hot leakage, resistor tolerance, contact wetting current, and powered/unpowered fault conditions.
Check fault dissipation of the 330R 0603 feed resistors separately.
RD-10 — CHINT contactor
Retain NCH8-25/20 as reference.
Pick-up VA, holding VA and inrush data remain unavailable from the public documents reviewed.
Request the exact coil data from CHINT. Perform EVT-14 in an approved laboratory if manufacturer data cannot be obtained.
SD-6 remains OPEN.
RD-11 — Mersen fuse candidate
Independent review of Mersen document DS-LFCY10GG-08-0322_EN, page 15, gives the following approximate graph-derived values:
FR10GG50V2:

* Pre-arcing I²t: 4.4 A²s
* Clearing I²t at 290 VAC: 5.9 A²s
* Clearing I²t at 500 VAC: 7.4 A²s

FR10GG50V4:

* Pre-arcing I²t: 34 A²s
* Clearing I²t at 290 VAC: 44 A²s
* Clearing I²t at 500 VAC: 55 A²s

These values are preliminary estimates, not guaranteed limits at 230 VAC.
Prioritize FR10GG50V2 for coordination assessment, while verifying PSU cold-start inrush compatibility.
Do not treat I²t comparison as proof of conditional breaking capacity.
SD-1 and SD-2 remain OPEN.
RD-12 — EVT plan corrections

* EVT-06c: measure actual diode leakage separately from LED shunt current.
* EVT-06d: tighten unpowered rail acceptance criteria and explicitly prohibit unintended partial powering.
* EVT-04c: add temperature characterization of watchdog timeout.
* EVT-06: distinguish contact wetting current from optocoupler LED current.
* EVT-15: no operation beyond contactor temperature rating without manufacturer-supported limits.
* EVT-14: classify 10,000 cycles as initial endurance screening, not lifetime qualification.

RD-13 — Remaining documentation
Complete the remaining level-C pinout and footprint checks:
U5, U11-U15, J5, Q5, Q6 and Q8.
Update:

* REVIEWER-DECISIONS.md
* BOM-ALTERNATES.csv
* PINOUT-AUDIT.md
* MAINS-SAFETY-AUDIT.md
* EVT-TEST-PLAN.md
* RELEASE_GATES.md

Release status
Architecture: GO
Preliminary placement: GO
Schematic freeze: CONDITIONAL
Final PCB routing: NO-GO
Production: NO-GO
230 VAC operation: NO-GO
No additional SVC-200 or RoomBus features are authorized.
The next objective is to close the remaining design decisions and obtain independent electrical safety input, rather than repeatedly redesigning the circuit.
