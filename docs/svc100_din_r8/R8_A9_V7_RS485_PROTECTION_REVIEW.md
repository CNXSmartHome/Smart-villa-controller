# RD-A9-02 — RS-485 protection (V-7) rev 3

Baseline 2217b3e. Status: **OPEN — engineering candidate only.** Neither series option is qualified. No PASS is claimed. Nothing here was measured; all figures are arithmetic on datasheet/listing ratings.

Evidence: `calc/v7_fault_matrix_a9.py` → `calc/v7_fault_matrix_a9.out`; candidate schematic `hardware/kicad/r8_claude/candidates/a9_v7/svc_v7_candidate.kicad_sch` (generator `gen/a9_v7_candidate.py`). The candidate is not linked to `svc_pwr`/`svc_cpu` or to any PCB; the accepted A8 schematic is unchanged.

## 1. Model corrections (rev 2 → rev 3)

| Rev 2 defect | Rev 3 |
|---|---|
| Reverse polarity folded into \|V\| (reverse faults looked identical to forward ones) | Source voltage is signed; BIAS_A current is (3.3 − V_A)/R, so −28.8 V on A gives 57 mA from +3V3, not 45 mA into it |
| Series element compared with the network *total* current | DC nodal solve per DIP state; each series element sees its own leg current (A leg and B/return leg separately) |
| Other leg assumed open only | Both cases: other leg open, and other leg tied to the source return (GND) |
| 57 V faults counted as sub-trip overloads | \|leg V\| > 33.3 V (SMAJ30CA VBR min) is TVS conduction → handled as coordination (§4), not as sub-trip |

Corrected A8 baseline result (16 faults × 16 DIP states, 0805 0.125 W): sub-trip overloads in **100** cases with no series element, **68** with PTC 50 mA or TBU 200 mA, **92** with PTC 100 mA. Worst resistor 6.9 W (120R across 28.8 V). The rev 2 conclusion stands and is stronger: a series element alone cannot close V-7.

## 2. Candidate network (A9-V7-CAND-1), per bus RB / FA / FB

```
PCB A line side                         | B2B |  PCB B bus side
J leg A_T -- S_A --+-- RB_A ------------+-----+--+-- THVD2410 A        DIP pos1: A -- 120R -- 100nF/100V -- B   (AC term)
                   SMAJ30CA to GND               |                     DIP pos2: A -- 604R -- 100nF/100V -- B   (AC term)
J leg B_T -- S_B --+-- RB_B ------------+-----+--+-- THVD2410 B        DIP pos3/4: bias resistors DNP by default
```

| Element | A8 | Candidate | Why |
|---|---|---|---|
| Series element on RB | none | S_A, S_B | RB terminal carries +24 V next to A/B (J5) – the most likely miswire |
| Series element FA/FB | F3/F4/F6/F7 TBD | S_A, S_B, option A or B | unchanged position, still OPEN |
| Termination | DC 120R / 604R | AC: R + 100 nF 100 V X7R | no DC path → no sub-trip dissipation at any DIP state |
| Bias | 560R to +3V3/GND, 0805 | DNP by default | THVD2410 has open/short/idle-bus failsafe (SLLSF20B §8.3.5) for its own receiver; removes +3V3 back-feed |
| TVS | SMAJ30CA | SMAJ30CA (kept) | coordination depends on option (§4) |

Candidate result: **0/256** sub-trip overloads for all four series choices, at every signed fault, both return cases (`v7_fault_matrix_a9.out`). The weak-bias option (4.7k 2512 1 W) also gives 0/256; its worst case is 0.77 W at −57 V on A, which is 77 % of the rating.

## 3. Bias DNP / OFF — consequences that need a decision

- RB default DIP is "1,3,4 ON" at the RCU end. With bias DNP, positions 3/4 do nothing. This is safe only if **every node on the RoomBus has a failsafe receiver**. That is a system decision → **PO / Codex**, OPEN.
- Third-party Modbus devices on FA/FB without receiver failsafe would need bias. The weak 4.7k option gives only about 21 mV idle across 60 Ω, which is useless for a ±200 mV receiver. A real bias for such devices has to come from a protected external bias module, outside this board. OPEN.
- Unpowered fault: in A8, BIAS_A back-feeds a dead +3V3 rail with up to about 50 mA from a positive leg fault. The candidate has no path. The 4.7k option has up to 11 mA → needs a documented +3V3 minimum load. OPEN.

## 4. TVS coordination at 57 V (48 V miswire) — the remaining hard case

| Option | What happens | Status |
|---|---|---|
| A: TBU 200 mA (TBU-CA065-200 class, C913221 / C720642, consign only) | TVS conducts, TBU blocks in about 1 µs, TVS energy about 0.0002 J. Leg then about 0 V, TBU leakage < 1 mA. Auto-resets after the fault is removed. | Best coordination. OPEN: exact part, 650 V impulse rating vs required surge level, a GDT upstream if line surge > TBU rating, consignment |
| B: 60 V PTC 50 mA (C20797 / C181348 / C194141) + SMAJ30CA | TVS current about 5.6 A until the PTC trips; 0.4–2.1 J for 2–10 ms vs about 0.58 J → **exceeded** in the slow case. When tripped, about 27 mA is held into the TVS → about 0.9 W steady in SMAJ30CA [VERIFY P(AV)] | Not acceptable as is |
| B1: PTC + SMAJ58CA (VBR 64.4 V min) | No conduction at 57 V. But VC 93.6 V at Ipp > THVD2410 ±70 V absolute maximum during surge | Trades V-7 for surge margin; not acceptable without a surge study |
| B2: PTC + SMBJ30CA / SMCJ30CA | More energy margin; needs the PTC time-to-trip at 4–6 A and the tripped-state hand-off | OPEN |
| PTC 50 mA hold, any variant | Normal driver current 28–61 mA → self-heating / trip on long frames | **Conflict** — needs ≥ 100 mA hold |

Per the reviewer, the 400 W rating holds only for its test waveform. 0.58 J (10/1000 µs) is used here as a reference point, not a universal limit. The real check uses the maker's peak-pulse-power vs pulse-width curve at the actual time-to-trip, together with the real source impedance; both are **OPEN**.

A 50 V DIP does **not** cover 57 V (reviewer: **Reject** as a 57 V solution): with option B the leg sits at about 33–37 V while the PTC is tripped, so the DIP needs a ≥ 50 V non-switching rating, and 57 V itself is never applied to the DIP only because the TVS clamps. With option A the leg is about 0 V.

## 5. DIP contact, SI, thermal, recovery

- DIP DC current: 0 A at every fault (candidate). Charging pulse at fault onset: 0.24 A / 0.48 A peak, τ = 12 µs.
- SI: AC termination is resistive above 13 kHz. Idle is set by the THVD2410 failsafe (VTH_FSH ±40 mV). Received |Vod|: PTC cold about 1.18 V, PTC after trip (R1max 50 Ω) about 0.32 V (**marginal**), TBU 12 Ω about 0.79 V. A bench check at the Codex baud rates is OPEN.
- Thermal: option A dissipation is negligible when blocked. Option B puts about 0.9 W steady into a TVS near the THVD2410 → hot spot; needs a copper and placement decision (RD-A9-05 keeps the zone free).
- Recovery: TBU auto-reset, no drift. PTC: seconds to reset, R1max drift up to 50 Ω for about 1 h → degraded SI after a trip.

## 6. What this round does NOT do
- The accepted A8 schematic and the PCBs are unchanged; the candidate is a separate file.
- No part is selected; F3/F4/F6/F7 stay `TBD (V-7 open)`; R14–R25 stay on OPEN_REFS.
- No physical test or fault injection.

## 7. Reviewer decisions requested
1. Accept the network direction (AC termination + bias DNP by default) for focused review.
2. Series element per leg on RB, FA and FB (6 per SVC-200, 4 per SVC-100): option A (TBU) as primary for the 57 V case? Or keep B as primary with B2?
3. RoomBus bias policy (failsafe-only nodes) — PO / Codex.
4. Surge level requirement (IEC 61000-4-5 level) for RB/FA/FB, needed to size TBU vs GDT.
