# R8 Schematic Review Record — Corrections C6 (answers to Independent Review of `a66545a`)

> Addendum 2026-12-21: Building Bus / Wired Server Mode → `R8_BUILDING_BUS_PHY_REVIEW.md` (physical layer) and `R8_CODEX_HANDOFF_MODBUS_BUILDING_BUS.md` (firmware).

**Status:** correction record for the conditional schematic phase, 2026-12-21. Branch `hardware/svc100-din-r8-claude`.
- Per reviewer decision 11, **no further architecture draft** is issued. The corrections and check results below are recorded here, with the schematic review.
- Precedence: this record > `R8_V5_REVIEW_RESPONSE.md` > `R8_ARCHITECTURE_DECISIONS.md` (v4).
- **PCB fabrication: NO-GO. Energizing: NO-GO. No production tag. R7I unchanged.** Nothing here is a safety approval; AI/CAD analysis is not independent safety review.
- Notation: [APPROVED] reviewer/PO · [PROPOSED] Claude · [VERIFY] to be checked in schematic review or on the bench · [ASSUMPTION] placeholder data.

## 0. Review items → where answered
| Item | Topic | Status | Section |
|---|---|---|---|
| RV4-01 | KA_EN stuck HIGH; common cause of the two OFF paths | corrected | §2, §8 |
| RV4-02 | MOSFET SOA, VGS, total current, thermal margin | checked with MPN data | §5 |
| RV4-03 | J_EXP, inrush, current sharing between pins | corrected (no coil current through J_EXP) | §3 |
| RV4-04 | TCA6416A RESET start-up deadlock | corrected (RESET# no longer on KA) | §3.3, §7 |
| RV4-05 | Truth table: stuck-high → wrong ON before detection | corrected, windows quantified | §6 |
| RV4-06 | Inductive kick and external 24 V back-feed on every output | checked + corrected | §4 |
| D1 | Keep TPS4H160B, THER = HIGH | [APPROVED] kept | — |
| D2–D5 | SFL + NVS fail-locked; armed/dirty record; power-on = inhibit; FAULT_N high ≠ cause removed | corrected | §1, §7 |
| D6 | Truly separate KA_EN1/KA_EN2 to the Expansion | corrected (two dynamic pulse lines) | §3 |
| D7 | FMEA CC-10 + new cases | done | §8 |
| D8 | RoomBus V1 from the ZIP, RCU master | done → `R8_ROOMBUS_V1_RECONCILIATION.md` | separate file |
| D9 | Core $20.70 accepted for EVT | [APPROVED] | §9 |
| D10 | MPN + datasheet evidence: MOSFET, freewheel diode, OVP, buck | done | §5 |
| D11 | Conditional schematic | gate in §10 | §10 |

---

## 1. System Fault Latch v2 (decisions 2–5) [PROPOSED]
| Property | v5 | **C6** |
|---|---|---|
| Power-on state | cleared by TLV803 (power-on clear) | **INHIBIT (tripped)**. The TLV803 reset pulse now goes to the latch **CLR_N** (trip side); no power-on path to the release side |
| Release | GPIO35 pulse gated by FAULT_N high | GPIO35 FLT_REL pulse gated by FAULT_N high **and** allowed by firmware only after the boot/reset conditions in §7 pass. The hardware gate only refuses a release while a fault is visibly reported; it is **not** treated as proof that the cause is gone (D5) |
| Proof that the cause is gone | — | **Supervised re-test** after every release (§7.3): channels restored one at a time with a monitoring window; any FAULT re-trips SFL. 3 trips in 24 h → **service lock**: release only by local button, remote release refused |
| Persistence | NVS record of trips | NVS **safety partition** (separate from configuration), dual-copy records with CRC + sequence: TRIP, ARMED, DISARMED_CLEAN, DISARMED_POWERFAIL, RELEASE(auth, who, when) |

Hardware: 74LVC1G74, Q = SFL_OK. CLR_N = NOT(FAULT_QUAL) AND TLV803_RESET# (power-on or 3V3 brown-out → tripped). PRE_N = NOT(FLT_REL AND FAULT_N_high). PRE and CLR cannot both be active: FLT_REL is only driven after boot (TLV803 released) and FAULT_QUAL is 0 while KA is off.

## 2. KA_EN common-cause correction (RV4-01, D6)
1. **Core:** two monostables, separate packages, separate traces (unchanged from v5 C5-04): KA_EN1 → AND gates (path 1), KA_EN2 → rail switch (path 2).
2. **Shared CLR proof test at every boot:** with the SFL still in INHIBIT, firmware toggles KA_ARM for 50 ms and checks KA_EN1 = KA_EN2 = 0 on the readbacks. This proves the CLR network, both monostables' clear inputs and the SFL trip side are working **before** any release. Fail → stay locked.
3. **KA_KILL_N (GPIO37, open-drain) into the CLR wired-AND:** firmware can drop both paths immediately on a detected mismatch, instead of waiting for t_W.
4. **Supervisor timing:** KA_ARM toggled every 5 ms; t_W = 25 ms nominal (RC ±30 % → 17.5–32.5 ms, always > 5 ms toggle period).
5. **Expansion (D6):** KA_EN levels are **no longer sent** over J_EXP. Two **dynamic pulse lines** instead:
   - KA_PULSE1 = KA_ARM AND Core KA_EN1; KA_PULSE2 = KA_ARM AND Core KA_EN2 (74LVC2G08 on Core, series 100 Ω).
   - On the Expansion: two monostables (separate packages, t_W 25 ms) make local KA_EN1x (AND gates) and KA_EN2x (Expansion rail switch).
   - A line stuck high, stuck low, open or shorted carries **no edges** → the Expansion monostable times out → OFF. Core SFL/UV/KA_KILL clears Core KA_EN1/2 → pulses stop → Expansion OFF within t_W.
   - Expansion KA_EN1x / KA_EN2x are read back on the TCA6416A.

## 3. J_EXP and Expansion power (RV4-03, RV4-04, D6)
### 3.1 Decision: no coil current through J_EXP
The Expansion gets its **own 24 V input terminal** (J_PWR_EXP, same PSU — installation rule) with its own reverse-polarity / TVS / fuse and its own back-to-back rail switch (§5.1). J_EXP carries signals and 3V3 logic only.

### 3.2 J_EXP 2 × 9 (pin count unchanged)
| Pin | v5 | **C6** |
|---|---|---|
| 1 | 24V_RAIL | **0V** |
| 2 | 24V_RAIL | **KA_PULSE2** |
| 3, 4, 6, 18 | 0V | 0V |
| 5 | 3V3 (≤ 50 mA) | 3V3 (≤ 50 mA: TCA6416A, 2 × 1G123, AND, THVD2410 logic, IR) |
| 7 / 8 | SDA / SCL | SDA / SCL |
| 9 | KA_EN | **KA_PULSE1** |
| 10 | OUT_FAULT_N | OUT_FAULT_N |
| 11 | IOX_INT_N | IOX_INT_N |
| 12–14 | FB_TX/RX/DE | FB_TX/RX/DE |
| 15–16 | IR_TX/RX | IR_TX/RX |
| 17 | EXP_DETECT_N | EXP_DETECT_N |

### 3.3 Current sharing check
| Case | Current in J_EXP | Per pin | 2.54 mm pin rating ≈ 3 A [VERIFY header MPN] |
|---|---|---|---|
| Normal | 3V3 ≤ 50 mA; signals | — | OK |
| Expansion 0 V terminal loose (fault): coil return falls back through J_EXP 0 V | Option A normal ≤ 1.1 A; 4-channel short ≤ 8 A for ≤ 1 ms | 5 × 0 V pins: 0.22 A normal, ≤ 1.6 A pulse **if equal sharing**; worst unequal sharing assumed 2× → 3.2 A pulse | normal OK; pulse 3.2 A for ≤ 1 ms acceptable [VERIFY pulse rating]. Install rule + EVT test: 0 V terminal torque. Rail readback cannot see this case — **FMEA CC-13** |
| Expansion 24 V terminal loose | 0 | — | Expansion outputs OFF (no rail) → rail readback alarm |
| Inrush (Option A, staggered 150 ms) | 0 (not through J_EXP) | — | — |
- **RV4-04:** TCA6416A RESET# is **no longer tied to KA**. It is driven by an **Expansion-local power-on reset** (RC + 74LVC1G17 from the 3V3 pin; J_EXP has no spare pin for the Core TLV803 signal). The expander is reachable on I²C before KA is armed → the v5 deadlock D2 is gone. Safety is unchanged: expander outputs only pass through the AND gates while KA_EN1x is high, and its power-on state is inputs (AND inputs pulled down).

## 4. Inductive kick and external 24 V back-feed, every output (RV4-06)
| Case (each of OUT1–8) | Mechanism | Result | Corrected by |
|---|---|---|---|
| Normal OFF, coil load | freewheel diode OUT → 0 V | OUT clamps at −V_F (≈ −0.85 V); driver clamp energy ≈ 0 | SS110 per output (§5.2) |
| Rail cut while coil ON (path 2 trip) | loss of supply on VS | coil current circulates in the diode; datasheet method 2 for loss of supply | same |
| **External +24 V on OUT, board powered, channel OFF** | off-state detection: V_VS − V_OUT < V(ol,off) → **FAULT reported** (datasheet open-load/short-to-battery in off-state) | SFL trips → all OFF; readback = ON while CMD = OFF → alarm | design: readback divider is also the off-state pull-down, so an **unloaded** output does **not** report (no false trip) |
| **External +24 V on OUT, board unpowered or rail cut** | current OUT → TPS4H160 high-side body diode → 24V_OUT_SW → **single P-MOS body diode → 24V_RAIL** → back-powers the board | **v5 FAULT** | **back-to-back dual P-MOS** (DMPH6050SSD, common source): the second FET's body diode blocks OUT→rail flow. Remaining path: OUT → body diode → 24V_OUT_SW only (powers that board's TPS4H160 VS; INx low, no output switched; readback alarm). Datasheet limit: reverse current short-to-battery 2.5 A < 60 s single channel [the external source must be fused — install rule] |
| External **negative** voltage / reversed external supply on OUT | freewheel diode forward-biased → shorts the external source | diode surge 30 A (SS110) until the external fuse opens; board OK if external source is fused ≤ 2 A | install rule; [VERIFY] diode I²t |
| Short OUT → 0 V | driver current limit 1.33–2.0 A, THER latch → FAULT → SFL | OFF, latched | unchanged |
| Output wired to **another board's** output (parallel) | either board's ON back-feeds the other's OFF output | other board sees external +24 V → FAULT → its SFL trips | install rule: never parallel outputs |

## 5. MPN selection with datasheet evidence (D10, RV4-02)
### 5.1 Rail switch MOSFET — **DMPH6050SSD-13** (Diodes Inc., dual P-channel, SO-8; LCSC C5273044 = AEC-Q101 "Q" variant, stock 17 210 at search)
| Datasheet value | Value | Requirement | Margin |
|---|---|---|---|
| V_DSS | −60 V | ≥ 60 V (24 V rail; J_PWR TVS SMBJ33A clamps ≈ 53 V) | 1.13× at clamp |
| V_GSS | ±20 V | gate drive −12 V (12 V Zener BZT52C12 + 10 k/10 k divider from NPN) | 1.67× |
| R_DS(on) max | 48 mΩ @ −10 V, 60 mΩ @ −4.5 V; V_GS(th) −1 to −3 V | ≤ 50 mΩ @ −10 V | met |
| I_D (T_A 25/100 °C) | −5.2 / −3.7 A | normal ≤ 1.0 A per board (Option A assumption) | 3.7× at 100 °C |
| I_DM (10 µs, 1 %) | −35 A | 4-channel short ≤ 8 A | 4.4× |
| E_AS / I_AS (0.1 mH) | 33 mJ / −25 A | no avalanche: freewheel diodes keep V_DS ≈ 24 V at turn-off | — |
| R_θJA | 75 °C/W (1 in² Cu), 103 °C/W (min pad); T_J max 175 °C | | |
- **Back-to-back, both FETs in series** (common source), each 48 mΩ max @25 °C; ≈ 1.5× hot [ASSUMPTION, VERIFY Fig. R_DS(on) vs T_J] → 72 mΩ each, 144 mΩ path.
- **Thermal:** 1.0 A continuous → 0.144 W in one package → ΔT ≈ 11 °C (75 °C/W). At 60 °C cabinet ambient: T_J ≈ 71 °C.
- **Short pulse:** 8 A → 4.6 W per FET for ≤ 1 ms (FAULT → SFL → KA_EN2 → gate pull-up) at V_DS ≈ 0.6 V: inside the R_DS(on)-limited region of the SOA figure (lines given 100 µs … DC, single pulse, T_J 175 °C) [VERIFY on Fig. 12 at schematic review; VERIFY TPS4H160 fault-report delay].
- **Gate:** pull-up 10 k G–S (OFF default), NPN MMBT3904 pull-down via 10 k; turn-off τ ≈ 10 k × C_iss (≈ 1.3 nF class) ≈ 13 µs.
- Same part on the Expansion. Evidence: Diodes Inc. DMPH6050SSD datasheet (abs. max ratings, electrical characteristics, Fig. 12 SOA), LCSC C5273044.

### 5.2 Freewheel diode — **SS110-LTP** (MCC, SMA, LCSC C85691); alternate YFW SS110 (C2898450)
| Value | SS110 | Requirement |
|---|---|---|
| V_R | 100 V | ≥ 60 V (24 V + TVS clamp 53 V) |
| I_F(AV) | 1 A | ≥ coil current (0.25 A Option A assumption) |
| I_FSM | 30 A | ≥ I_CL,max 2.0 A and external-source fault until its fuse opens |
| V_F | 0.85 V @ 1 A | — |
| I_R | 500 µA @ 100 V (max) | adds to off-state pull-down — harmless |
- One per output: 4 on Core, 4 on Expansion. [VERIFY stock at order; MCC first choice for datasheet quality.]

### 5.3 Buck converter — **LMR51610XDBVR** (TI, SOT-23-6, LCSC C20539658; ≈ $0.37 @100; stock in the thousands at search)
| Value | LMR51610 | Requirement |
|---|---|---|
| V_IN | 4–65 V, **70 V transient** | survive J_PWR TVS clamp ≈ 53 V (AP63203 was 32 V max → **would not survive the clamp**; also 0 stock) |
| I_OUT | 1 A | 3V3 peak ≈ 0.4 A (ESP32-S3 Wi-Fi TX + logic) |
| Protection | cycle-by-cycle limit, hiccup short protection, thermal shutdown, precision EN | EN tied to a 24 V divider so the buck starts above ≈ 9 V [VERIFY] |
| f_SW | 400 kHz (X variant) | — |
| Hold-up | buck runs down to ≈ 4 V input | 470 µF/50 V bulk on 24V_RAIL gives ≈ 200 ms of 3V3 after UV (19 V) at 0.39 W — used for the power-fail record (§7) [VERIFY on bench] |
- Replaces AP63203 (open item O4 → **closed**). Evidence: TI SLUSEY1B datasheet; LCSC C20539658.

### 5.4 3V3 OVP — fuse-upstream crowbar: **SMBJ3V3-E3/5B** (Vishay, SMB, LCSC C1974754) + input fuse
| Value | Vishay SMBJ3V3 | Use |
|---|---|---|
| V_RWM | 3.3 V | 3V3 rail |
| V_BR min | 4.1 V | |
| V_C max | 10.3 V @ I_PP | |
| P_PP | 600 W (10/1000 µs) | |
| I_R | 200 µA max @ 3.3 V | leakage budget OK |
- **Concept:** if the buck high-side switch fails short, 24 V drives the 3V3 rail through the inductor. The TVS conducts hard and a **fast fuse in the buck input** (0.5 A, 1206, [VERIFY MPN, e.g. Littelfuse 0466 series]) opens. **After the fuse opens, nothing powers 3V3** → every gating signal goes low → INx pulled down, rail-switch gate pulled up → **all outputs OFF**. The TVS clamp (≤ 10.3 V) can exceed logic abs-max for the fuse clearing time (ms); the board may be **damaged**, but the outputs end **OFF** because the source of all ON signals is removed. Board damage in this fault is accepted for EVT [reviewer to confirm].
- A lower-clamp alternative (series OVP switch) costs > $1 and is not proposed for EVT.

### 5.5 Other parts fixed in this record
- 74LVC1G123 ×2 (Core) + ×2 (Expansion); 74LVC1G74 (SFL); 74LVC2G08 (FAULT_QUAL + release gate) + 74LVC2G08 (KA_PULSE1/2); 74LVC08 (AND, each board); 74LVC1G17.
- MMBT3904 (gate NPN), BZT52C12 (gate Zener).
- SMBJ33A at J_PWR and J_PWR_EXP [VERIFY MPN at schematic].

## 6. Truth table corrections — stuck-high rows (RV4-05)
Windows assume supervisor cycle 5 ms, KA_KILL immediate, t_W 25 ms nominal (32.5 ms max), readback settle filter 20 ms after an OFF command.

| # | Fault | Before detection | Detection | Max wrong-ON window | After |
|---|---|---|---|---|---|
| 11a | Core AND output / INx **stuck high, present at power-up** | rail OFF (KA not armed) → output OFF | **pre-arm check:** IN_ANY readback (wired-OR of INx through diodes, TCA9555) must be 0 with KA low | **0** (never armed) | stay locked |
| 11b | Core AND output / INx **becomes stuck high while armed, CMD = OFF** | **output ON against command** | readback ON while CMD OFF, next supervisor cycle | **≤ 5 ms** (+ readback filter **20 ms** only if it happens within 20 ms after an OFF command) → ≤ 25 ms | KA_KILL → both paths OFF; SFL trip record; locked |
| 11c | Expansion AND / INx stuck high while armed | ON against command | readback via TCA6416A | ≤ 25 ms detect + Expansion t_W ≤ 32.5 ms → **≤ 57.5 ms** | Expansion OFF; Core SFL trip |
| 9a | TCA6416A output stuck high (expander fault) | ON against command | firmware compares written output register with the input-port pin read each cycle | ≤ 5 ms detect + ≤ 32.5 ms → **≤ 37.5 ms** | OFF, locked |
| 9b | Core OUTx_CMD GPIO stuck high (ESP32 fault) | ON against command | GPIO input-level read vs intended | ≤ 5 ms (+ KA_KILL immediate) → **≤ 5 ms** | OFF, locked |
| 9c | Same as 9a/9b but **firmware hung** | ON until KA stops | none needed | ≤ t_W 32.5 ms (Core), ≤ 32.5 + 32.5 ms (Expansion) | OFF; WDT reset → boot locked (dirty ARMED record, §7) |
| 11d | AND stuck high **and** rail switch shorted (double fault) | ON against command | readback mismatch + rail readback ON while KA low | not limited by the board | alarm; FMEA CC-3 |
- **Consequence stated plainly:** a single stuck-high fault can energize a coil for up to ≈ 25 ms (Core) / ≈ 58 ms (Expansion) before the hardware turns it OFF and locks. A contactor can pull in within this time. This is a **residual risk for the reviewer**; loads that must never see a short unintended pulse must not be driven by SVC (same rule as v4 §13).

## 7. Start-up, persistence and reset (D2–D5, RV4-04)
### 7.1 NVS safety partition (separate from configuration)
- Records: dual copy, CRC-32, monotonic sequence. Written **before** the action they describe.
- **ARMED (dirty)** written **before** the first KA release in a session.
- **DISARMED_CLEAN** on orderly stop (OTA, commanded shutdown).
- **DISARMED_POWERFAIL** on PG_24V falling (TCA9555 INT → GPIO10): hardware has already cut KA at UV; firmware writes the record inside the hold-up time (§5.3) together with the SFL_OK state at that moment.
- **TRIP** on SFL_OK falling (INT): written immediately, before anything else.

### 7.2 Boot decision (fail-locked)
| Last record / condition | Decision |
|---|---|
| DISARMED_CLEAN or DISARMED_POWERFAIL with SFL_OK = 1, and no TRIP after it | may release automatically (§7.3) |
| **ARMED without a following DISARMED** (power lost before the record, crash, WDT reset while armed) | **LOCKED** — fault and power loss cannot be told apart (D3) |
| TRIP present and not released | LOCKED |
| CRC fail on both copies, sequence gap, partition missing | **LOCKED** (data abnormal, D2) |
| PG_24V / PG_3V3 / KA readbacks inconsistent, CLR proof test (§2.2) fails | LOCKED |
LOCKED = SFL stays in INHIBIT; release only by an authorised reset.

### 7.3 Release sequence (automatic after a clean boot, or after an authorised reset)
1. Core I²C (TCA9555 0x24, PCF85063A 0x51) **and** Expansion TCA6416A (0x20) init — possible now, no deadlock (§3.3).
2. Checks with KA low: readbacks OFF, IN_ANY = 0, rail readback OFF, Expansion KA_EN1x/2x = 0.
3. CLR proof test (§2.2).
4. Write ARMED (dirty). Pulse FLT_REL. Start KA_ARM.
5. Blanking 4.7 ms (FAULT_QUAL needs KA_EN_DLY).
6. **Supervised re-test:** each channel that policy wants ON is switched one at a time, ≥ 150 ms apart; a FAULT in the window re-trips SFL (the THER latch keeps a real short reported after blanking, so a short present during blanking is still caught).
7. Normal operation.

### 7.4 Fault reset, factory reset
- **Fault reset (authorised):** local service button held ≥ 2 s, or an authenticated + role-checked remote command; logged (who, when, cause); then §7.3. Trip counter: 3 in 24 h → **service lock** (local button only).
- **Factory reset:** erases the configuration partition only. The **safety partition is kept**; factory reset **never** releases a lock and leaves the board LOCKED until a local authorised reset.

## 8. FMEA — CC-10 corrected and new cases (D7)
| ID | Failure | Effect | S | O | D | RPN | Mitigation | RPN after |
|---|---|---|---|---|---|---|---|---|
| **CC-10 (corrected)** | J_EXP damage: KA pulse line open / stuck high / stuck low / shorted to 3V3 | v5: Expansion KA could be held high | 7 | 3 | 5 | 105 | dynamic pulses (§2.5): any static fault = no edges = OFF in ≤ t_W; Expansion KA readback; EXP_DETECT_N | 7/2/2 = **28** |
| CC-13 | Expansion 0 V terminal loose → coil return through J_EXP | header overheating on repeated pulses | 5 | 3 | 7 | 105 | 5 × 0 V pins; install torque rule; EVT test; [proposal: Expansion 0 V sense via TCA6416A divider — schematic review] | 5/2/6 = 60 |
| CC-14 | **Power lost during NVS write** | torn record | 6 | 4 | 2 | 48 | dual copy + CRC + sequence; ESP-IDF NVS entry atomicity; one torn copy → other copy used; both bad → LOCKED | 6/4/1 = 24 |
| CC-15 | **NVS corruption** (flash wear, bad write) | lost TRIP record → unauthorised re-arm | 7 | 2 | 3 | 42 | CRC fail = LOCKED (fail-locked); separate safety partition, low write rate (events only) | 7/2/2 = 28 |
| CC-16 | **Factory reset** used to bypass a lock | lock lost | 7 | 4 | 3 | 84 | safety partition survives factory reset; factory reset ends LOCKED | 7/1/2 = 14 |
| CC-17 | **Fault reset** issued while the cause persists | repeated stress, re-trip cycling | 6 | 4 | 3 | 72 | FAULT_N gate + supervised re-test + 3-trip service lock; authenticated, logged | 6/2/2 = 24 |
| CC-18 | **Fault during start-up blanking** (4.7 ms) | masked trip | 6 | 3 | 4 | 72 | all CMD = 0 during blanking; THER latch keeps a real short reported after blanking; re-test window per channel | 6/2/2 = 24 |
| CC-19 | ARMED record written but power lost (normal outage) | room LOCKED after a long outage beyond hold-up | 4 (availability) | 3 | 1 | 12 | 470 µF hold-up for DISARMED_POWERFAIL; local button release; **availability cost accepted for EVT per D2/D3** | 12 |
| CC-20 | KA_KILL GPIO fails | slower stop (t_W instead of immediate) | 4 | 2 | 6 | 48 | t_W bound still holds; boot proof test can include KA_KILL [schematic review] | 4/2/3 = 24 |
- CC-1 … CC-9, CC-11, CC-12 from v5 stay valid. CC-1 additionally covered by the boot CLR proof test (§2.2).

## 9. Budgets after C6
- **GPIO:** v5 28 + KA_KILL_N (GPIO37) = **29 used, 1 spare (GPIO36)**. DIAG_EN tied high (no GPIO): off-state open-load false trips are prevented by the readback divider pull-down (§4).
- **TCA9555 (0x24) 16/16:** keycard, DI1–4, OUT1–4 readback, KA_EN1, KA_EN2, PG_24V, SFL_OK, rail readback, service button, **IN_ANY** (replaces PG_3V3 readback; the 3V3 reset is also visible as the ESP32 reset cause).
- **TCA6416A (0x20) 12/16:** OUT5–8 CMD 4, readback 4, rail readback, KA_EN1x, KA_EN2x, IN_ANY_x.
- **Cost (D9, accepted $20.70 for EVT):** buck −$0.23 (LMR51610 vs AP63203 estimate); dual MOSFET +$0.15 vs single; KA_PULSE gate, KA_KILL, IN_ANY diodes, TVS, fuse ≈ +$0.15 → **Core ≈ $20.8** [estimate]. Expansion + own J_PWR_EXP protection, 2 monostables, dual MOSFET ≈ +$1.2 → **≈ $10.8**.
- **Power:** see v5 §5.6; RoomBus bus supply changes the PSU size (see RoomBus reconciliation file, RB-04).

## 10. Conditional schematic gate (D11)
Schematic capture may start on this branch now, with these items to be closed **inside the schematic review** (not as new drafts):
| # | Item | Owner |
|---|---|---|
| S1 | RoomBus 24 V bus supply via eFuse (RB-04) — **approved by PO 2026-12-21** (Building Bus brief); MPN at schematic | Claude |
| S2 | Board-damage-acceptable OVP concept (§5.4) | Reviewer |
| S3 | Residual stuck-high pulse windows (§6) | Reviewer |
| S4 | [VERIFY] items: TPS4H160 fault-report delay, DMPH6050SSD SOA Fig. 12, header pulse rating, hold-up time, fuse MPN | Claude (schematic review) |
| S5 | O3 contactor coil data (CHINT inquiry still not sent) — affects R_CL and PSU only | Product Owner |
| S6 | Native USB: no VBUS back-feed into 3V3 when 24 V is absent (RoomBus V1 P10) | Claude (schematic) |
| S7 | External MCU watchdog yes/no (RoomBus V1 RB-05) | Reviewer |
| S8 | DI count 5 vs V1's 8 (RB-03); RoomBus ↔ server topology (RB-06) | Product Owner |
