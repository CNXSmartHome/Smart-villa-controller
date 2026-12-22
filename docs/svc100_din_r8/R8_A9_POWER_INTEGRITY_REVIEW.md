# RD-A9-03 — Power integrity (C9/C7, buck L, 3V3 load) rev 3

Baseline 2217b3e. Status: **OPEN — ECO candidate only, baseline unchanged.** Evidence: `calc/c9_c7_power_review_a9.py` → `.out`.

## Sources (read 2026-12-22)
- **TPS7B86-Q1 SBVS362E** (Rev E, revised October 2026, ti.com). Only listed change from Rev D: EN pin ratings. Used values: COUT 2.2–220 µF (1 µF effective min), ESR 1 mΩ–2 Ω, ICL 540–780 mA, KVU dropout ≤ 575 mV at 500 mA, RθJA 29.7 °C/W, UVLO, load step −10 % (0→500 mA, 10 µF), EN ROC 0…VIN+1 V. KVU pinout unchanged (1 IN, 2 EN, 3 GND, 4 FB/NC, 5 OUT; no PG on KVU). This corrects the A8 statement that Rev E could not be found.
- **LMR51610 SLUSEY1B Table 8-1** (IOUT 1 A, ceramic): 400 kHz, 5 V → **L 33 µH, COUT 22 µF/25 V**.

## Reviewer frame (review of 2217b3e)
- Design frame for C_3V3: **200 µF** (conservative; SBVS362E ROC 220 µF, application range 2.2–200 µF) until analysis/test say otherwise.
- Reviewer ranking: 120/10 primary study, 100/10 backup, 150/10 not chosen, 220 µF rejected; C7 must not go to 10 µF on the LDO/5:1 rule alone (LMR51610 Table 8-1).
- Codex may sequence RS-485 transmits to lower the peak, but firmware is **not** accepted as the only protection against exceeding the LDO rating.

## Findings

| # | Item | Result | Status |
|---|---|---|---|
| 1 | L1 22 µH vs Table 8-1 33 µH for 5 V | A8 uses the 3.3 V table value | **deviation** |
| 2 | C7 10 µF/16 V (reviewer candidates 120/10, 100/10) vs Table 8-1 22 µF/25 V | outside the vendor's typical set; no loop data | stability **OPEN** |
| 3 | Inductor saturation at the current limit | peak 2.04–2.09 A (limit max 1.95 A + 100 ns delay [ASSUMPTION]) vs FNR6045S220MT Isat 2.0 A | **risk**; ECO needs Isat ≥ 2.34 A over temperature |
| 4 | COUT window (SBVS362E; 200 µF design frame) | 120/10: 104–155 µF, 100/10: 88–131 µF, 150/22: 128–191 µF → all ≤ 200 µF | window met |
| 5 | Charge-sharing rule C_3V3 ≥ 5 × C_5V | 120/10 and 100/10 met on both bases; 150/22 met only with DC-bias credit (128 vs 121 µF) | 150/22 **OPEN [VERIFY DC-bias]** |
| 6 | Conflict | Table 8-1 favours 22 µF on 5 V; the A8 rule favours 10 µF | reviewer decision |
| 7 | 3V3 coincident peak | SVC-100 454 mA (46 mA margin); SVC-200 501 mA (> 500 mA ROC, < 540 mA ICL min) | SVC-200 **OPEN** |
| 8 | Load transient | estimate 15–33 mV undershoot for 300–500 mA steps with 100–150 µF; datasheet guarantee −10 % with only 10 µF | estimate only; bench/PSpice **OPEN** |
| 9 | Start-up | C_3V3 charged at ICL min in 0.8–1.2 ms; 5 V side ≤ 780 mA | OK by arithmetic; buck soft-start [VERIFY] |
| 10 | Brownout | 3V3 in regulation down to +5V = 3.88 V; TLV803S resets before LDO UVLO | consistent; EN threshold [VERIFY] |
| 11 | Rev E EN change | U2 EN tied to IN → inside ROC | no change |
| 12 | OVP | crowbar energy 0.73–1.10 mJ into AO3400A | pulse SOA [VERIFY] (A8 item, unchanged) |

## ECO-PI-1 candidate (not applied)

| Ref | A8 | Candidate |
|---|---|---|
| L1 | FNR6045S220MT 22 µH, Isat 2.0 A | 33 µH, Isat ≥ 2.34 A at −40…105 °C, shielded; part and footprint OPEN |
| C7 | 22 µF 16 V X7R | 22 µF **25 V** X7R 1206/1210 |
| C9 | 220 µF polymer, UNASSIGNED | 150 µF polymer ≥ 10 V, ESR ≤ 40 mΩ; part OPEN (A8 candidate C1517637 is 120 µF) |
| U2, U1 | unchanged | unchanged (safety-critical) |

**Fallback:** 120 µF + 10 µF (the reviewer's candidate), only with a dedicated LMR51610 loop check (L, 10 µF), because it leaves Table 8-1.

## Closure needed for 3V3 on SVC-200 (one of)
- (a) a measured ESP32-S3 + bus current profile showing < 500 mA;
- (b) a Codex rule (at most 2 buses transmitting at once on SVC-200, or a capped Wi-Fi TX power) — only **together with** (a) or (c), never as the sole protection; firmware is Codex's, not changed here;
- (c) accept the C9 holdup argument with a bench check.

Nothing is changed in `svc_pwr`; C9 stays on OPEN_REFS.
