# R8 A5 — DFT and proof-test design (passive engineering only)

**Authorization.** The reviewer authorized passive engineering and DFT design. **No energizing and no fault injection are authorized.** This document defines test points, observable signals and acceptance criteria for later approval. Nothing here has been executed.

**Observability already in the A5 schematic**
- **Test points on PCB A:** KA_EN1, KA_EN2, SFL_OK, KA_CLR, PWR_OK, CPU_PRESENT, SFL_CLK, 24V_OUT_SW, KA_ARM, KA_TRG_B, RAIL_OK, TRIP_OK, KA_DLY_N, RB_SHDN, RB_UVLO, plus the A4 power test points.
- **TCA #1 (A3 map):** SFL_OK, KA_EN1/2, PG_24V, readbacks.
- **TCA #2:** OUT5/6_RB, RAIL_RB_X, MODEL_ID, CPU_PRESENT, PWR_OK, PG_3V3, KA_CLR, RB_PWR_FLT, RAIL_OK_A, RAIL_OK_B.

## Proof tests

"Production" = at end-of-line with the PCB powered from a current-limited bench supply, once energizing is approved. "Field" = a periodic self-test run by firmware.

| PT | Latent fault covered | Stimulus | Observable / acceptance criterion | When |
|---|---|---|---|---|
| PT-01 | S-01 SFL ~PRE open | Optical/AOI inspection of the PRE pin joint. Electrical: CLR asserted (CPU_PRESENT forced absent by lifting PRES1 via test jig) → SFL_OK must be 0. With PRE floating LOW, Q = Q̄ = H would show SFL_OK = 1 while CLR is active. | SFL_OK = 0 whenever CLR_N = 0 | Production |
| PT-02 | S-04 CLR_N stuck HIGH | Jig pulls TRIP_OK low via a test point (series resistor, no supply fault) | SFL_OK goes 0 within 1 µs; KA_CLR goes 0 | Production |
| PT-02b | ECO-3R stuck-HIGH FAULT (if 3R is adopted) | Open-load diagnostic with outputs OFF **[VERIFY TPS4H160]** | FLT_Lk reads 0 while the open-load condition exists | Production + field (if feasible) |
| PT-03 | S-05 PWR_OK stuck HIGH; D-02 single PRES short | Jig opens PRES1 only, then PRES2 only | Each: CPU_PRESENT = 0, PWR_OK = 0 (TCA #2 P05/P06), SFL_OK cleared | Production |
| PT-04 | S-08/09 blanking RC | Scope KA_DLY_N vs KA_EN1·KA_EN2 at arm | KA_DLY_N falls between t_blank,min and t_blank,max (computed after OPEN-T1); rises < 50 µs after KA drop (fast diode) | Production (sample) |
| PT-05 | D-05 rail supervisor stuck OK | Bench supply ramp of 24 V below 17.4 V **with outputs disabled**, so rail A follows 24V_RAIL only if Q2 is ON. Alternative: a jig divider override on RAILA_SNS via a test point. | RAIL_OK_A → 0 at 17.39–18.26 V equivalent | Production |
| PT-06 | V-07 rail B supervisor missing (SVC-200) | Same as PT-05 for rail B; MODEL_ID read | RAIL_OK_B toggles; on SVC-100 it stays 1 and MODEL_ID = SVC-100 | Production |
| PT-07 | D-01 KA_ARM↔KILL_N short off-connector; D-04 CMD↔CMD short | Firmware drives the lines in complementary patterns (ARM high + KILL low; CMDx high + CMDy low, one pair at a time, outputs disarmed). TCA / GPIO input readback of each line (ESP32 GPIO input register while driving). | Each driven line reads its own level. Any pair that reads equal is a short → refuse to arm. | Production + boot self-test (outputs disarmed: no actuation) |
| PT-08 | ECO-4C divider faults | Bench supply sweep of 24 V | RB_PWR_FLT / 24V_RB on at 18.61–20.60 V rising, off at 17.10–18.92 V falling | Production |
| PT-09 | Monostable K factor (V-3) | Scope tW at KA_EN1/2 | Within computed tW range | Production (sample) |
| PT-10 | Variant DNP correctness | AOI against the variant BOM plus MODEL_ID read | Matches order | Production |

## Bench validation (future, needs separate approval)

The B-series stays as in A3/A4 (B-3…B-12). A5 adds:
- **B-13:** ns-level SFL race tests T4 (scope with ≥ 1 GHz bandwidth, edges injected by a pulse generator through test points).
- **B-14:** rail-dip test for D-05 (programmable supply dips of 10 µs, 20 µs, 100 µs and 1 ms; depths 20 V, 17 V, 12 V).
- **B-15:** contactor drop-out characterisation (CHINT NCH8) for R-D05-1.

## Residual latent faults not covered by any proof test

- Shorts inside the ESP32 module between command GPIOs (PT-07 detects them only if the short is a hard short).
- Intermittent faults between tests.
- TPS3808 SENSE comparator drift: PT-05 measures only at production.

These residuals are presented for reviewer acceptance; none is claimed closed.
