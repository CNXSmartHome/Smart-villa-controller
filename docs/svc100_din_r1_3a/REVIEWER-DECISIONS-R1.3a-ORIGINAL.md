<!-- Received 2026-12-15 16:36 (Asia/Bangkok). Verbatim copy of the independent reviewer's decisions on the R1.3 review pack. Do not edit; status tracking is in REVIEWER-DECISIONS.md -->

# SVC-100 DIN R1.3a — Independent Reviewer Decisions

## RD-01 — GPIO15 / R123: APPROVED

Retain R123 = 4.7 kΩ pull-down.

The suppression of ESP32 ROM UART boot messages in the LAN SKU is accepted. Application logging must remain available.

Verify serial flashing, Ethernet initialization, and SKU-specific boot behavior during EVT.

No GPIO reassignment is required.

## RD-02 — Contactor selection: CONDITIONAL APPROVAL

Retain CHINT NCH8-25/20, 220/230 VAC coil, as the reference contactor.

SD-6 remains OPEN until the actual ordering code, coil pick-up VA, holding VA, inrush waveform, drop-out timing, and operating temperature limits are verified.

Evaluate CHINT NCH8-Z as a potential low-noise, low-power alternative. Do not substitute it automatically.

The published coil power of the Z series must not be treated as a guaranteed pick-up inrush rating.

Check compatibility with external coil suppression and the operating temperature inside the IP65 consumer unit.

## RD-03 — Upstream fuse coordination: OPEN

Evaluate Eaton C10G2 first, followed by C10G4 and Mersen FR10GG50V2/V4.

Correct the coordination acceptance criterion in MAINS-SAFETY-AUDIT.md.

Upstream total-clearing I²t below the downstream fuse nominal melting I²t is not sufficient evidence of conditional short-circuit breaking capacity.

Obtain:

- Minimum pre-arcing I²t
- Maximum total-clearing I²t
- Peak let-through current curves
- Time-current characteristics
- Manufacturer-supported backup protection or series coordination evidence
- Installation prospective short-circuit current

If coordination cannot be established, evaluate a higher-breaking-capacity onboard fuse architecture.

Short-circuit validation must be performed by a qualified laboratory.

SD-1 and SD-2 remain OPEN.

## RD-04 — U16 sourcing: ALTERNATE IDENTIFIED

Primary candidate: Nexperia 74LVC1G123DP,125.

Additional candidate: Nexperia 74LVC1G123DP-Q100H.

Retain TI SN74LVC1G123DCTR as an alternate.

Independent review confirms that the Nexperia 74LVC1G123 logical pin mapping matches the existing U16 netlist on all eight pins.

Before approving the alternate:

- Compare TI DCT and Nexperia SOT505-2 land patterns.
- Recalculate pulse-width limits using the Nexperia datasheet.
- Verify Rext and Cext operating conditions.
- Verify power-on, CLR rising-edge triggering, retriggering and brown-out behavior.
- Confirm authorized distributor availability.

Do not copy TI timing limits into the Nexperia calculation without verification.

## RD-05 — D61-D65 clamp diodes: REPLACEMENT EVALUATION APPROVED

BAT54WS has insufficient design headroom for the proposed +28 V miswire condition and presents a potential lifecycle risk.

Evaluate these candidates:

1. Nexperia PMEG4010BEA, 40 V, SOD323.
2. Nexperia PMEG4010CEA, 40 V, SOD323.
3. Nexperia PMEG6010CEJ, 60 V, SOD323F.

Start with PMEG4010BEA.

Evaluate actual transient voltage across the diode, forward voltage at approximately 13 mA, reverse leakage at elevated temperature, package dimensions, polarity, lifecycle and distributor availability.

Repeat powered and unpowered input fault simulations for all five inputs.

Prefer the 60 V candidate if the 40 V device cannot maintain adequate transient margin.

Do not claim ±28 V continuous miswire immunity until physical EVT is completed.

## RD-06 — Git workflow: APPROVED

Commit the current R1.3 review package as an engineering review baseline.

Recommended branch:
hardware/svc100-din-r1.3a

Recommended commit:
docs(hardware): archive R1.3 review baseline and reviewer decisions

Then implement the approved R1.3a corrections in a separate commit.

Preserve the original R1.3 files or their reproducible Git revision.

Do not create a production-release tag.

## RD-07 — Release status

- System architecture: GO
- Preliminary placement: GO
- Git review baseline: GO
- Schematic freeze: CONDITIONAL
- Final PCB routing: NO-GO
- Production release: NO-GO
- 230 VAC operation: NO-GO

No new features are authorized in this revision.

Keep SVC-200 and RoomBus development separate.

Update REVIEWER-DECISIONS.md, BOM-ALTERNATES.csv, MAINS-SAFETY-AUDIT.md, POWER-BUDGET.md and RELEASE_GATES.md accordingly.

Clearly distinguish verified datasheet evidence, calculations, simulations, sourcing information and physical test results.