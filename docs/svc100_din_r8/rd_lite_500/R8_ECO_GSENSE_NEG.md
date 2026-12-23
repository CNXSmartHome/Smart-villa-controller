# ECO-GSENSE-NEG — negative ground-offset detection (focused single-PCB candidate)

**Origin:** reviewer disposition on 7e8fc6b (item B). Candidate for the **single-PCB Lite study only**; the Standard baseline is not modified. Study, no schematic yet. Calculator: `eco_gsense_neg_calc.py` → `.out`.

## 1. Concept
Unused TPS3700 comparator A (U8, INA+ today held high by R32, OUTA pulled up by R33):
`+3V3 —Rt— INA+ —Rb— GSENSE` (Kelvin from the CPU-section ground). V_INA = a·V33 + (1−a)·Vg, a = Rb/(Rt+Rb).
OUTA (open drain) goes LOW when V_INA falls below V_IT− (387–400 mV) and releases above V_IT+ (396–404 mV); wired-AND with OUTB (positive-offset detector) into GND_OK. This corrects the earlier "≈0.8 V bias" idea: the divider attenuates Vg by (1−a), and the trip is on the **falling** threshold.

## 2. Worst-case trip (V33 3.25–3.35 V [ASSUMED ±1.5 %, VERIFY TPS7B8633], 1 % resistors, V_IT± full range)
| Rt / Rb | INA+ at Vg = 0 | negative trip Vg | release Vg | bias current | INA+ reaches 0 V at Vg = |
|---|---|---|---|---|---|
| 100k / 27.4k (proposed) | 0.688–0.732 V | **−0.441 … −0.365 V** | −0.430 … −0.360 V | 27 µA | −0.87 V |
| 100k / 30.1k | 0.740–0.787 V | −0.523 … −0.441 V | −0.511 … −0.436 V | 26 µA | −0.96 V |
| 100k / 24.9k | 0.638–0.679 V | −0.366 … −0.296 V | −0.354 … −0.291 V | 27 µA | −0.79 V |
Proposed 100k / 27.4k: negative trip −0.37…−0.44 V, roughly symmetric to the positive trip +0.396…+0.404 V. The threshold spread is set mainly by the 3V3 tolerance; 0.1 % resistors do not help much.

## 3. Checks the reviewer required
| Item | Finding | Action |
|---|---|---|
| INA+ input range | stays ≥ 0 V down to Vg ≈ −0.87 V; trip happens first (−0.44 V worst) | OK for the trip; below −0.87 V INA+ goes negative → same protection as INB− (next row) |
| **Existing INB− exposure** | INB− = GSENSE through R30 1 k. For Vg < −0.3 V, INB− exceeds the −0.3 V absolute maximum (Standard too). Current limited by R30 1 k | add a Schottky clamp (e.g. BAT54 class, GND → INB−/INA+) or a larger series R with the 1 nF filter re-timed — **part of this ECO, and a Standard-register item (SP-06b)** |
| GSENSE open | R29 1 M pulls GSENSE to +3V3 → OUTB LOW → GND_OK 0 (safe); INA+ high → OUTA not tripped (no conflict) | safe |
| GSENSE shorted to power GND | Vg = 0 → no trip, detection lost (latent), as today | ICT continuity check |
| GSENSE shorted to +3V3 | OUTB trips | safe |
| Bias back-feed | 27 µA from +3V3 into the CPU ground through Rb → mV-level, no effect; when +3V3 is absent nothing is fed | OK |
| Common cause | both comparators share U8, its VDD (+3V3) and GND; a dead U8 or lost VDD → outputs not driven LOW → R31 holds GND_OK HIGH (**not safe-side**) | existing gap for the positive detector too; mitigation candidates: firmware plausibility at boot (FW-A6-3), or PG_3V3 already gates PWR_OK — document, reviewer to decide |
| Power-up / brownout | below TPS3700 VDD min (1.8 V) the outputs are undefined, but PWR_OK is also gated by PG_3V3 (TLV803) so outputs stay OFF | OK by gating; verify in V-4 |
| Fault → output OFF time | comparator t_pd (tens of µs, datasheet) + 1 k/1 nF (1 µs) + U9/U11 gates + KA_CLR → monostable clear → rail switch OFF (µs–ms); contactor release separate (E4) | measure in V-4 |

## 4. Status
Candidate schematic for the single-PCB study may be drawn after this analysis; **not** merged into Standard. Open: 3V3 tolerance source, clamp part choice and its leakage effect on the 1 k/1 nF filter, common-cause disposition.

## 5. Reviewer disposition (PO Governance / ECO-GSENSE-NEG, on 645c216)
Governance rules acknowledged. ECO-GSENSE-NEG **ACCEPT as engineering candidate, not schematic freeze**; the reviewer recalculated the trip independently: nominal −0.402 V, worst case −0.441…−0.365 V.
Open actions:
- **P0 INB−/INA+ negative input:** series R alone is not sufficient. Compare a guaranteed Schottky clamp (Vf, leakage, temperature, fault current) against a dual-input level shift. Both inputs must stay within the 0–6.5 V operating range for every detection-coverage claim. The −0.3 V absolute maximum is not an operating range.
- Verify the trip threshold and shutdown timing against the CPU-to-safety-logic VIH/VIL, the GPIO limits and the ground-offset fault scenarios. Do not assume detection at ±0.4 V always comes before undefined logic.
- **SP-06c:** split into global 3V3 loss, U8 VDD loss, U8 GND open, OUTA/OUTB Hi-Z (TI: below POR both outputs may be Hi-Z), and comparator failure while keep-alive still runs. Firmware plausibility alone cannot close it.
- 3V3: keep the ±1.5 % assumption (TPS7B86 ±0.85 % datasheet) until ripple, transients, layout and PG_3V3 brownout behaviour are included.
- SP-06b and SP-06c stay OPEN for Standard and Lite until each schematic freeze.

## 6. P0 input protection: Schottky clamp (A) vs level shift on both inputs (B)
Calculator: `eco_gsense_inputprot_calc.py` → `.out`. Criterion (reviewer): for every offset inside the claimed detection range, **both** TPS3700 inputs stay inside the 0–6.5 V recommended range.

**(A) Schottky clamp (GND → INB−/INA+) + series R: does not meet the criterion.**
- A clamp limits the input at −Vf; it never holds the input ≥ 0 V. Between 0 V and the trip point the input would still be outside the operating range.
- Small-signal Schottky Vf at 0.1–1 mA is about 0.2–0.35 V at 25 °C (BAT54-class datasheet values) [VERIFY on the chosen part], and Vf rises when cold. So even the −0.3 V absolute maximum cannot be guaranteed over −40 °C.
- Leakage of tens of µA at hot temperature (rising with temperature) [VERIFY] would load the 1 k/1 nF node.
- Keep (A) only as a **secondary** abs-max guard for faults beyond the claimed range, not as the means of coverage.

**(B) Level shift on both inputs: meets the criterion over −0.87 … +3.3 V.**
- **INB−:** a three-resistor network replaces R30 1 k: +3V3 —Rt— INB− —Rg— GSENSE, INB− —Rd— U8 GND, giving V_INB = c + k·Vg.
- **INA+:** keeps 100k / 27.4k.

| Option B network (Rt / Rg / Rd) | INB− at Vg = 0 / gain | positive trip (worst case) | negative trip (worst case) | input range | GSENSE open, INB− margin (R29 1 M) | same (R29 100k) |
|---|---|---|---|---|---|---|
| **B1: 36.5k / 10.0k / 5.11k (proposed)** | 0.280 V / 0.310 | +0.345 … +0.431 V | −0.441 … −0.365 V | both ≥ 0 V down to −0.87 V | +87 mV | +167 mV |
| B2: 33.2k / 10.0k / 4.53k | 0.283 V / 0.285 | +0.362 … +0.457 V | −0.441 … −0.365 V | INB− to −0.96 V, INA+ to −0.87 V | +68 mV | +140 mV |

**Trade-offs and findings**
- The positive trip window widens from +0.396…0.404 V (direct input today) to +0.345…0.431 V. The cause is the bias, which depends on the 3V3 tolerance. The reviewer must accept this window, or ask for 0.1 % resistors or a reference-derived bias.
- **GSENSE open:** with the network, the open node no longer rises to +3V3; it sits at about 0.7 V. INB− still trips, with only +87 mV worst-case margin at R29 = 1 M. Proposal: **R29 → 100k** (+167 mV margin) [candidate change].
- **Filter:** Rg 10 k with the existing 1 nF gives τ ≈ 3 µs (network Thevenin ≈ 3.1 k at INB−), about the same speed as today.
- Above −0.87 V both inputs are valid, so OUTA/OUTB behaviour is guaranteed. Below −0.87 V, coverage relies on the latched state if the trip already happened, plus guard (A) for abs max.
- A step fault straight to below −0.87 V is a residual risk → V-3 test, and disposition with SP-06b.
- Proposed: **(B1) + R29 100k + (A) as secondary guard**, single-PCB candidate only. Standard is not modified; SP-06b stays OPEN.

## 7. Reviewer disposition on f747b8a
- **Accepted for the single-PCB candidate schematic:** B1 (36.5k/10k/5.11k) + R29 100k + clamp as a secondary guard. 1 % resistors kept for now; with 0.1 % the trips would be +0.360…+0.416 V and −0.426…−0.379 V.
- **Correction to §6:** "coverage −0.87 V" is **withdrawn as a guaranteed claim**. At the worst corner the input margin there is only about 1 mV.
- **Open:** derive a conservative guaranteed envelope that includes clamp leakage, TPS3700 input leakage, PCB leakage and contamination, resistor TCR and temperature drift, transients and source impedance. Also compare the trip points with the VIH/VIL of the real downstream logic (e.g. SN74LVC1G08: VIH min 2 V, VIL max 0.8 V at VCC 3–3.6 V).
- SP-06b and SP-06c remain OPEN; Standard baseline unchanged.
