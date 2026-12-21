# R8-SCH-C6-A4 — FMEA and single-fault analysis (delta on A3 FMEA)

**Scope.** This document covers the circuits that changed in A4:
- ECO-1 SFL;
- CPU_PRESENT;
- ECO-4 rev B;
- the IN_ANY OR tree;
- rail switch B;
- the B2B connector;
- the variant DNP set;
- MODEL_ID.

All other rows of `R8_SCH_A3_FMEA.md` still apply unchanged. That includes the rows for ECO-3/5/9, which were not incorporated.

**Safe state.** All coil outputs OFF and RoomBus power OFF. Losing a function is acceptable; an unintended ON is not.

**Column "Detect" (how the fault is detected):**
- HW = hardware latches or inhibits by itself.
- RB = firmware sees it on a readback.
- — = latent.

Rows marked **[REVIEW]** need focused review. Nothing here is closed by CAD alone.

## 1. ECO-1 System Fault Latch and power-OK logic

| ID | Element / fault | Effect | Safe? | Detect | Note |
|---|---|---|---|---|---|
| S-01 | SFL `~PRE` pin open | LVC input floats; it may read LOW, and PRE=CLR=LOW gives Q=H, so the latch would set | **NO** | — | Pin is tied by a short trace to the +3V3 plane. Solder-open is the only mechanism. **[REVIEW]**: add a second check (KA_CLR still needs SFL_OK·PWR_OK·KILL_N; Q=1 without arming still needs KA_ARM pulses from firmware). Residual risk: latent latch-bypass, not an output ON by itself. |
| S-02 | SFL CLK stuck HIGH or LOW | No re-arm possible | yes | RB (SFL_OK at TCA #1 P17) | Loss of function |
| S-03 | D stuck HIGH (1G08 output) | An edge arms even with a fault present; the next CLR still clears Q when the fault persists after blanking | partly | HW (CLR) | Latent failure of the D check. CLR path remains → **two faults** needed for an output with a fault to stay ON |
| S-04 | CLR_N stuck HIGH | SFL never clears → driver faults do not latch the system | **NO (latent)** | — | Driver THER=HIGH latch-off still stops the faulted channel. Firmware periodic test: inject? **[REVIEW: proof-test method]** |
| S-05 | PWR_OK stuck HIGH (1G11 output) | UV / CPU_PRESENT no longer inhibit through the logic | latent | — | PG_24V also drives TPS26600 SHDN directly. Outputs still need KA pulses. Firmware reads PWR_OK on TCA #2 P06 → detectable when PG is known low **[REVIEW]** |
| S-06 | PWR_OK stuck LOW | Everything inhibited | yes | RB | — |
| S-07 | FLT_REL Schmitt chain stuck | Either no edge (safe) or no edge (stuck H) | yes | RB | — |
| S-08 | Blanking RC: C short | KA_DLY_N HIGH permanently (mask) → driver faults never trip the SFL | **latent** | — | Same as S-04 for the trip function. **[REVIEW]** firmware cross-check: TPS4H160 FAULT visible as OUT_FAULT_N on GPIO pin 38 directly |
| S-09 | Blanking RC: R open | KA_DLY_N stays HIGH after KA_EN1 rises (C has no charge path) → same as S-08 | latent | — | Same as S-08 |

## 2. CPU_PRESENT and B2B

Pin map (2×20): CPU_PRES1 at pin 1 and CPU_PRES2 at pin 39. Their same-row and opposite-row neighbours are GND (2, 3, 37, 40). +3V3 is on 30, 32 and 34.

| ID | Fault | Effect | Safe? | Note |
|---|---|---|---|---|
| B2B-01 | PCB B absent or header unplugged | PRES1/2 pulled LOW → PWR_OK LOW → CLR, KA_CLR → OFF | yes | All PCB B→A safety lines have defaults: OUTx_CMD 100k↓, KA_ARM 100k↓, KA_KILL_N 100k↓ (killed), FLT_REL 100k↓ |
| B2B-02 | Partial mating (one end lifted) | One PRES pin LOW → CPU_PRESENT LOW | yes | Opposite ends: a tilted header loses one PRES first |
| B2B-03 | PRES1 shorted to the adjacent pin | Neighbours are GND → LOW | yes | Diagonal pin 4 = GND |
| B2B-04 | PRES2 diagonal short to pin 38 (IR_RX, 100k pull-up on B) | PRES2 HIGH only if PCB B is powered and present → PRES1 is also HIGH | n/a | Needs PCB B present anyway |
| B2B-05 | Ground loss PCB A↔B (all 10 GND pins) | PCB B floats on +3V3; logic HIGH levels uncertain. PRES ties go to +3V3 and so still read HIGH → **CPU_PRESENT stays HIGH** | **[REVIEW]** | Outputs still need valid KA_ARM pulses through the floating ground. The monostable trigger needs a real edge. Probability is low (10 pins). **Proposed A5 hardening:** drive PRES from a PCB B GND-referenced source? → reviewer to decide |
| B2B-06 | +3V3 pins open (all 3) | PCB B unpowered → GPIOs ≈ 0, pull-downs → safe | yes | Backfeed from PCB B into A: none (PCB B has no supply; USB VBUS not connected to +3V3) |
| B2B-07 | KA_ARM (5) ↔ KA_KILL_N (7) short | While KA_ARM is HIGH, KILL_N is HIGH (not killed); while LOW, killed. Pulsing → KA_CLR toggles with ARM → monostables are cleared on every LOW phase → outputs OFF | yes (by logic) | **[REVIEW]** confirm 1G123 clear vs trigger ordering. Residual noted in `a4_common.py` |
| B2B-08 | OUTx_CMD ↔ OUTy_CMD short | Two channels follow the same command (functional fault) | functional | RB detects the mismatch; still gated by KA_EN1 |
| B2B-09 | OUT5/6_CMD on SVC-100 | Lines exist; driver absent | yes | See V-01 |

## 3. ECO-4 rev B (RoomBus SHDN)

| ID | Fault | SHDN | Effect |
|---|---|---|---|
| E4-01 | Rs (12k) open | ≈ 0.13 V | OFF (safe) |
| E4-02 | Rs short | = PG node | Correct function |
| E4-03 | One of 3×39k open | ON ≥ 1.164 V (all present) / OFF worst 0.483 V | Covered (`eco4b_shdn_out.txt`). **17 mV margin [REVIEW]** |
| E4-04 | Rpd short | 0 V | OFF (safe) |
| E4-05 | PG_24V stuck HIGH (TPS3808 open drain stuck off) | ON at undervoltage | **latent**. Same as A3; PG_24V also enters PWR_OK. The RB_PWR_FLT readback is now on TCA #2 P11 (was a test point only) |
| E4-06 | TPS26600 internal FET short | RoomBus ON regardless | Not handled by SHDN. RB_PWR_FLT and 24V_RB readback via the RoomBus power-good bit; firmware stops RoomBus traffic **[REVIEW]** |

## 4. IN_ANY digital OR (ECO-2)

IN_ANY is diagnostic only: a readback that any AND output is HIGH.
- Stuck LOW → firmware misses an "any output ON" indication. The per-channel readbacks remain → detectable.
- Stuck HIGH → firmware flags a mismatch.

It does not drive any output, so there is no safety effect.

## 5. Rail switch B (SVC-200)

These rows are identical to the rail switch A rows in A3 (Q2 rows), with readback RAIL_RB_X.

The A3 open-gate and short-gate rows apply. A gate pull-up open means the gate is defined only by Cgs 1 µF and leakage → it may drift ON → latent, because the driver IN is still AND-gated. **[REVIEW, V-2]**

## 6. Variants (common platform)

| ID | Item | Argument | Status |
|---|---|---|---|
| V-01 | SVC-100 cannot switch OUT5/6 by software | TPS4H160 #2, 2G08 AND gate, rail switch B MOSFET and J_OUT56 are not fitted. No copper path from OUT5/6_CMD to any output. | by construction |
| V-02 | Wrong-variant assembly (SVC-200 parts on a SVC-100 label) | MODEL_ID straps follow the assembly. The firmware variant must match MODEL_ID **and** probe TCA #2 RAIL_RB_X / OUT5/6_RB. Mismatch → refuse to arm (FW-A4-4) | FW + production test |
| V-03 | SVC-200 firmware on SVC-100 hardware | MODEL_ID reads SVC-100 → firmware refuses OUT5/6. Even if it did not, no driver is fitted (V-01) | yes |
| V-04 | Partially populated board (driver #2 fitted, rail B not) | OUT5/6 would have no supply → no output; readback RAIL_RB_X = 0 → mismatch flagged | yes |
| V-05 | MODEL_ID strap missing (both resistors DNP) | TCA input floats. TCA9555 internal I/O pull-ups [VERIFY SCPS200E] → reads HIGH/HIGH, an invalid code → firmware refuses to arm | yes (invalid code) |
| V-06 | DNP AND_OUT5/6 pull-downs | Not allowed; they are fitted on both variants (no Variant field) | BOM rule |

## 7. Open safety items carried from A4

S-01, S-04, S-05, S-08/09 (latent single faults of the SFL path: proof-test method), B2B-05, B2B-07, E4-03 margin, E4-06, rail switch B gate.
