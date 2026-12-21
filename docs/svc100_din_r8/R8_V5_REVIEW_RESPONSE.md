# SVC Family R8 — Draft v5: response to Independent Review of `3cb7b4a` (ACCEPT WITH CHANGES)

> **Superseded in part by `R8_SCH_CORRECTIONS_C6.md`** (review of `a66545a`): SFL power-on = INHIBIT, Expansion armed by pulse lines, TCA6416A RESET# not on KA, no coil current through J_EXP, back-to-back rail MOSFET, MPNs, NVS safety records. RoomBus: `R8_ROOMBUS_V1_RECONCILIATION.md`.

**Status:** DRAFT v5, 2026-12-21. Branch `hardware/svc100-din-r8-claude`. Baseline `3cb7b4a`.
- This file holds the v5 changes. `R8_ARCHITECTURE_DECISIONS.md` (v4) stays the base; where they differ, **this file wins**.
- R7I stays the frozen reference and is not modified. **PCB fabrication: NO-GO. Energizing: NO-GO. No production tag.**
- Priority (reviewer): **Safety is mandatory**, then Time to Market, then EVT 5 units.
- Notation as v4: [APPROVED] reviewer/PO decision · [PROPOSED] Claude · [VERIFY] datasheet/bench check before or during schematic · [ASSUMPTION] value used only until real data arrives.
- Nothing in this file is a safety approval. CAD/AI analysis is not an independent safety review.

## 0. Review items → where answered
| # | Reviewer item | Status | Section |
|---|---|---|---|
| 1 | TPS4H160BQPWPRQ1 baseline for Core and Expansion | [APPROVED] recorded | §1 |
| 2 | THER = HIGH (latch-off) + System Fault Latch not cleared by command toggle or unauthorised reboot | **Designed** | §2 |
| 3 | Logic inhibit + rail cut-off; fix RV4-01…RV4-06; FMEA of common-cause failures | FMEA **done** §4; design changes C5-01…C5-08 §3. **RV4-01…06: text not received — cannot be closed yet** | §3, §4, §11 |
| 4 | Current limit, total current, MOSFET SOA, inductive energy, connector rating, PSU derating | **Done** (with [ASSUMPTION] for the contactor coil until O3) | §5 |
| 5 | Startup sequencing KA_EN / TCA6416A RESET / readback / driver diagnostics; no deadlock, no false fault | **Done** | §6 |
| 6 | Handoff v2 still says TCA9555 for OUT5–8 → TCA6416A; brown-out is hardware-first | **Fixed** (handoff v3) | handoff |
| 7–8 | RoomBus V1 (SVC-200-development-starter.zip, 2026-12-15) is the reconciliation baseline; not Modbus RTU; RCU = Master per room | Decision recorded. **Files not available to Claude** → reconciliation open | §7 |
| 9 | Codex: Bus Manager, RoomBus codec, event queue, ACK/dedup, drivers now; no final pin hard-coding | Handoff v3 | handoff |
| 10 | Field Bus A/B: Modbus RTU or tested proprietary | unchanged | v4 §10 |
| 11 | GPIO count, I²C addresses, power sequencing, current budget | **Done** | §5, §6, §8 |
| 12 | Core $18–20; single-side SMT | **Re-costed** | §9 |
| 13 | Start schematic when corrections are answered; no new functions | Gate in §11 | §11 |

---

## 1. Output driver baseline [APPROVED]
**TPS4H160BQPWPRQ1** (LCSC C471053) on Core (OUT1–4) and Expansion (OUT5–8). Facts used below (TI SLVSCV8E):
- 165 mΩ @25 °C, **280 mΩ @150 °C**; nominal DC load 0–2.5 A/ch; RθJA 32.7 °C/W.
- External current limit **I_CL = 2500 × 0.8 V / R_CL**; accuracy ±15 % (0.5–7 A), ±20 % (≥ 0.25 A). Under thermal shutdown the limit drops to 70 % of the setting.
- VDS clamp 50–70 V. **Single-pulse inductive switch-off energy: 40 mJ abs max, single channel** (13.5 V, 8 mH, TJ 150 °C).
- VS 4–40 V recommended, 48 V abs max (< 400 ms). UVLO rising 3.5–4.0 V.
- INx/THER/SEL/SEH internal pull-downs 100–250 kΩ; VIH 2 V.
- **THER high = latch-off; the latch clears when the related INx toggles.** THER low = auto-retry.
- B version: one global open-drain **FAULT**; CS (K = 300) muxed by SEL/SEH.
- Loss of supply → outputs off; **for inductive loads the datasheet asks for a GND network or a freewheeling diode** (this drives C5-03).

## 2. THER = HIGH + System Fault Latch (SFL) [item 2]
### 2.1 Why the driver latch is not enough
THER = HIGH latches the channel off, **but the latch clears when INx toggles**. INx = OUTx_CMD AND KA_EN, so a command OFF→ON, a KA drop or a reboot would clear it. The reviewer requires a latch that survives those. Hence a separate board-level **System Fault Latch**.

### 2.2 Design [PROPOSED]
```
 OUT_FAULT_N (wired-OR, open-drain, Core + Expansion TPS4H160B FAULT, 10 k to 3V3)
        │ inverted
        ▼
 FAULT_QUAL = FAULT AND KA_EN_DLY            (blanking — see §6; gate A of 74LVC2G08 + RC 4.7 ms + Schmitt 74LVC1G17)
        │
        ▼ async CLR_N (fault sets the latch to "tripped")
 SFL: 74LVC1G74 D-flip-flop   Q = SFL_OK (1 = healthy, 0 = tripped)
        CLR_N = NOT FAULT_QUAL                       → Q = 0 (tripped)
        PRE_N = NOT CLEAR_REQ                        → Q = 1 (healthy)
        CLEAR_REQ = (FLT_CLR AND FAULT_N_high)  OR  power-on pulse from TLV803 (gate B of 74LVC2G08 + diode-OR)
        │
        ├─► SFL_OK joins the wired-AND on both 74LVC1G123 CLR inputs (with PG_3V3, PG_24V) → KA_EN = 0 → both OFF paths
        └─► SFL_OK → TCA9555 input (state readback)
```
- **Set:** any qualified driver fault (short, overload with thermal latch) sets SFL → KA_EN cleared → path 1 (AND) and path 2 (rail cut) both OFF, **all channels on that board pair**.
- **Not cleared by:** command toggle (no path from OUTx_CMD to the latch), firmware reboot / WDT / OTA / esp_restart (3V3 stays up, the D-FF keeps state), KA_ARM activity (SFL is inside the monostable CLR, which overrides triggering).
- **Cleared only by:**
  1. an **authorised reset**: GPIO35 FLT_CLR pulse, issued by firmware only after (a) a local service-button press (TCA9555 input, debounced, held ≥ 2 s) **or** (b) an authenticated, role-checked remote "fault reset" command; and (c) the fault cause no longer present (FAULT_N high with outputs off);
  2. a **3V3 power-on** (TLV803 releases → power-on default = clear, otherwise the board could never start: see §6 deadlock D1).
- **Power cycle:** the hardware latch does not survive loss of 3V3. Firmware therefore stores the SFL event in **NVS** and refuses to arm KA after boot until an authorised reset (rule FW-SFL-2 in handoff). This is the reviewer's "reboot without authorisation" case for a full power cycle. [Reviewer to confirm that NVS persistence is acceptable for the power-cycle case, or whether a non-volatile hardware latch is required.]
- Cost: 74LVC1G74 + 74LVC2G08 + 74LVC1G17 + RC ≈ $0.17. GPIO: +1 (GPIO35). TCA9555 inputs: +1.
- **No set/clear conflict:** a 74LVC1G74 with PRE_N and CLR_N both low drives Q and Q_N high (= "healthy"). This cannot happen here: a clear request is gated by FAULT_N high (no raw fault), and while SFL is tripped KA is off so FAULT_QUAL is 0. A clear is therefore refused in hardware while the driver still reports a fault.
- **Glitch immunity:** FLT_CLR (GPIO35) has a 100 k pull-down and an RC (≈ 1 ms) so boot glitches or a floating pin during reset cannot clear the latch; firmware drives a ≥ 10 ms pulse. GPIO35 is not a strapping pin.
- THER pin tied to **3V3 via 10 k** (not left to the internal pull-down, which would give auto-retry).
- Granularity: one SFL per board pair (global FAULT on B version). Per-channel latching would need the A version (ST1–4; JLC stock 3 pcs) and 4 latches — **not proposed for EVT**.

## 3. Design changes in v5 (C5-xx) [PROPOSED]
| ID | Change | Reason |
|---|---|---|
| C5-01 | **SFL** added (§2); THER = HIGH via 10 k to 3V3 | item 2 |
| C5-02 | **Path 2 split per board:** Core rail P-MOS feeds Core OUT1–4 only. Expansion gets **its own** rail P-MOS driven by KA_EN (J_EXP pin 9). J_EXP pin 2 `24V_OUT_SW` → **`24V_RAIL` (second pin, paralleled with pin 1)** | halves the pulse current in each P-MOS; removes a single P-MOS carrying 8 channels; lowers connector current (§5.4) |
| C5-03 | **Freewheel diode per output** (OUT → 0 V, cathode at OUT; SS16/SS110-class 60–100 V Schottky or ES1D, ≥ 1 A, [VERIFY]) | coil energy can exceed 40 mJ (§5.3); rail cut-off (path 2) = loss of supply, for which TI requires a freewheel path |
| C5-04 | **Second monostable for path 2:** path 1 uses KA_EN1 (74LVC1G123 #1), path 2 uses KA_EN2 (74LVC1G123 #2, separate package), both triggered by KA_ARM, both cleared by the same CLR (PG_3V3, PG_24V, SFL_OK) | removes the KA_EN single-net common cause (FMEA CC-1) |
| C5-05 | **Rail readback:** 24V_OUT_SW (Core) → divider → TCA9555 input. Expansion rail → TCA6416A input | detects a shorted rail P-MOS (CC-3) |
| C5-06 | P-MOS gate: 12 V Zener + resistor divider so V_GS stays within ±20 V at 24 V + transients; **pull-up gate-source 10 k** → OFF by default | VGS rating; fail-safe OFF |
| C5-07 | Pull-downs on all KA_EN inputs on the Expansion (KA_EN open = OFF); 100 k on every AND input; INx internal pull-down kept | connector unplugged or broken = OFF |
| C5-08 | I²C addresses fixed (§8): TCA9555 **0x24**, TCA6416A **0x20**, PCF85063A **0x51** | item 11; TCA9555 and TCA6416A both default to 0x20 → conflict |

## 4. FMEA — common-cause failures of the two OFF paths [item 3]
Scope: failures that could defeat **both** path 1 (logic AND) and path 2 (rail cut) at once, plus key single faults. S = severity (1–10), O = occurrence (1–10, estimate), D = detection (1–10, 10 = undetectable). RPN = S×O×D. Ratings are engineering estimates for review, not field data.

| ID | Failure / cause | Effect | S | O | D | RPN | Mitigation (v5) | S/O/D after | RPN after |
|---|---|---|---|---|---|---|---|---|---|
| CC-1 | **KA_EN single net stuck high** (1G123 failure, short to 3V3, solder bridge) | both paths stay enabled; keep-alive lost | 8 | 3 | 7 | 168 | **C5-04** two monostables in separate packages; KA_EN1/KA_EN2 readback to TCA9555; mismatch → SFL via firmware + alarm | 8/2/3 | 48 |
| CC-2 | **Shared CLR network** fault (wired-AND open, pull-up stuck high) | UV / 3V3 / SFL no longer clear KA | 8 | 2 | 7 | 112 | PG_24V and PG_3V3 also read back on TCA9555; ICT/EVT test injects UV and checks KA drops; CLR pull-up is the only shared part — keep it short, on top layer | 8/2/4 | 64 |
| CC-3 | Rail P-MOS shorted D-S **and** AND gate / INx stuck high (double fault) | output ON without KA | 8 | 2 | 6 | 96 | **C5-05** rail readback: rail on while KA off → alarm + SFL; per-output readback mismatch → stop KA | 8/2/3 | 48 |
| CC-4 | **Firmware toggles KA_ARM while the control loop is broken** (systematic SW fault) | KA held although unhealthy | 7 | 3 | 6 | 126 | KA_ARM only from the supervisor task after all checks in that cycle; no LEDC/RMT/timer; code review + host unit test of the supervisor; independent TWDT | 7/2/4 | 56 |
| CC-5 | **3V3 overvoltage** (buck failure) damages ESP32, logic and expander together | unpredictable logic | 8 | 2 | 5 | 80 | TLV803 only detects UV → add **3V3 OVP: TVS/zener crowbar 3.9 V + PTC/fuse on buck output** [VERIFY]; driver inputs tolerate 0–5 V; most logic parts are 5.5 V tolerant | 8/1/5 | 40 |
| CC-6 | **Loss of board 0 V** (terminal loose) | logic floats; TPS4H160 loss-of-GND | 7 | 3 | 4 | 84 | TPS4H160: outputs shut down on loss of GND (datasheet). Two 0 V pins on J_PWR; 0 V terminal torque in install guide | 7/2/4 | 56 |
| CC-7 | **Inductive kick at rail cut-off** exceeds 40 mJ / clamp stress, or negative OUT spike disturbs logic | driver damage → possible ON failure | 8 | 5 | 5 | 200 | **C5-03** freewheel diode per output; energy then dissipated in coil resistance, not the clamp | 8/2/3 | 48 |
| CC-8 | **Brown-out cycling** (coil inrush pulls 24 V below UV → KA drops → coils drop → 24 V recovers → re-arm…) | chatter | 6 | 4 | 3 | 72 | PG_24V hysteresis ≥ 1.5 V; firmware re-arm back-off (≥ 2 s, max 3 tries, then SFL); PSU sized for inrush (§5.5) | 6/2/3 | 36 |
| CC-9 | **TPS4H160 die fault** VS–OUT short (all 4 channels one IC) | outputs ON | 8 | 2 | 4 | 64 | path 2 still cuts VS (rail switch is a separate part); readback mismatch → stop KA | 8/2/3 | 48 |
| CC-10 | **J_EXP connector damage**: KA_EN pin open or shorted to 3V3 | Expansion outputs uncontrolled | 7 | 3 | 5 | 105 | open: C5-07 pull-down → OFF. Short to 3V3: Expansion readback mismatch → Core stops KA (Expansion AND + rail both follow KA_EN, so readback catches it); EXP_DETECT_N; hot-plug forbidden | 7/2/4 | 56 |
| CC-11 | **Short OUT → external 24 V** (wiring error) | coil ON, board cannot prevent | 8 | 3 | 5 | 120 | not preventable on board (v4 row 13). Install rule: separate coil return, labelled terminals; readback shows ON while command OFF → alarm | 8/2/5 | 80 |
| CC-12 | **ESD/surge on field wiring couples into both paths** | latch-up / reset | 6 | 3 | 4 | 72 | output TVS (driver clamp + freewheel), field-side series R on readback dividers, layout separation; EVT ESD/EFT test before any field use | 6/2/4 | 48 |

Residual items for the independent safety reviewer: CC-11 (installation), CC-5 OVP part choice, and whether NVS persistence (§2.2) is acceptable.

## 5. Current, SOA, inductive energy, connectors, PSU [items 4, 11]
### 5.1 Coil loads
| Load | Coil | Steady current | Inrush | Source |
|---|---|---|---|---|
| B: slim interface relay 24 V DC (Finder 38 class) | ≈ 2.3 kΩ | **10.4 mA** | — (resistive-inductive, ≈ steady) | Finder data (v4 §3) |
| A: modular contactor 24 V AC/DC (CHINT NCH8-Z class) | electronic / conventional | **[ASSUMPTION] 0.25 A hold** | **[ASSUMPTION] ≤ 1.0 A for ≤ 100 ms** | **O3 open — CHINT inquiry not sent** |

### 5.2 Current-limit setting [PROPOSED]
- Requirement: I_CL,min ≥ 1.25 × I_inrush,max **and** I_CL,max ≤ 2.5 A (driver nominal) and ≤ the per-terminal rating.
- With the A-load assumption (1.0 A inrush): I_CL,min ≥ 1.25 A → at −20 % tolerance I_CL,nom ≥ 1.56 A.
- **R_CL = 1.2 kΩ 1 % → I_CL,nom = 1.67 A** (range 1.33–2.0 A at ±20 %). Re-calculate when O3 data arrives.
- If O3 shows inrush > 1.6 A, Option A needs an interface relay (Option B) or a contactor with a lower-inrush coil — the board will not be up-rated beyond 2.5 A/ch.

### 5.3 Inductive energy
- E = ½ L I². Slim relay: L ≈ 1–5 H [ASSUMPTION], I = 10.4 mA → **0.05–0.27 mJ** ≪ 40 mJ.
- Contactor (conventional DC coil): L ≈ 1–3 H [ASSUMPTION], I = 0.25 A → **31–94 mJ** → **may exceed the 40 mJ abs max**, and repetitively.
- **Decision C5-03:** freewheel diode on every output. The driver clamp then carries ≈ 0 energy. Side effect: slower coil release (contactor drop-out a few tens of ms longer) — acceptable for lighting/AC contactors, to be measured in EVT. Diode rating: V_R ≥ 60 V, I_F ≥ 1 A, surge ≥ I_CL,max.

### 5.4 Rail P-MOS SOA and total current (per board after C5-02)
| Case | Current through rail P-MOS | Duration | Requirement |
|---|---|---|---|
| Normal, B loads ×4 | 4 × 10.4 mA = **42 mA** | continuous | trivial |
| Normal, A loads ×4 (assumption) | 4 × 0.25 A = **1.0 A** | continuous | P = I²R ≈ 0.05 W @ 50 mΩ |
| All 4 inrush together (A) | ≤ 4 × 1.0 A = **4 A** | ≤ 100 ms | in SOA at V_DS ≈ 0.2 V |
| **4 outputs shorted at once** | ≤ 4 × 2.0 A = **8 A** (limit max), driver takes the voltage | until driver thermal latch / SFL → KA off (≤ ~1 ms after FAULT, [VERIFY] TPS4H160 fault-reporting delay) | I_DM ≥ 20 A, P-MOS fully on (V_DS ≈ 0.4 V) |
- **P-MOS requirement:** V_DS ≥ −60 V, I_D ≥ −5 A continuous, I_DM ≥ −20 A, R_DS(on) ≤ 50 mΩ @ V_GS −10 V, SO-8/DPAK/PowerPAK-class. SOT-23 SI2319CDS (v4) is **withdrawn**: too small for the 8 A short-circuit pulse. Part to be picked from LCSC stock at schematic [VERIFY SOA curve].
- Switching: the P-MOS turns off with freewheel diodes present, so V_DS stays ≈ 24 V; no avalanche. Gate turn-off slow-down (≥ 10 µs) to limit dI/dt [VERIFY].
- Driver thermal (all 4 on, A loads 0.25 A each): P = 4 × 0.25² × 0.28 Ω = 0.07 W → negligible. At 4 × 1 A: 1.1 W → ΔT ≈ 37 °C (RθJA 32.7). Thermal pad to inner GND plane.

### 5.5 Connectors
| Connector | Worst-case current | Rating needed | Proposal |
|---|---|---|---|
| Output terminal per channel | I_CL,max 2.0 A (short), 0.25 A normal | ≥ 4 A | 5.08 mm screw / pluggable (≥ 10 A class) [VERIFY part] |
| Coil return 0 V (common for 4) | 4 × 2.0 A = 8 A transient, 1 A normal | ≥ 10 A | 2 × 0 V terminals per 4 outputs |
| J_PWR 24 V in | Core logic + field + 4 coils ≈ 1.5 A normal (A) | ≥ 10 A | 5.08 mm 2–4-pole, 2 × 0 V |
| **J_EXP** 2.54 mm, 2 × 9 | Expansion: 4 × 0.25 A + logic ≈ 1.1 A normal; 8 A short pulse is **limited per channel by the driver**, but the 2.54 mm pin is rated ≈ 3 A | ≥ 3 A per pin, 2 pins for 24 V, 3 pins for 0 V | C5-02: pins 1+2 = 24V_RAIL, pins 3, 4, 6, 18 = 0 V. Expansion coil return goes to **Expansion's own 0 V terminals**, then to PSU — not through J_EXP |
| Field ports 24 V (PTC) | 200 mA hold [PROPOSED] | — | PTC 0.2 A hold / 0.4 A trip |

### 5.6 Power budget at 24 V and PSU derating (per SVC-200 = Core + Expansion)
| Consumer | Normal | Peak |
|---|---|---|
| 3V3 logic (ESP32-S3 Wi-Fi 340 mA peak/≈ 80 mA avg, transceivers, expanders) via buck η ≈ 85 % | ≈ 15 mA | ≈ 60 mA |
| Field A + Field B device supply (PTC) | 2 × 100 mA [ASSUMPTION] | 2 × 200 mA |
| RoomBus 24 V | **0** (pass-through only, v4 §9) | 0 |
| 8 coils, Option B (slim relay) | 83 mA | 83 mA |
| 8 coils, Option A (contactor, assumption) | 2.0 A | 8 A for ≤ 100 ms (all at once) |
| **Total, Option B** | **≈ 0.3 A** | **≈ 0.55 A** |
| **Total, Option A** | **≈ 2.2 A** | **≈ 8.5 A / 100 ms** |
- **Derating rule [PROPOSED]:** continuous load ≤ 70 % of PSU rating at the cabinet ambient; peak must stay inside the PSU's peak/overload spec **or** firmware staggers channel turn-on (≥ 150 ms between channels — firmware rule FW-OUT-4) so inrush never coincides.
- Option B: **24 V 15–30 W DIN PSU** is enough (e.g. Mean Well HDR-15-24 / HDR-30-24 class; certified SELV) [VERIFY model/datasheet].
- Option A (assumption): 2.2 A / 0.7 = 3.1 A → **24 V 100 W class** (e.g. HDR-100-24, 3.83 A), with staggered turn-on. Final after O3.
- UV threshold PG_24V ≈ 19 V falling / ≈ 20.5 V rising (≥ 1.5 V hysteresis). Typical coil must-operate is ≥ 80 % of 24 V = 19.2 V, so below ≈ 19 V a coil may not pull in reliably: outputs are not allowed ON there. Coil drop-out voltage is far lower, so UV does not cause a load to drop out by itself — UV cuts KA deliberately. [VERIFY against the chosen relay/contactor datasheets.]

## 6. Startup sequencing, deadlock and false-fault analysis [item 5]
### 6.1 Power-up sequence (Core + Expansion)
| Step | Event | Outputs | Notes |
|---|---|---|---|
| 0 | 24 V applied | OFF | TLV803 holds RESET#; PG_24V low until 24 V > 20.5 V |
| 1 | 3V3 stable, TLV803 releases (≈ 200 ms) | OFF | SFL power-on clear (CLR_N from TLV803); 1G123 ×2 Q = 0; TCA6416A held in reset (RESET# = KA_EN = 0) → its pins are inputs, AND inputs pulled down |
| 2 | ESP32 boots (ROM → app) | OFF | OUTx_CMD GPIO default input + 100 k pull-down |
| 3 | Firmware: I²C init **Core only** (TCA9555 0x24, PCF85063A 0x51) | OFF | read PG_24V, PG_3V3, SFL_OK, KA_EN1/2 = 0, rail readback = 0, output readback = 0. **Any mismatch → do not arm** |
| 4 | Check NVS SFL record | OFF | record present → stay disarmed, wait for authorised reset |
| 5 | Supervisor starts KA_ARM | OFF (CMD = 0) | KA_EN1/2 → 1; rails on; TCA6416A leaves reset |
| 6 | **Blanking 4.7 ms** (KA_EN_DLY) | OFF | TPS4H160 VS ramps from 0; any transient FAULT during ramp is **not** latched (FAULT_QUAL needs KA_EN_DLY) |
| 7 | Init TCA6416A (0x20): output regs = 0, then config = outputs | OFF | **only now** is the expander part of the health check (avoids deadlock D2) |
| 8 | Health checks: readback == command (all 0), FAULT_N high, rail readback = 1 | OFF | failure → stop KA_ARM, back-off 2 s, max 3 tries → SFL record + alarm |
| 9 | Restore outputs by policy, **staggered ≥ 150 ms/channel** | per policy | inrush staggering (§5.6) |

### 6.2 Deadlocks and false faults checked
| ID | Risk | Resolution |
|---|---|---|
| D1 | SFL powers up SET → KA never rises → cannot clear because firmware waits for healthy state | SFL power-on default = clear (TLV803 RESET# → CLR_N). Power-cycle persistence is done in NVS, not hardware |
| D2 | Health check needs TCA6416A I²C OK, but TCA6416A is in reset until KA_EN is high | arm with Core-only checks first (step 3), add the Expansion after KA is up (step 7). If step 7 fails, KA stops → Expansion back in reset → retry with back-off |
| D3 | FAULT asserted while VS = 0 (rail off) or during VS ramp → false SFL | FAULT_QUAL = FAULT AND KA_EN_DLY (4.7 ms RC + Schmitt) — faults are ignored while rails are off or ramping. [VERIFY TPS4H160 FAULT behaviour under UVLO / loss of supply in datasheet fault table 7-2] |
| D4 | Open-load (off-state) diagnostic reports FAULT with outputs OFF and no load wired → false SFL | DIAG_EN: tied **high** (needed for FAULT). Open-load-in-off-state detection needs an external pull-up; **none fitted** → no off-state open-load report. [VERIFY in table 7-2 that on-state open-load is not reported as FAULT for a 10 mA slim-relay coil; if it is, set DIAG_EN by GPIO36 only after the channel has been ON ≥ 50 ms] |
| D5 | Readback during the 50–90 µs driver delay reads mismatch → false stop | firmware compares readback ≥ 5 ms after a command change (handoff FW-OUT-3) |
| D6 | Brown-out chatter (CC-8) | hysteresis + back-off + stagger |
| D7 | KA_EN1 vs KA_EN2 timing skew (two monostables) | both cleared by the same CLR; supervisor checks both high before step 7 and both equal each cycle |
| D8 | Freewheel diode keeps the readback high for a few ms after OFF | readback settle window 20 ms after OFF (FW-OUT-3) |

### 6.3 Brown-out is hardware-first [item 6]
PG_24V (UV supervisor) and PG_3V3 (TLV803) clear both monostables in hardware (v4 §6.2, unchanged). Firmware V24_SENSE only reports and logs; it is **not** the protection.

## 7. RoomBus V1 reconciliation [items 7, 8]
- **[APPROVED]** CNX RoomBus V1 (SVC-200-development-starter.zip, 2026-12-15: `docs/02-roombus.md`, `prototype/roombus.py`, `tests/test_roombus.py`; reviewer re-ran tests: 9/9 PASS) is the **baseline**. **Modbus RTU will not replace RoomBus.** The v3 §4.4 Modbus-RTU link proposal for RoomBus is **withdrawn**.
- **[APPROVED]** **RCU = Master of each room's RoomBus**, as in the original architecture.
- **Not yet done:** Claude does not have the zip. Searched: the svc-100 folder on the Mac, `~/Downloads` (read-only, granted today), the GitHub repo (all branches), the session uploads, past chats. **Needed: attach the zip or give its path.**
- Hardware items to check against `02-roombus.md` once received: baud rate and line settings, master-end termination/bias (our DIP-selectable 120 Ω + bias fits a master end), turnaround/DE timing vs THVD2410, cable/power pins vs v4 §9 (24 V pass-through), which board is the RCU (SVC-200? SVC-100 alone?), node count/address range.
- Until then the RoomBus link layer stays behind its interface; the physical layer (v4) is unaffected.

## 8. GPIO, I²C and supervisory budget v5 [item 11]
### 8.1 GPIO (ESP32-S3-WROOM-1-N8; GPIO 35–37 free because N8 has no octal PSRAM)
| Change vs v4 | GPIO |
|---|---|
| FLT_CLR (SFL authorised clear pulse) | **35** (new) |
| DIAG_EN late-enable (only if D4 verification requires it) | 36 (reserved, not fitted by default) |
| **Total** | **28 used, 2 spare (36, 37)** — 1 spare if D4 needs GPIO36 |

### 8.2 Core TCA9555 (0x24) inputs/outputs (16)
keycard 1 · wall DI 4 · output readback OUT1–4 4 · KA_EN1 1 · KA_EN2 1 · PG_24V 1 · PG_3V3 1 · SFL_OK 1 · rail readback 1 · service button 1 = **16 / 16 used, 0 spare.**
- Consequence: no spare expander pin on the Core. If one more is needed, PG_3V3 readback can be dropped (it is also the ESP32 reset cause) → 1 spare.

### 8.3 Expansion TCA6416A (0x20)
OUT5–8 command 4 · OUT5–8 readback 4 · rail readback 1 · = 9 / 16, **7 spare**.

### 8.4 I²C bus
| Device | Address | Board |
|---|---|---|
| TCA6416A | 0x20 (ADDR = 0) | Expansion |
| TCA9555 | 0x24 (A2 = 1, A1 = A0 = 0) | Core |
| PCF85063A | 0x51 (fixed) | Core |
- 100 kHz. Pull-ups 4.7 kΩ on the Core only (Expansion DNP). Bus-clear (9 SCL) supported via the ESP32 I²C pins in firmware.

## 9. Cost and single-side SMT [item 12]
| Delta vs v4 Core ($19.8) | $ |
|---|---|
| SFL logic (1G74 + 2G08 + 1G17 + RC) | +0.17 |
| Second 74LVC1G123 (C5-04) | +0.29 |
| Rail P-MOS SOT-23 → SO-8/DPAK class, Zener/divider (C5-06) | +0.20 |
| 4 freewheel diodes (C5-03) | +0.12 |
| Rail readback divider, 3V3 OVP (TVS + PTC) | +0.10 |
| **Core estimate v5** | **≈ $20.7** |
- **$0.7 above the $20 ceiling.** Options to recover [PROPOSED, for PO decision]:
  1. fixed screw terminals instead of pluggable on outputs (−$0.5 to −$0.8, v4 risk item);
  2. PCB 4-layer at 70 × 55 mm after placement (−$0.2);
  3. RTC supercap → smaller cap / CR1220 holder DNP (−$0.2).
  With (1)+(2) the Core is back to **≈ $19.8–20.0**. Safety items are not removed to meet cost.
- Expansion v5: + SFL share (none — SFL lives on Core) + own P-MOS + 4 diodes ≈ +$0.4 → **≈ $9.6**.
- **Single-side assembly:** all SMT on top on both boards; THT terminals and J_EXP on top, hand/selective-soldered. No bottom-side parts. EVT 5-unit estimates from v4 §14.3 stay valid (± $5).

## 10. Codex handoff
`R8_CODEX_HANDOFF_BUS_MANAGER.md` v3: TCA9555 → TCA6416A for OUT5–8, hardware-first brown-out, SFL rules, startup sequence, RoomBus V1 codec/event queue/ACK/dedup, RCU master, pin map via board-config only.

## 11. Gate to start schematic [item 13]
Schematic development starts on this branch when **all** of:
1. **RV4-01…RV4-06 closed** — the review text with these six items was not in the message Claude received. Needed: the RV4 list (paste or file).
2. RoomBus V1 hardware check §7 done — needs the zip.
3. Reviewer accepts SFL §2 (incl. the NVS power-cycle question) and FMEA §4.
4. Rail P-MOS and freewheel diode picked from LCSC stock with SOA/rating evidence.
5. O3 (contactor coil data) — not blocking schematic (R_CL is one resistor), **blocking** the Option A current-limit and PSU sizing.

No new functions are added in v5; every change above is a safety correction or a budget fix.

## 12. Open items (v5)
| # | Item | Owner |
|---|---|---|
| O1 | RoomBus V1 zip to Claude (§7) | Product Owner |
| O3 | NCH8-Z coil data (CHINT inquiry not sent) | Product Owner |
| O4 | AP63203 alternate (stock) | Claude |
| O5 | 24 V UV supervisor part (≈19/20.5 V) | Claude |
| O6 | ~~THER mode~~ → **closed: THER = HIGH** [APPROVED] | — |
| O9 | RV4-01…06 text | Reviewer / Product Owner |
| O10 | Rail P-MOS, freewheel diode, 3V3 OVP parts with stock | Claude |
| O11 | Core cost recovery option (§9) | Product Owner |
| O12 | NVS persistence acceptable for SFL over power cycle? | Reviewer |
