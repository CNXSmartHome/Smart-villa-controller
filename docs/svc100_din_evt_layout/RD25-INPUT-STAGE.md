# SVC-100 DIN EVT - RD-25 input-stage analysis additions

Script `hardware/kicad/svc100_din_r1_3/rd25_input_stage.py` (re-uses all models of `input_stage_r13c.py`), full output `rd25_input_stage.txt`. **The schematic baseline is unchanged** (option A 47k/100nF; B 68k/68nF and C 100k/47nF are EVT assembly alternatives, RD-21). Every number below is a model result (C) built on typical graphs (G) and assumptions (A); none is a PASS.

## Statement of the assumptions (RD-25)
The simulation depends on: typical CTR vs IF and vs temperature curves (G, Lite-On Fig.5/7), an assumed unit spread 0.7..1.5 (A), ageing x0.5 (A, no Lite-On figure), ICEO max scaled with the typical temperature slope (A), Schottky clamp leakage max = 4.5 x typical (A), Shockley-fit diode models with assumed temperature coefficients (A), and an assumed rail-diode model for the unpowered case (A). The production input BOM is **not** selected; EVT-06/06c/06g measurements decide (RD-21).

## Results
1. **Combined pessimistic OFF case** (ICEO max-est + clamp leakage max-est together): margin >= 1 up to 70 C for A (2.09) and B (1.44); C fails at 70 C (0.98). At 85 C **all three fail** (A 0.36, B 0.25, C 0.17) - the 85 C max-est clamp leakage (about 300 uA) drives about 130 uA into the LED. This combined case is a stacking of two estimates, not a datasheet limit.
2. **Edge-timing sweep -10/25/70/85 C** (criterion A: edge seen within 7.5 ms): no option meets 7.5 ms at every corner with the pessimistic sets. Rise with typical leakage is 6.9-7.2 ms for all options (little margin); with max-est leakage it fails at 70-85 C. Fall with ageing x0.5: A fails everywhere (18 ms at 25 C, "never" at -10/85 C = ON margin < 1), B fails at -10/85 C, C passes (<= 4.4 ms). Without ageing all falls are <= 4.9 ms.
3. **CTR below 0.1 mA**: the model holds N.CTR flat at the 0.1 mA value (0.03) below the graph range; for OFF this over-estimates Ic, i.e. is conservative. With N.CTR raised to 0.15 the 70 C OFF margins drop to A 1.77 / B 1.22 / C 0.83; with no fall-off at all (bound 1.0) all fail at 70 C. At 85 C the LED current is above 0.1 mA (inside the graph), so the extrapolation does not change the 85 C result. ON is unaffected (IF min 0.59 mA).
4. **Unpowered -28 V rail model**: open (unloaded) rail: -0.301 V at -10 C, -0.272 V at 25 C, -0.22 V at 85 C (nominal rail diode); with VF x0.85: -0.281 / -0.249 / -0.192 V. The -0.25 V criterion fails at -10 and 25 C, the -0.3 V absolute maximum is reached at -10 C. **New finding:** the current into the rail is only nA to a few uA (almost all fault current goes through the input clamps to GND), so the open-rail voltage is set by the diode low-current extrapolation (A). A rail load of 1 Mohm brings it to -0.13 V (-10 C) / -0.20 V (25 C). The real unpowered rail resistance must be measured (EVT-01c) before this is judged.
5. **DNP contingency** (evaluated, **not added**): a low-VF Schottky footprint GND -> +5V would hold the rail at about -0.003..-0.016 V in all corners. Adding even a DNP footprint is a schematic + layout delta and needs reviewer approval; recommended only if EVT-UPR fails. Space for an SMA footprint exists near D36 on B.Cu.

## Recommendation (for the reviewer)
- Keep A as baseline for EVT as decided; assemble B and C variants on EVT boards as planned.
- Add to EVT-06g: rise/fall timing at -10 and 85 C, and clamp leakage measurement of the actual PMEG6010CEJ lot at 85 C - results 1 and 2 hinge on that number.
- Add to EVT-01c: unpowered +5V rail resistance and the -28 V UPR test at 25 C and -10 C.
