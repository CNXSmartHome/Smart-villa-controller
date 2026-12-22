# RD-A13-02 — ECO-PWR-1 candidate schematic and worst-case power

Status: **candidate (ECO-PWR-1 Proposed), not merged**. Gates are unchanged. Evidence:
- `calc/power_a13.py` → `.out`
- `gen/a13_pwr1_candidate.py`
- `candidates/a13_pwr1/` (KiCad 10 ERC on the Mac: **0 errors / 0 warnings**; check_netlist 399 comps / 246 nets, 0/0; `reports/PARITY_VS_A11.md`)

## Topology
```
24V_BUCK ─F2(0.5 A)─ LMR51610 ─L1─ +5V_BUCK ─┬─ C7 22 µF 50 V 2220 (C784103 PSA)
                                              ├─ D38 SMBJ6.0A-Q (Bourns C1518355): HS short → clamp ≈ 8–10 V → F2 clears
                                              └─ U49 TPS26624 (OVP 5.74–5.98 V, UVLO 4.4–4.6 V, ILIM 0.84–0.93 A latch-off)
                                                   └─ +5V_LDO ─ C8 2.2 µF 50 V 1206 (C50254 Samsung) ─ U2 LT3086EFE (C670380 ADI)
                                                        RSET 57.6 k → 3.28 V; RMON 1.13 k + RC 1 k/10 nF → ILIM 0.68–0.74 A;
                                                        RPWRGD 51.1 k → 90 %, PWRGD → PG_3V3 (wired-AND); CSET 22 nF → 6.1 ms
+3V3: C9a + C9b 2 × 150 µF Panasonic SP-Cap EEFCX0J151YR (C178635) + existing MLCC; TLV431/Q2 clamp, TPS3700 latch, Q3 crowbar unchanged
```

## Parity vs the A11 baseline netlist
- Added: U49, D38, R147–R156, C87–C90, TP37–TP39.
- Value changes: C7, C8, C9, U2.
- Pin changes: only C8 (moves to +5V_LDO) and U2 (new LT3086 pinout).
- No other part is touched.

## Reviewer findings PWR-01 to PWR-04
- **PWR-01 (charge sharing):**
  - Worst-case ratio 7.05 (V5 5.25 V, V3 3.366 V); our RSET gives 6.49.
  - C5 max effective is 28.0 µF, so C3 must be ≥ 197 µF.
  - **2 × 150 µF gives C3 min 245 µF, so V3 after sharing is 3.559 V (41 mV margin).** One 220 µF part fails (3.614 V).
  - Buck energy afterwards: the eFuse limits the feed to ≤ 0.93 A, so the rail takes about 17 µs to reach 3.6 V. The clamp must respond within that time [VERIFY]. ESR/ESL can only slow the transfer.
- **PWR-02 (buck high-side short):**
  - The SMBJ6.0A-Q on +5V_BUCK turns a high-side short into ≈ 30 A through F2, so F2 clears. This cuts the source independently of the failed buck and of BUCK_EN.
  - C7, C8, LDO IN and FB stay ≤ 10.3 V; FB ≤ 1.65 V, below its 5.5 V abs max.
  - The TPS26624 OVP disconnects the LDO in addition.
- **PWR-03 (TPS26624 RON 478–800 mΩ):** 0.24–0.41 V drop at 0.506 A and 0.12–0.20 W, leaving ≥ 1.17 V headroom for the LT3086.
- **PWR-04 (LT3086):**
  - Current limit uses the datasheet RC (1 k + 10 nF, required below 1 A). The order of current limits is LDO 0.74 A < eFuse 0.84 A < buck 1 A.
  - Cout: ≥ 10 µF ceramic with ESR < 0.1 Ω is present (C10). No maximum is stated by ADI.

## Open [VERIFY]
- LT3086 CDC pin when unused (left open in the candidate). ADI guidance is needed: tie to GND or leave open.
- TPS26624 SHDN pull-up to +5V_BUCK.
- SMBJ6.0A-Q leakage at 5.25 V.
- F2 466-series I²t; clamp response.
- EEFCX 7343 land pattern vs the Kemet-V footprint.
- LT3086 exposed-pad size vs the FE16 drawing.

## Sourcing (JLC DB)
| Part | Stock | EVT5 |
|---|---|---|
| LT3086EFE#TRPBF | 26 pcs | covers EVT5; R100 needs an RFQ |
| TPS26624DRCR | 122 pcs | OK |
| SMBJ6.0A-Q | 110 pcs | OK |
| EEFCX0J151YR | 3,447 pcs | OK |

IR-AVL-01: these become safety-critical parts. Their AVL rows are added only when ECO-PWR-1 is Approved.
