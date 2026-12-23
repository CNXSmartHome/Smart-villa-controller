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
