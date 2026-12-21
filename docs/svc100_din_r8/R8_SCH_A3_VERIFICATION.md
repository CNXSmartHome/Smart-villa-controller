# R8 Schematic A3 — Verification Record

| | |
|---|---|
| Reviewer decision answered | R8-SCH-C6-A2 / `d056af6`: Freeze NO-GO, A3 corrective engineering GO |
| Schematic commit | `5734e52` (non-safety corrections only) |
| Other A3 commits | `48a1782` BOM · `307c10f` calcs + timing · `b943f01` ECO + FMEA · this record + Codex handoff §11 |
| Gates | PCB fabrication NO-GO · energizing NO-GO · 230 VAC NO-GO · production tag NO-GO · **Schematic Freeze not requested** |
| Status words | **PROVEN (datasheet)** = follows from cited numbers by calculation · **SHOWN (model)** = behavioural model / plot reading, needs bench · **PROPOSED** = ECO waiting for focused review · **OPEN** |

Nothing here is an independent safety assessment. Safety-critical topology was **not** changed in A3; every fix of that kind is an ECO in `R8_SCH_A3_ECO_PROPOSALS.md`.

## Evidence index
| Evidence | File |
|---|---|
| Native ERC (KiCad 10.0, Mac), 0 errors / 0 warnings both boards | `hardware/kicad/r8_claude/reports/ERC_KiCad_Mac_2026-12-21.md` (fourth run) |
| Netlist parity (KiCad netlist vs generator intent) | `reports/svc_core_netcheck.md`, `reports/svc_expansion_netcheck.md` |
| Schematic PDF | `reports/svc_core.pdf`, `reports/svc_expansion.pdf` |
| BOM | `docs/svc100_din_r8/R8_SCH_A2_BOM_PRELIM.csv` (+ `calc/bom_a2_out.txt`) |
| Worst-case calculations | `calc/a3_calcs.py` → `calc/a3_calcs_out.txt` |
| Timing model + diagrams | `calc/sfl_timing_a3.py` → `a3/TD1_*`, `a3/TD2_*`, `a3/TD3_*` |
| FMEA | `R8_SCH_A3_FMEA.md` |
| ECO proposals | `R8_SCH_A3_ECO_PROPOSALS.md` |
| DIN size study | `calc/placement_a2.py` → `calc/placement_a3_out.txt` |

---

## Priority 0

### 1. ER-2 — SFL races, release held, PG_24V recovery · **A2 design FAILS; fix PROPOSED (ECO-1); SHOWN (model)**
- Async PRE̅/CLR̅ race: on OUT_FAULT_N rising, PRE̅ (1 gate, 1G10) asserts before CLR̅ releases (2 gates, 1G32 → 1G08) → both low for ≈ one gate delay → SN74LVC1G74 SCES794G §8.4 "Q = Q̅ = H, non-stable" → resolves SET because PRE̅ stays low. **Defect.**
- Fault during FLT_REL / release held: `TD1_A2` — SFL_OK returns to 1 at 200 ms without a new release (automatic re-arm). **Defect.**
- PG_24V recovery: PG_24V clears KA but not the SFL; `TD2_A2` — KA_EN1 = 1 at 230 ms because firmware keeps toggling KA_ARM. **Defect.**
- ECO-1 (edge-triggered: PRE̅ tied high, CLK = Schmitt(FLT_REL_F), D = FAULT_N·PG_3V3·PG_24V, CLR̅ = TRIP_OK·PG_3V3·PG_24V): `TD1_ECO1` SFL stays 0; `TD2_ECO1` KA_EN1 stays 0; PRE̅/CLR̅ overlap impossible. Timing margins vs SCES794G §6.6 (t_su 1.3 ns, CLR̅ inactive-before-CLK 1.2 ns, t_w 2.7 ns, Δt/Δv ≤ 10 ns/V → Schmitt buffer required). Firmware handshake: FW-REL-1/2 (handoff §11).
- Limitation: the model is behavioural (0.1 ms step); ns-level behaviour is argued from the datasheet table, not simulated. Bench B-10: scope PRE̅/CLR̅/Q on 5 boards with injected FAULT edges.

### 2. ER-4 — TPS26600 default-OFF, reverse polarity, backfeed · **A2 NOT PROVEN OFF; fix PROPOSED (ECO-4); reverse/backfeed PROVEN (datasheet) with one OPEN**
- SLVSDG2G §7.5: SHDN̅ open-circuit 2.0/2.7/3.4 V (internal pull-up), I_SHDN −10 µA at 0.4 V, falling threshold 0.55–0.94 V; §9.3.5.7 turn-on at ≥ 1 V. SBVS050N §6.5/§7.4: TPS3808 RESET̅ valid only for V_DD ≥ 0.8 V (V_POR); undefined below.
- With 3V3 = 0 but high-impedance, PG_24V = V(3V3 rail) + 10 µA × 10 kΩ; the only guaranteed DC path on the 3V3 rail is the 90 kΩ feedback divider → node up to ≈ 1.0 V → **cannot be proven below the turn-on level**. Also the V24_SENSE divider (100 k/10 k from 24 V to an ESP32 ADC pin) can back-feed the unpowered 3V3 rail through the GPIO ESD diode (≈ 0.2 mA) — another reason the rail is not a hard 0 V.
- ECO-4 drives SHDN̅ low from a 24 V-powered 2N7002 that only an actively HIGH PG_24V can release → default-OFF independent of 3V3. In the 0.8–1.7 V V_DD region TPS3808 asserts RESET̅ (§7.4.2) → Q_EN off → OFF; below 0.8 V PG_24V ≤ 1 V < V_GS(th) min of 2N7002 [VERIFY] → OFF.
- Reverse polarity: IN cannot go negative while Q1 is fitted; "do not connect RTN to GND" (§9.3.5.5, §10.4) concerns negative IN → acceptable only with Q1. Backfeed: OUT leakage 11 µA typ at IN = 0, OUT = 24 V, SHDN̅ = 0 (§7.5); integrated back-to-back FETs. **OPEN:** OUT abs max −0.3 V vs RTN — negative external voltage on 24V_RB is not limited to −0.3 V (ECO-4 note).

### 3. CB-1 — FMEA without TVS-short / logic-LOW assumptions · **FMEA done; outputs-OFF depends on ECO-5 (PROPOSED)**
- `R8_SCH_A3_FMEA.md` CB-1a…e. Fuse clearing: Littelfuse 0466.500 melting I²t 0.006 A²s, 0.248 Ω, 50 A @ 63 V, 300 % ≤ 0.2 s. Bulk discharge alone delivers 0.051–0.077 A²s (9–13 ×) → F2 opens **without PSU current**, so PSU fold-back does not prevent clearing while the bulk capacitor is healthy. With a degraded bulk, a hiccup PSU must supply ≥ 1.5 A for ≥ ~5 ms pulses [VERIFY with selected PSU].
- TVS open (CB-1b): +3V3 → ~24 V, logic state unknown → **outputs can be ON in the A3 schematic.** ECO-5 (zener + NPN pulling RAIL_B low at 4.9–5.5 V) removes the driver supply independent of logic; DFT-1 production test for its latent failure.

### 4. Expansion local 24 V loss / recovery · **A3 FAILS (auto-resume); fix PROPOSED (ECO-6); SHOWN (model)**
`TD3_A2`: outputs resume at 220 ms with 3V3 and pulses present. ECO-6 (local TPS3808 + 74LVC1G74 arm latch, re-arm by TCA6416A P14 edge, PG_24V_X and EXP_ARMED readback on P15/P16): `TD3_ECO6` stays OFF until the 300 ms edge.

### 5. PWR-1 — fuse coordination, CHINT coil data · **OPEN; 8 A NOT proposed**
- CHINT request: Gmail draft **updated** to the R8 case (NCH8 with 24 V AC/DC coil, DC inrush/hold current, drop-out, freewheel/clamp compatibility). **Not sent** — waiting for the user's approval to send.
- Curves read: JDT JFC1206FS (rev 23/08/18): 4.5 A — 27 mΩ, pre-arcing I²t 2.62 A²s (at 10 I_n); 3.5 A — 40 mΩ, 1.68 A²s; 8 A (1206 FS) — 10 mΩ, 6.8 A²s. Time-current curve figure not machine-readable; opening-time table text garbled → **OPEN** (needs the vendor's curve or bench). Voltage rating of the 4.5 A size: JDT table groups suggest 32 V or 24 V for the higher currents while the JLC listing says 63 V → **OPEN, confirm before use on a 24 V bus with 33 V TVS**.
- Coordination checks done: hot-plug inrush into 220 µF I²t 0.16–0.32 A²s → F1 4.5 A margin 8–16 ×, Expansion 3.5 A 5–10 × (JDT rule ≥ 4 ×). Down-stream protections (TPS4H160 1.33–2.0 A/ch current limit + thermal latch, TPS26600 1.14–1.26 A, PTC 0.2 A, F2 0.5 A) act before F1 for their own faults.
- Key coordination constraint (for the PO/reviewer): F1 must also **open** for a short ahead of the down-stream protections (e.g. input TVS failed short) → the PSU short-circuit current must be well above F1's opening current. A larger F1 (8 A) would require a PSU able to deliver > 16 A to open it in seconds. Therefore the decision is "PSU size + F1 + max hold current" together, and needs the CHINT hold-current data. Until then F1 stays 4.5 A and the load spec is the limit (Core ≤ 3.0 A continuous incl. RoomBus).

## Priority 1

### 6. ER-1 — IN_ANY margins · **A3 FAILS at low temperature; fix PROPOSED (ECO-2)**
TCA9555 V_IH 0.7·V_CC, V_IL 0.3·V_CC, I_IL max −100 µA (SCPS200E §7.3, §7.5); 74LVC08 V_OH ≥ V_CC − 0.2 V at −100 µA [VERIFY Nexperia table]; 1N4148WS V_F ≤ 0.715 V at 1 mA [VERIFY]. HIGH margin: +0.04 V (3.175 V, 25 °C), **−0.10 V at −40 °C**. LOW margin +0.19 V. With BAT54WS: +0.33…+0.49 V.

### 7. ER-3 — OUT_FAULT_N · **LOW PROVEN (datasheet); HIGH OPEN (driver FAULT leakage not specified); loss-of-GND PROPOSED clamp (ECO-3)**
TPS4H160 V_OL(FAULT) ≤ 0.2 V at 2 mA, abs max −0.3…7 V, −30…10 mA (SLVSCV8E §6.1, §6.5). Single-board fault LOW 0.49–0.51 V vs V_IL 0.79–0.80 V → +0.29 V. HIGH: +0.23 V with ≤ 12 µA leakage, negative above ≈ 17 µA. Loss of GND: TI gives no pin voltage (§7.3.7.2); bounded current ≤ 4.3 mA via 4.7 kΩ.

### 8. Buck — **corrected to 400 kHz**
SLUSEY1B §4/§6.5: X = 400 kHz (340–460 kHz), Y = 1.1 MHz. Ripple 456–491 mA, I_pk 0.78–0.80 A < HS limit min 1.25 A < I_sat 2 A; output ripple ≈ 6 mV + ESR; L 22 µH and C_OUT 22 µF match TI Table 8-1 for 400 kHz. Dropout V_IN,min ≈ 3.59 V (Eq. 5, t_OFF,min 200 ns typ); UVLO falling 3.4 V min → hold-up end point set to 4.0 V. PFM at light load (minimum peak ≈ 330 mA) — the A2 "1.1 MHz" statements are withdrawn.

### 9. Hold-up model · **recomputed; hold-up NOT guaranteed**
From UV trip (18.37–20.06 V) to 4.0 V, 220 µF −20 %: 13–16 ms at full 3V3 load and no other sinks; 6–7 ms with AUX at 0.2 A; 4–5 ms with AUX at the PTC trip level 0.4 A; **2.1–2.7 ms with 1 A backfeed** through Q1 into other loads on the 24 V line; **1.6–1.9 ms** with both. Q1 conducts in both directions (it is a P-MOS switch, not a diode). Consequence: power-fail record must be atomic and must not depend on hold-up (FW-PF-2). ECO-8 (ideal diode) optional.

### 10. V-2 — DMPH6050SSDQ-13 SOA · **read from DS38774 Rev.1-2 Fig. 12 (±30 %); start-up FAILS without ECO-7**
Constant-power levels read (T_C 25 °C, single pulse): 100 µs ≈ 280 W, 1 ms ≈ 47 W, 10 ms ≈ 10 W, 100 ms ≈ 4.1 W, 1 s ≈ 2.2 W, 10 s ≈ 1.3 W. Fig. 7: R_DS(on) × ≈ 1.6 at 125 °C, × ≈ 2 at 175 °C.
- Start-up Q2: 2.9 mJ into 24V_OUT_SW; present gate drive ≈ 3 µs plateau → ≈ 80 A, below the shortest plotted pulse → **not covered**. ECO-7 Miller 10 nF → ≈ 133 µs, 1.8 A, ≈ 22 W @ 12 V → inside the 100 µs envelope.
- Start-up Q1: body diode carries the hot-plug inrush before the gate is on (Fig. 9 shows I_S to 30 A); pulsed I_S rating not read → OPEN.
- Fault: 4-channel short at limit, Q2 ON: 8 A × 0.144 Ω ≈ 1.15 V, ≈ 9 W → close to the 10 ms line → **marginal until the TPS4H160 thermal latch-off time is measured (B-3)**. Note: RoomBus current does not pass Q2 (eFuse is fed from 24V_RAIL).
- Steady state: 2 A through Q2 (series halves) at hot R_DS(on) → ≈ 0.58 W → T_J ≈ 103 °C at 60 °C ambient (R_θJA 75 °C/W).

### 11. V-7 — sustained 48 V passive-PoE · **hardware PROPOSED (ECO-9); bench required**
Terminator 19–23 W, bias 4.1 W, 80 mA back-feed into 3V3, SMAJ30CA conducts — all quantified in `a3_calcs_out.txt`. THVD2410 ±70 V abs max, fold-back < 5 mA above ±25 V (SLLSF20B §6.1, §8.3.3); TI §9.2.2 surge example uses SMAJ30CA; §11.1 requires pulse-proof series resistors if the TVS clamp exceeds the bus abs max. ECO-9: SMAJ58CA + PTC 0.1 A in A/B + Schottky in the bias pull-up + 2512 terminators; also covers 24 V-on-RoomBus-A/B (BUS-2).

## Priority 2

### 12. J5 footprint · **FIXED in schematic `5734e52`**
J5 (WJ15EDGRC-3.81-03P-14-00A, C8406) now uses `PhoenixContact_MC_1,5_3-G-3.81_1x03_P3.81mm_Horizontal`; hole size still to be corrected per item 13.

### 13. FP-1…FP-4 manufacturer drawings · **ALL CHECKED; 6 of 6 need CNX footprints (ECO-10, layout prep)**
TPS4H160 (TI 4230409/A), TPS26600 (TI 4214868/A), DSIC04TSGET (Kingtek), KF2EDGR-5.08 (Kefa, Ø1.6 vs footprint 1.4), DB128V-5.08 (Dorabo, Ø1.6 vs 1.3), WJ15EDGRC-3.81 (Kangnex, Ø1.4 vs 1.2). Details in ECO-10. All three terminal families have **holes smaller than the vendor's PCB layout**. J_AUX 2P 5.08 LCSC code still not found in the JLC DB (OPEN).

### 14. DIN module / dual-side study · **8M single-side recommended**
| Option | PCB (assumed) | Terminal edge (need 217 mm incl. 16 mm corners) | Interior vs 6 004 mm² | Utilisation (9 731 mm² total) |
|---|---|---|---|---|
| 6M | 101 × 80 | 202 mm **SHORT** | OK | 120 % |
| **8M** | **136 × 80** | 272 mm OK | OK single-side | **89 %** |
| 8M | 136 × 70 | OK | OK | 102 % (tight) |
| 9M | 154 × 80 | OK | OK | 79 % |
Dual-side SMT reduces interior need by ≈ 25 % but does **not** fix the 6M terminal-edge shortage and adds a second SMT side cost. Recommendation for PO: **8M enclosure, single-side SMT, 4-layer**, ≈ 136 × 80 mm; Expansion fits 90 × 60 single-side. (Module pitch 17.5 mm and 4 mm wall allowance are assumptions until an enclosure is chosen.)

### 15. ERC symbol mismatch · **FIXED** — cause: generator dropped child-only properties (`ki_fp_filters`) when flattening derived library symbols. ERC now **0 errors / 0 warnings** on both boards, no exclusions, no rule changes.

### 16. Real prices and sourcing · **PARTIAL**
Read from LCSC product pages (2026-12-21, "from" price = highest-quantity tier, no tier table shown): ESP32-S3-WROOM-1-N8 **$3.19** (LCSC stock 80; JLC DB 4 694), TPS26600PWPR **from $0.856** (6 407), LMR51610XDBVR **from $0.317** (24 000). Earlier: TPS4H160B $3.07, DMPH6050SSDQ from $0.4565, TCA9555 $0.42. Other pages needed approval and were not fetched. A full quote needs the JLC BOM tool, which requires uploading the BOM — **not done (no uploads off the machine without approval)**. Sourcing alternatives:
| Line | Risk | Alternative (JLC DB stock 2026-12-21) | Note |
|---|---|---|---|
| THVD2410DR (1 088) | low stock | **THVD2450DR** C2672621 (27 946), same pinout, ±70 V | 50 Mbps edges → EMI/reflection; keep 2410 for EVT |
| DMPH6050SSDQ-13 | not in JLC assembly stock | DMPH6050SK3Q-13 DPAK C461102 (3 061) ×2 per function | bigger footprint |
| SN74LVC1G10 (1 442) | low stock | removed by ECO-1 | — |
| 74LVC1G17 | not found | 2 × 74LVC1G14 C434069 (177 741) | ECO-1 |
| DSIC04TSGET (734) | low stock, 25 mA rating | wire-jumper terminator | ECO-9 |
| BAT54WS (2 898) | low stock | BAT54WSQ-7-F C171824 | ECO-2/3/9 |
| CJK08 crystal (1 052) | low stock | second 2012 7 pF source to find | OPEN |
| ESP32-S3 module | LCSC 80 / JLC 4 694 | JLC stock is the relevant one for assembly | watch |

---

## Items NOT passed after A3
| ID | Item | Needs |
|---|---|---|
| ECO-1…ECO-9 | Fixes for ER-1, ER-2, ER-3, ER-4, CB-1, Expansion UV, Q2 SOA, V-7 | **Focused review decision**, then generator update, ERC, parity |
| ER-3 HIGH | TPS4H160 FAULT leakage unspecified | Bench B-7 |
| ER-4b | Negative voltage on 24V_RB | design decision |
| PWR-1 | F1 rating, F1 voltage rating, PSU coordination | CHINT data (email **not sent yet**), vendor t–I curve |
| PWR-2 | UV thresholds 21.65 V max rising | review (same values reused in ECO-6) |
| V-2 | Q1 body-diode pulse rating; 4-short marginal | datasheet table + bench B-3 |
| V-3 | 74LVC1G123 K factor | bench B-4 |
| V-8a | THVD2410 V_OD at 3.15 V | bench B-5 |
| RTC-1/2 | supercap DNP decision; I/O backfeed | PO / bench |
| FP | CNX footprints for 6 parts; J_AUX LCSC code | A3-layout (Claude) |
| MECH-1 | 8M enclosure choice | PO |
| COST-1 | full real quote | JLC BOM tool (needs upload approval) |
| FW | FW-REL-1/2, FW-KA-5, FW-PF-2, FW-EXP-1 | Codex |
