# R8 Schematic A3 — Engineering Change Proposals for focused review

| | |
|---|---|
| Base | R8-SCH-C6-A3 schematic, commit `5734e52` (ERC 0/0, netlist parity 0 errors) |
| Status | **PROPOSED — NOT in the schematic.** Each ECO touches safety-critical topology or protection and needs a focused review decision (ACCEPT / ACCEPT WITH CHANGES / REJECT) before it is entered through the generator. |
| Evidence | `R8_SCH_A3_VERIFICATION.md`, `R8_SCH_A3_FMEA.md`, `calc/a3_calcs.py`, `calc/sfl_timing_a3.py`, timing diagrams `a3/TD*.png` |

Rule kept: "ห้ามแก้ safety-critical topology แบบไม่ได้รับ focused review". Only non-safety items were changed in A3 (J5 footprint, derived-symbol fix).

Net names below are the generator names. "+" = new part, "~" = changed connection, "−" = removed.

---

## ECO-1 — System Fault Latch: edge-triggered release, 24 V UV trips the latch (ER-2) · Core

**Problem (A2):** `SFL_PRE_N = NAND3(FLT_REL_F, OUT_FAULT_N, PG_3V3)` is level-sensitive. (a) If FLT_REL stays HIGH (firmware fault, stuck GPIO), the latch re-arms by itself as soon as a fault clears (`calc/sfl_timing_a3.py` TD-1 A2: SFL_OK = 1 at 200 ms). (b) A 24 V UV dip clears the monostables but not the SFL, so firmware that keeps toggling KA_ARM re-arms the outputs by itself after recovery (TD-2 A2: KA_EN1 = 1 at 230 ms). (c) On an OUT_FAULT_N rising edge the PRE̅ path (1 gate) is faster than the CLR̅ release path (2 gates), so PRE̅ and CLR̅ are both low for one gate delay; SN74LVC1G74 SCES794G §8.4: both low → Q = Q̅ = H, non-stable; the latch then ends SET (released).

**Change:**
| # | Part / net | Connection |
|---|---|---|
| ~ | U_SFL 74LVC1G74 pin 7 PRE̅ | **+3V3** (PRE no longer used) |
| ~ | U_SFL pin 1 CLK | **SFL_CLK** |
| ~ | U_SFL pin 2 D | **SFL_D** |
| ~ | U_SFL pin 6 CLR̅ | **SFL_CLR_N** (unchanged net, new driver below) |
| − | SN74LVC1G10 (PRE̅ NAND3) | removed |
| + | 74LVC1G17DBVR (Schmitt buffer) | A = FLT_REL_F, Y = SFL_CLK. Needed because FLT_REL_F is an RC node (τ 1 ms) and the LVC1G74 CLK input allows Δt/Δv ≤ 10 ns/V (SCES794G §6.3). **[LCSC code to be selected — not found in the JLC DB search; alternative: 2 × 74LVC1G14 in series, C434069]** |
| + | SN74LVC1G11DBVR (AND3) "D gate" | A = OUT_FAULT_N, B = PG_3V3, C = PG_24V, Y = SFL_D |
| ~ | 74LVC1G08 "CLR gate" → SN74LVC1G11DBVR (AND3) | A = TRIP_OK, B = PG_3V3, C = **PG_24V**, Y = SFL_CLR_N |

**Resulting behaviour (proof):**
- Q can go to 1 **only** on a rising edge of SFL_CLK while CLR̅ is high and D = 1 (OUT_FAULT_N, PG_3V3 and PG_24V all good). A held-high FLT_REL gives no edge → no re-arm (TD-1 ECO-1: SFL_OK stays 0).
- Any 24 V UV (PG_24V low) clears the latch → after recovery firmware must give a new release edge (TD-2 ECO-1: KA_EN1 stays 0).
- PRE̅ is permanently inactive → the PRE̅/CLR̅ overlap state of SCES794G §8.4 cannot occur.
- Timing: a release edge must arrive ≥ t_su 1.3 ns after D settles and ≥ 1.2 ns after CLR̅ goes inactive (SCES794G §6.6). The 1 ms RC + firmware rule FW-REL-1 (FLT_REL raised ≥ 10 ms after the checks) gives > 10⁵ × margin. If D changes inside the setup/hold window (fault at the same ns), the result is either state; if it resolves to 1 with a fault present, CLR̅ (via TRIP_OK after blanking) clears it again — no hazard beyond the existing 4.7 ms blanking window.
- Power-up: PG_3V3 low → CLR̅ low → tripped (unchanged).

Parts delta: −1 × 1G10, +1 × 1G17 (or 2 × 1G14), 1G08 → 1G11. Cost ≈ +$0.05.

## ECO-2 — IN_ANY diode-OR: 1N4148WS → Schottky (ER-1) · Core + Expansion
A3 calc: with 1N4148WS (V_F ≤ 0.715 V at 1 mA) the HIGH level has **+0.04 V margin at 25 °C and −0.10 V at −40 °C** against TCA9555 V_IH = 0.7·V_CC (SCPS200E §7.3). Change D(IN_ANY) ×4 per board to **BAT54WS** (C168799, 2 898 pcs; alt. BAT54WSQ-7-F C171824) → +0.43 V / +0.33 V margin. LOW margin unchanged (+0.19 V, worst internal pull-up from I_IL = −100 µA). Reverse leakage of 4 Schottky at 60 °C ≈ 4 × 2 µA [VERIFY] × 10 k = 80 mV — acceptable.

## ECO-3 — OUT_FAULT_N defined clamp (ER-3) · Core
A3 calc: single-board fault LOW = 0.49–0.51 V (+0.29 V margin); HIGH margin is +0.23 V only if the total leakage on the net is ≤ 12 µA — **TPS4H160 FAULT off-state leakage is not specified** (SLVSCV8E §6.5). On Expansion loss-of-GND the driver's FAULT pin may rise toward VS (not specified); up to 4.3 mA flows through 4.7 kΩ and today is clamped only by the ESP32 GPIO ESD diode. Proposal: **+ BAT54WS from OUT_FAULT_N (anode) to +3V3 (cathode)** on Core near J_EXP, so the clamp current has a defined path not through the MCU. No change to the wired-AND values. Bench item B-7: measure leakage with both drivers powered and unpowered.

## ECO-4 — TPS26600 SHDN̅ default-OFF without 3V3 (ER-4) · Core
**Finding:** TPS26600 SHDN̅ has an **internal pull-up** (open-circuit V_SHDN 2.0/2.7/3.4 V at 0.1 µA; I_SHDN −10 µA at 0.4 V; SLVSDG2G §7.5). In A2 SHDN̅ = PG_24V, which is pulled up to +3V3 by 10 kΩ. When +3V3 is 0 V but not low-impedance, the node is "3V3 rail + 10 µA × 10 kΩ"; with only the 90 kΩ buck feedback divider as a guaranteed DC path, the node can reach ≈ 1.0 V, i.e. at the turn-on level ("pulled up to at least 1 V", §9.3.5.7). Below V_DD = 0.8 V the TPS3808 output is undefined (SBVS050N §7.4.3). **Default-OFF is therefore not proven in A2.**

**Change:** SHDN̅ is held low by a transistor powered from 24 V; logic must actively release it.
| # | Part | Connection |
|---|---|---|
| ~ | U_EFUSE pin 7 SHDN̅ | **RB_SHDN_N** (no external pull-up; internal 2–3.4 V source) |
| + | Q_SH 2N7002 (C8545, Basic) | D = RB_SHDN_N, S = GND, G = SH_G |
| + | R 100 k | 24V_RAIL → SH_G |
| + | Z BZT52C10S (SOD-323) | cathode SH_G, anode GND (limits V_GS to 10 V) |
| + | Q_EN 2N7002 | D = SH_G, S = GND, G = PG_24V (PG_24V keeps its 10 k pull-up to 3V3; no extra part) |

Truth: 3V3 absent or PG_24V low → Q_EN off → SH_G = 10 V → Q_SH on → SHDN̅ ≈ 0 V (sinks ≫ 10 µA) → eFuse OFF. PG_24V high (3.17–3.37 V ≥ 2N7002 V_GS(th) max 2.5 V [VERIFY CJ 2N7002 sheet]) → Q_EN on → Q_SH off → SHDN̅ released by the internal pull-up → eFuse ON. Failure of Q_SH open → behaves like A2 (eFuse controlled by internal pull-up only — RoomBus ON whenever 24 V is present); failure of Q_EN short → RoomBus OFF (safe).

**Reverse polarity and backfeed (no change needed, by datasheet):** IN never goes negative because Q1 (P-MOS) blocks reverse input; the warning "do not connect RTN to GND" (SLVSDG2G §9.3.5.5, §10.4) applies to negative IN, so RTN = GND is acceptable **only while Q1 stays**. Backfeed from the RoomBus (another supply on 24V_RB): with IN = 0 V and SHDN̅ = 0, OUT leakage is 11 µA typ at V_OUT = 24 V (§7.5); while ON, the reverse comparator blocks at −10 mV. **Open:** OUT pin abs max is −0.3 V to RTN (§7.1); a negative voltage applied to 24V_RB (reverse-wired external supply) is clamped only by SMBJ33A forward drop (≈ 0.8–1 V at amps) → exceeds −0.3 V. Proposal: + SS110 (C85691) from GND (anode) to 24V_RB (cathode), plus the existing SMBJ33A — still > −0.3 V at high current; full protection needs a series element (out of scope, flagged).

## ECO-5 — 3V3 over-voltage rail inhibit (CB-1) · Core + Expansion
Purpose: remove 24 V from the coil drivers **without relying on any logic state, the TVS failing short, or the fuse opening.**
| # | Part | Connection (Core; Expansion identical with _X nets) |
|---|---|---|
| + | Q_OV MMBT3904 (C20526, Basic) | C = RAIL_B, E = GND, B = OV_B |
| + | R 10 k | OV_B → GND |
| + | R 4.7 k | OV_Z → OV_B |
| + | Z BZT52C4V3S (C22610 / C353519) | cathode +3V3, anode OV_Z |

Trip ≈ V_Z (4.0–4.6 V) + V_BE (0.6 V) + 60 µA × 4.7 kΩ ≈ **4.9–5.5 V**; at 3.373 V the zener leakage (≤ 3 µA at 1 V spec; lower below V_Z) gives ≤ 30 mV on OV_B → off. When it trips, RAIL_B is pulled low → rail-switch P-MOS gate released → 24V_OUT_SW → 0 → TPS4H160 VS removed → all outputs off, whatever INx/KA_EN are. Q_OV is powered by the over-voltage itself (works at 24 V on +3V3: zener current (24 − 5.3)/14.7 k ≈ 1.3 mA). Latent failure of Q_OV/Z is detectable only by a production test (DFT-1: force 5.6 V on TP +3V3 with 24 V applied and the rail armed; rail readback must go to 0).

## ECO-6 — Expansion local 24 V UV inhibit with explicit re-arm (P0-4) · Expansion
**Problem:** Expansion 3V3 and commands come from Core. If only the Expansion's own 24 V input is lost and comes back, the TCA6416A still holds the commands and KA_PULSE1/2 keep arriving → outputs resume by themselves (TD-3 A2: EXP_OUT_EN = 1 at 250 ms).
| # | Part | Connection |
|---|---|---|
| + | U_UVX TPS3808G01DBVR | VDD +3V3, SENSE UVX_SENSE, RESET̅ → PG_24V_X, MR̅ +3V3, CT open |
| + | R 499 k 1 % / 10.7 k 1 % (C22857) / 2 M 1 % (C22976) | 24V_RAIL_X → UVX_SENSE → GND; hysteresis PG_24V_X → UVX_SENSE (same values as PWR-2 proposal: fall 17.80–19.38 V, rise 18.64–20.17 V) |
| + | R 10 k | +3V3 → PG_24V_X |
| + | U_ARMX 74LVC1G74 | PRE̅ +3V3, CLR̅ = ARMX_CLR_N, CLK = EXP_REARM, D = PG_24V_X, Q = EXP_ARMED |
| + | 74LVC1G08 | ARMX_CLR_N = PG_24V_X AND EXP_POR_N |
| + | R 100 k | EXP_REARM → GND (TCA6416A ports are inputs after reset) |
| ~ | TCA6416A P14 | output **EXP_REARM** (was spare) |
| ~ | TCA6416A P15, P16 | inputs **PG_24V_X**, **EXP_ARMED** (readback) |
| ~ | both 74LVC1G123 pin 3 CLR̅ (MS1X, MS2X) | **EXP_ARMED** (was EXP_POR_N; EXP_ARMED is already 0 during POR) |

TCA6416A outputs are push-pull with fast edges, so no Schmitt is needed on CLK. Explicit re-arm = firmware writes P14 0 → 1 after PG_24V_X has read 1 and all Expansion readbacks read OFF (TD-3 ECO-6: EXP_OUT_EN stays 0 until the 300 ms edge).

## ECO-7 — Rail-switch dV/dt control (V-2) · Core + Expansion
A3 SOA analysis (DMPH6050SSDQ DS38774 Fig. 12): with the present 10 k / 10 k gate drive the Miller plateau lasts ≈ 3 µs → ≈ 80 A peak charging 10.1 µF on 24V_OUT_SW, a pulse shorter than the shortest SOA curve (100 µs) — **not covered by the datasheet**. Proposal: + **10 nF 50 V X7R 0603 from RAIL_G to 24V_OUT_SW** (Miller capacitor; RAIL_G_X / 24V_OUT_SW_X on Expansion) → ramp ≈ 133 µs, 1.8 A, ≈ 22 W at V_DS = 12 V, inside the 100 µs envelope (≈ 23 A at 12 V). Turn-off slows to ≈ 0.3 ms (10 nF × 24 V / ≈ 0.9 mA) — still ≪ the 22 ms keep-alive time; the AND-gate path (INx) is unaffected and stays fast.

## ECO-8 — Ideal-diode input instead of P-MOS reverse-polarity (hold-up) · Core (optional)
Q1 (P-MOS) conducts both ways, so after the PSU switches off the board bulk feeds every other load on the 24 V line; hold-up drops from ≈ 13 ms to ≈ 2 ms with 1 A of external load and ≈ 1.6 ms with AUX at its PTC limit (`calc/a3_calcs.py`). Option: LM74700-Q1 (C2941042, 9 667 pcs) + N-MOS. **Recommendation: do not add for EVT**; instead firmware must not rely on hold-up (FW-PF-2, atomic journal). Listed so the reviewer can decide.

## ECO-9 — Field-bus / RoomBus line protection for sustained 48 V (V-7) and 24 V miswire
Findings (A3 calc): 48 V across A–B puts **19.2 W into the 120 Ω terminator** (0805, 0.125 W) and 4.1 W into a 560 Ω bias resistor; 48 V on A back-feeds ≈ 80 mA into +3V3 through the bias pull-up; SMAJ30CA conducts above 33 V. On the **RoomBus** the 24 V supply pair runs in the same cable: a 24 V-to-B miswire with the RCU terminator ON puts 4.8 W into the 120 Ω resistor (SMAJ30CA does not conduct at 24–26.4 V, so nothing limits it).
Proposal per bus port (field A/B on Core and Expansion; RoomBus on Core):
1. TVS SMAJ30CA → **SMAJ58CA** (V_WM 58 V, e.g. C2943847, 16 284 pcs): does not conduct at 52.8 V (48 V + 10 %). Its clamp (93.6 V at 4.3 A) exceeds THVD2410 abs max ±70 V (SLLSF20B §6.1) → TI §11.1: add pulse-proof series resistors.
2. **+ PTC 1206L010/48NRT (0.1 A hold, 48 V, C28326712) in A and in B**, between the TVS node and the transceiver + termination/bias network (replaces the "Series protection TBD" placeholders on the field buses; adds a new pair on RoomBus). The PTC also serves as the pulse-limiting series element; if its resistance is too low for TI §11.1, add 10 Ω pulse-proof (MELF/2512) in series.
3. Bias pull-up: **+ BAT54WS in series** (+3V3 → anode, cathode → 560 Ω) to block back-feed into +3V3.
4. Terminator 120 Ω and 604 Ω: 0805 → **2512 1 W** (survives the PTC trip time); DIP switch DSIC04TSGET is rated 25 mA / 24 V DC — termination current at 48 V exceeds it until the PTC trips → consider a 3.81 mm wire-jumper terminator instead of the DIP for the termination position.
5. THVD2410 itself is ±70 V fault-protected with fold-back < 5 mA above ±25 V (SLLSF20B §8.3.3) — no change.
Needs surge (IEC 61000-4-5) and 48 V sustained bench tests B-8/B-9 before acceptance.

## ECO-10 — Footprints from manufacturer drawings (FP-1…FP-4) · non-safety, A3-layout
To be made as a CNX footprint library before placement (not a schematic topology change):
| Part | Manufacturer drawing | Current KiCad footprint | Delta |
|---|---|---|---|
| TPS4H160BQPWPRQ1 | TI PWP0028V, 4230409/A (01/2024): thermal land 5.62 × 2.94, pads 1.5 × 0.45, P 0.65, stencil 0.125 mm 2.94 × 5.62 | HTSSOP-28 EP 2.85 × 5.4 | EP land 0.09 × 0.22 mm smaller → new footprint |
| TPS26600PWPR | TI PWP0016A, 4214868/A (02/2017): thermal land 3.3 × 3.3, pads 1.5 × 0.45, P 0.65, stencil 3.3 × 3.3 at 0.125 mm | HTSSOP-16 EP 3.4 × 5 | land/paste larger than TI → use paste 3.3 × 3.3 (e.g. KiCad `…EP3x3mm` + TI paste) |
| DSIC04TSGET | Kingtek drawing (2012/04/12): pads 2.2 × 1.44, inner span 6.60, outer 11.00 (centre-to-centre 8.80), P 2.54; rating 25 mA 24 V DC | pads 2.44 × 1.12 at ±4.305 (c-c 8.61) | pad width −0.32 mm, centres −0.19 mm → new footprint |
| KF2EDGR-5.08 (J1, J6, J7) | Kefa drawing (21.03.13): hole Ø1.60 +0.10/0, pin 1.0 mm, body depth 8.40, height 12.20 | Phoenix MSTBA 2,5: drill 1.4 | **hole too small** → new footprint |
| DB128V-5.08-6P (J2, J4) | Dorabo T0-1 (2022.10.27): hole Ø1.60, pin 0.80 × 1.00, depth 10.20, height 14.00 | Phoenix MKDS 1,5: drill 1.3 | **hole too small** (pin diagonal 1.28) → new footprint |
| WJ15EDGRC-3.81 (J5, J8, J9, Exp J4/J5/J7) | Kangnex customer drawing A (2024.03.10): hole Ø1.40, pin 0.80 sq, depth 7.25, height 9.20, UL 300 V 8 A / IEC 160 V 7 A | Phoenix MC 1,5: drill 1.2 | **hole too small** (pin diagonal 1.13) → new footprint; drawing part code "-1Y-00A" vs JLC "-14-00A" (colour code) to confirm |
