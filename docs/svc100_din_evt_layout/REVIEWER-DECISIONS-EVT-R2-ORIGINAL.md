# SVC-100 DIN — EVT Layout Independent Reviewer Decisions

**Reviewed baseline:** ca31aae07c5cd9909e8f84c9c46228ad8ecd245b

**Status:**
- Architecture: GO
- Four-layer EVT stack-up: APPROVED IN PRINCIPLE
- Placement optimization: GO
- SELV routing development: GO
- Final mains routing approval: NO-GO
- Fabrication: NO-GO
- 230 VAC operation: NO-GO

## RD-27 — Creepage rule correction

Reject the blanket exclusion of all no-net conductive items.

The condition B.NetName != '' may exclude floating copper from reinforced creepage assessment.

Exclude only verified non-conductive rule-area objects. Evaluate J1.6 and J1.8 explicitly.

Review the broad J1 and H* clearance exclusions.

Add DRC test cases for:
- Floating conductive pads
- Isolated copper islands
- Mounting hardware
- Filled SELV zones
- Inner-layer conductors
- Reversed A/B item ordering
- Actual accessible-metal geometry

Re-run the complete DRC test board and document expected versus actual results.

## RD-28 — J6 relocation

APPROVED.

Move J6 to free the proposed 8 x 12 mm area above J3.

Place DI2-DI4 protection components closer to their connector pins. Optimize TVS transient return paths.

Re-check HMI harness, insertion access and enclosure interference.

## RD-29 — RV1 placement

Do not approve the current 0.70 mm RV1-K1 and 0.95 mm RV1-J1 body gaps as final.

Investigate local relayout. A 2 mm body gap is an engineering target, not a normative safety requirement.

Update the Formex barrier opening to match the actual RV1 position.

Obtain independent abnormal-heating and material assessment before final approval.

## RD-30 — Optional rail clamp

APPROVED to add a DNP contingency footprint.

Anode: GND.
Cathode: +5V.

Update schematic, netlist, PCB, BOM and assertions together.

Select the exact diode only after verifying low-current forward voltage and hot reverse leakage.

Default population remains DNP.

The latest unpowered model reaches -0.301 V at -10 C. This is a model result, not a measured voltage.

## RD-31 — Safety design basis

Use IEC 60730-1:2024 as the primary candidate for independent safety assessment.

Evaluate IEC 60669-2-1 applicability and Thai national requirements.

Retain K1-K4 Omron G5NB-1A4-EL-HA and PS1 IRM-10-5 pending approval.

Manufacturer documents indicate reinforced insulation for relevant sealed G5NB models and OVC III support for IRM-10 under IEC 61558 conditions.

These component ratings do not constitute end-product compliance.

SD-2A remains OPEN until approved by the qualified safety reviewer.

Evaluate moving all mains copper to the outer layers. If inner-layer mains tracks remain necessary, obtain approval of the relevant solid-insulation requirements.

SD-1 and SD-6 remain OPEN.

## RD-32 — Routing strategy

Use manual routing for:
- Mains
- AP63203 buck converter
- W5500 PHY and crystal
- USB differential data
- RS485 protection
- Relay drivers and flyback paths
- Ground and power zones
- HMI PCB

Freerouting may assist non-critical low-speed SELV nets only.

Lock critical tracks, enforce keep-outs, and review all imported routing.

Optimize C3, C4, L1, Y1, D12, Q3 and D13 placement.

Obtain the PCB manufacturer's actual stack-up and calculate Ethernet differential impedance.

## RD-33 — DFM

Resolve or obtain assembler approval for the 58 bottom-side parts within 3 mm of THT pads.

Review all 142 footprint mismatch warnings individually or by verified systematic cause.

Complete the 42 pending manufacturer footprint evidence rows.

Add fiducials, clean silkscreen, confirm panelization and obtain PCBA quotations.

Verify optocoupler maximum height and enclosure tolerance.

Do not treat flipped footprints as automatically safe without checking pad geometry and orientation.

## RD-34 — Reproducibility

The independent check_split.py execution failed because the master svc100_din_r1_3.net was missing.

Include the original master schematic and XML netlist in the next review package.

Include reproducible script paths and instructions.

The RD-25 calculation script was independently executed and its text output matches the supplied result.

## RD-35 — Final layout review deliverables

Provide:
- Fully routed Main PCB
- Fully routed HMI PCB
- Master schematic and netlist
- Updated schematic including the DNP clamp
- Zero unresolved electrical connections
- Filled copper zones
- Final DRC report with no unresolved violations
- Updated DRC test-board results
- Independent clearance/creepage and insulation audit
- Critical routing screenshots
- Actual manufacturer stack-up
- Footprint audit
- Updated enclosure STEP and interference report
- PCBA DFM feedback
- Supplier quotations
- Updated release gates

Do not order fabrication or energize mains.

No SVC-200 or RoomBus features are authorized in this revision.