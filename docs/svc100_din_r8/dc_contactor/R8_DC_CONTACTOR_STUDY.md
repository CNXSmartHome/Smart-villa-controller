# R8 RD-A16 — DC contactor direct drive and system-cost study

**Status:** study only, before any ECO. Canonical, schematic baseline and firmware are unchanged. No order, no RFQ, no PCB, no energizing.
PCB fabrication / energization / production release = **NO-GO**. Evidence class per CNX-RSC-001 §7: every contactor below is **Candidate** or **Not Verified** — nothing is Verified, Qualified or Approved.
Origin: PO field experience — AC-coil contactors hum and run warm when energized continuously.
Calculator: `dc_contactor_calc.py` → `dc_contactor_calc.out`.

## PO decision (2026-12-23 20:22)
- The contactor cost comparison (§4–§5) is **closed / not used for decisions**: CNX will buy several brands according to stock, so no single brand or price can be specified.
- Requirement is "works and is acceptable" → the product spec defines an **acceptance envelope** (§9) that any brand must meet, instead of an approved brand. No single-brand AVL entry for contactors.

## 0. Summary
1. **The SVC board already supports direct drive.** R8 decision R3 sized every channel for "Load A" (24 V DC or AC/DC contactor coil): TPS4H160B current limit 1.33–2.0 A (R_CL 1.2 k), SS110 freewheel per output, THER = latch-off, readback divider per output. Making DC contactors the **standard** needs **no schematic change** and adds **no PCBA cost**. Fail-safe, keep-alive, fault latch and rail inhibit are untouched.
2. **What a DC contactor must meet** to be accepted as the standard (§3): 24 V DC or 24 V AC/DC electronic coil, hold ≤ 2.5 W, pull-in ≤ 1.0 A for ≤ 200 ms, release ≤ 50 ms when its supply is cut, drop-out ≥ 0.1 U_N, continuous duty, IEC/EN 61095 (or 60947-4-1) with a certificate traceable to the exact ordering code, 1 module per 2P 25 A.
3. **No candidate is fully documented yet.** CHINT NCH8-Z and Finder 22.32 publish coil power. ABB ESB-N publishes coil power for ESB40, not yet read for ESB25. CNC YCCH6Z publishes 230 V coil data only. "NewTrend OCT1-25Z" was **not found**; the closest match is **TOMZN TOCT1-25Z**. Inrush profile, coil inductance/electronics and release time with the SVC freewheel diode are missing for every candidate. That is a maker-data request (needs PO approval) plus a bench test after the gate.
4. **System cost:** at the PO ratio C_DC ≈ 2 × C_AC, the switching parts cost ≈ 40 THB/channel less with direct drive. Above ≈ 2.4 × C_AC they cost more. With the PSU included, SVC-100 stays ≈ 40–60 THB per set cheaper, while SVC-200 becomes ≈ 40–60 THB dearer because it needs a 60 W PSU class. The real CN price of the DC contactor decides it — no quote yet (§5).
5. **Cabinet:** direct drive removes the AC hum, uses less DIN width (no 6.2 mm relay per channel) and puts less heat in the cabinet. It needs a larger 24 V PSU: SVC-100 30 W class, SVC-200 60 W class, against 15 W for option B (§6).
6. **SVC-100 Lite ≤ 500 THB controller:** unchanged by this study — the PCBA is identical for A and B. The latest result stays RD-LITE-500 (best case ≈ 546 THB at 500 units without ECO-PWR-1). §7 lists the IC-count options and does not count any saving twice.
7. Recommendation (§8): adopt **24 V DC / AC-DC electronic-coil modular contactors as the preferred installation** in the product spec and installer guide, keep option B as the alternative, and run the maker-data request plus a qualification bench test before naming an approved part.

## 1. Current SVC output design (baseline A14, native netlist)
| Item | Value | Source |
|---|---|---|
| Driver | TPS4H160BQPWPRQ1: U41 OUT1–4, U45 OUT5–6 (SVC-200) | `reports/a14/a14_svc_pwr_net.xml` |
| Current limit | R_CL 1.2 k → 1.67 A nominal, **1.33–2.0 A** | A2 §8.2 |
| Thermal behaviour | THER pulled high → **latch-off** after thermal shutdown | R78 / R104 |
| Inductive turn-off | **SS110 freewheel diode per output** (D12–D15, D18–D19) | netlist |
| Readback | OUTx → 100 k / 15 k divider → U46 / U47 | netlist |
| Rail inhibit | DMPH6050 rail switches Q5 (OUT1–4) and Q7 (OUT5–6) cut 24V_OUT_SW, independent of the driver inputs | A3 ECO, A8 |
| 24 V input fuse | F1 JFC1206-1450FS 4.5 A — **PWR-1 open** (sized against an assumed 0.5 A/ch hold) | A2 §8.3 |
| Firmware | FW-OUT-4: restore / turn-on staggered ≥ 150 ms between channels | Bus Manager handoff |

## 2. Candidates (CNX-RSC-001 order: CN/Asia first, global reference)
| Candidate | Exact ordering code to confirm | Coil | Published coil data | Certificates found | Width | Status |
|---|---|---|---|---|---|---|
| **CNC Electric YCCH6Z-25/20 24 V AC/DC** | YCCH6Z-25/20 + 24 V AC/DC code (maker catalogue) | AC/DC, 12–230 V options | 230 V AC coil only (≈ 2.0–2.1 VA, 2P 16–32 A); **no 24 V data** | IEC/EN 61095 named; no CE/CB/TÜV/CCC on the product page | "2 modules" given per model; mm not stated | **Not Verified** |
| **"NewTrend OCT1-25Z"** | not found under this name | — | — | — | — | **Not found** → PO to confirm the maker / ordering code |
| TOMZN TOCT1-25Z DC 24 V (closest match) | TOCT1-25Z-DC-24V-2NO | DC 12 / 24 V | no coil power found; listing claims < 15 dB | CE claimed by sellers only | — | Not Verified |
| **ABB ESB25-20N-01** | 1SAE231111R0120 | 24 V AC/DC, hum-free, integrated overvoltage protection | ESB25 coil power not read (datasheet download); ESB40-20N-01: 5 W DC pull-in and hold, 0.85–1.1 U_C | IEC/EN 60947-4-1, 61095, UL (ESB40 datasheet) | **36 mm (2 modules)** | Candidate (global reference) |
| CHINT NCH8-25Z (NCH8-Z) 24 V AC/DC | NCH8-252/20 AC/DC 24V class (code to confirm) | universal AC/DC | "≤ 2.5 VA (AC) / ≤ 1.2 W (DC)"; no inrush, no release time | IEC/EN 61095, GB 17885, CE | 1 module per 2P (NCH8 family drawing) [VERIFY drawing] | Candidate |
| Finder 22.32.0.024.4320 | 22.32.0.024.4320 | 24 V AC/DC silent coil, varistor | 2 VA / 2.2 W, operate 0.8–1.1 U_N, hold 0.4 U_N, drop-out 0.1 U_N, operate/release 30/20 ms | Finder datasheet; RS lists EU approvals | 17.5 mm | Candidate (EU reference, expensive) |
| Hager ESD/ERD …SDC 24 V DC | ESD425SDC / ERD225SDC | 24 V DC silent | not read | — | — | Reference only |

Not acceptable as the standard without more data: any part without a 24 V coil datasheet, a certificate for the exact code, or a release time.

## 3. Compatibility with TPS4H160B and the safety chain
| Check | Requirement for an approved DC contactor | Status |
|---|---|---|
| Hold current | ≤ 2.5 W → ≤ 0.10 A at 24 V (far below the 1.33 A limit). Also resolves the PWR-1 assumption of 0.5 A/ch **if** the product spec caps the coil at this value | data: NCH8-Z ≤ 1.2 W, Finder 2.2 W, ESB40 5 W (5 W exceeds the cap → ESB40 class not preferred) |
| Pull-in / inrush | Electronic AC/DC coils have an internal rectifier (and often a reservoir capacitor and a pull-in boost). Requirement: peak ≤ 1.0 A for > 1 ms, and total pull-in ≤ 200 ms. A short capacitive spike above 1.33 A only makes the TPS4H160B current-limit for a few µs. Thermal shutdown with THER latch-off is **not** expected for a few-µF reservoir (E ≈ ½CV² ≈ 3 mJ at 10 µF) | **OPEN** — no maker publishes the inrush profile → maker data + bench capture (EVT-14 extension) |
| Inductance / turn-off energy | Pure DC coil: the energy goes into the SS110 freewheel, not into the TPS4H160B clamp. Electronic coil: input is a rectifier, so the freewheel is reverse-biased and does nothing | OK by topology; measured coil L still to record |
| Release time | Safety reaction = SFL trip → rail switch off (µs) → **contactor release**. Freewheel diode: a pure inductive DC coil releases slowly (often several × the datasheet value, which is quoted without a diode). Electronic coils release by their own electronics (Finder 20 ms quoted). Requirement: release ≤ 50 ms with the SVC freewheel fitted; otherwise the contactor is rejected | **OPEN** — measure with the SS110 in circuit |
| Drop-out vs OFF-state voltage | OFF-state OUT voltage must stay below the coil drop-out (Finder 0.1 U_N = 2.4 V). OUT has a 100 k / 15 k divider to GND, and the TPS4H160B OFF leakage is µA-class → mV. OK | OK (desk); confirm with the real coil input impedance |
| Ghost-ON through an internal coil varistor/capacitor | none: no source on OUT when OFF | OK |
| Continuous duty | 100 % ED at 55 °C in a closed consumer unit | per datasheet; EVT-15 temperature test |
| Keep-alive, fault latch, rail inhibit | **unchanged**: the contactor is a load after Q5/Q7 and the TPS4H160B; no part of the SFL / KA / inhibit logic depends on the coil type | OK — no reduction |
| Short / miswire | unchanged: short OUT→GND handled by current limit + latch-off; "short OUT → 24 V = coil ON" stays an FMEA item with the wiring rule | unchanged |
| Simultaneous switching | four or six electronic coils pulling in together = sum of pull-in currents; FW-OUT-4 staggers ≥ 150 ms; the hardware does not depend on it (each channel is limited) | OK; PSU sized for "stagger lost" (§6) |

## 4. Price basis (all [ESTIMATE] unless a listing is named; no quote, no RFQ)
| Item | Basis |
|---|---|
| C_AC 230 V AC modular 2P 25 A | LCSC lists CHINT NCH8-25/20 220/230 V at ≈ $2.85 (≈ 94 THB, out of stock) → 110 THB @5 incl. freight/duty |
| R_S 24 V DC 6.2 mm relay module | 90 THB (generic CN) … 300 THB (Hongfa 41F-1Z-C2-1-24 at a UK distributor, £6.97 @100) |
| C_DC 24 V AC/DC modular 2P 25 A | 220 THB (PO ratio 2 × C_AC) … 520 THB (EU retail of a CN DC 24 V modular, €14.40); Finder 22.32 at RS Thailand 1,499 THB (reference) |
| Labour, option B | 60 THB per channel (PO illustrative) |
| 24 V DIN PSU | 15 W ≈ 350, 30 W ≈ 450, 60 W ≈ 650 THB |
| Volume factors | 1.00 / 0.85 / 0.75 / 0.70 at 5 / 100 / 500 / 1000 sets |

## 5. System cost per set (PCBA excluded — identical for both options)
Tables from `dc_contactor_calc.out` (ranges = low … high price basis):

| SVC-100, 4 ch | 5 | 100 | 500 | 1000 |
|---|---|---|---|---|
| A: DC contactors + 30 W PSU | 1,330–2,530 | 1,130–2,150 | 998–1,898 | 931–1,771 |
| B: relays + AC contactors + labour + 15 W PSU | 1,390–2,230 | 1,182–1,896 | 1,042–1,672 | 973–1,561 |

| SVC-200, 6 ch | 5 | 100 | 500 | 1000 |
|---|---|---|---|---|
| A: DC contactors + 60 W PSU | 1,970–3,770 | 1,674–3,204 | 1,478–2,828 | 1,379–2,639 |
| B: relays + AC contactors + labour + 15 W PSU | 1,910–3,170 | 1,624–2,694 | 1,432–2,378 | 1,337–2,219 |

Like-for-like (both at the low basis), A is cheaper than B for SVC-100 at every quantity, by ≈ 40–60 THB per set. For SVC-200, the larger PSU outweighs the ≈ 40 THB/channel saving at the low basis. Break-even per channel, before the PSU: C_DC ≤ C_AC + R_S + L → **C_DC ≤ 260 THB @5** (≈ 2.4 × C_AC). The decision therefore hinges on a real CN volume price for a 24 V AC/DC modular contactor — **OPEN, needs a quote (PO approval)**.
Not double-counted: the PCBA is identical (Load A sizing exists since R3); no SVC saving is claimed here. The PSU is a system item, never part of PCBA.

## 6. Heat, PSU and DIN space with every output ON
| | SVC-100 A | SVC-100 B | SVC-200 A | SVC-200 B |
|---|---|---|---|---|
| 24 V load, hold | 7.3–11.3 W | 3.8 W | 10.2–16.2 W | 5.0 W |
| 24 V peak, all pull in together (stagger lost) | 22.5 W | 3.8 W | 33.0 W | 5.0 W |
| PSU class (+25 %) | 30 W | 15 W | 60 W | 15 W |
| Cabinet heat (coils + PSU loss) | 8.3–12.8 W | 12.4–16.4 W | 11.6–18.4 W | 17.7–23.7 W |
| DIN width, switching parts | 4 × 18 mm = 72 mm | ≈ 97 mm | 6 × 18 mm = 108 mm | ≈ 145 mm |
| Hum | none | AC coils may hum | none | AC coils may hum |
Inputs: controller 2.5 / 3.0 W [EST, measure on Prototype-5]; DC hold 1.2–2.2 W; worst pull-in 5 W; AC coil hold 2–3 W [EST, NCH8 VA not published]; PSU efficiency 88 %. The SVC-200 RoomBus device budget (up to 1.26 A at 24 V) comes on top in both options.
DIN budget check (PO targets): SVC-100 6M controller + 4 × 1M contactors = 10 M; SVC-200 6M + 6 × 1M = 12 M. Direct drive meets the 12 M target; option B adds ≈ 1.4 M (4 ch) / 2 M (6 ch) of slim relays. ABB ESB25 (2 M each) would break the budget.

## 7. SVC-100 Lite: IC count and single PCB vs 500 THB (item 6) — no new saving claimed
- The contactor choice does not change the Lite PCBA (the driver, limit and freewheel already exist), so no RD-A16 saving is added to RD-LITE-500.
- RD-LITE-500 result stands: dedicated Lite 4-layer single PCB with levers L1–L5 = **$16.54 ≈ 546 THB @500** without ECO-PWR-1, $15.31 @1000, $14.22 @3000. The ≤ 500 THB target is met only at ≈ 3000 units and without the ECO-PWR-1 cost.
- IC-reduction options re-checked under the safety constraints:

| Option | Effect | Allowed? |
|---|---|---|
| U34 + U35 → one SN74LVC2G14 (G1) | −1 IC | yes (only consolidation accepted in RD-COST), already lever L5 |
| U46/U47 → one expander on Lite | U47 carries GND_OK, RAIL_OK, LATCH_OK, PWR_OK, CPU_PRESENT readback | **no** (diagnostics of the safety chain) |
| TPS3700 / TPS3808 merging, 1G74/1G123/1G11 merging into multi-gate parts | changes SFL / keep-alive / OVP timing and thresholds | **no** without a focused review (RD-COST rejected the multi-gate options except G1) |
| Lower TPS4H160B current limit for DC-only coils (cheaper single-channel drivers) | would remove the Load-A margin for other coils | **no** (R3 rule: every channel sized for Load A) |
| RTC option DNP (lever L3) | −1 IC, no offline clock | optional, already counted in RD-LITE-500 |
- Single PCB: the largest Lite lever (B2B removal) needs the CPU_PRESENT redesign RL-R1 — unchanged.

## 8. Recommendation and ECO preparation (not an ECO yet)
1. **Product spec / installer guide (no hardware change):** preferred load = 24 V DC or 24 V AC/DC electronic-coil modular contactor, 1 module, 2P 25 A AC-7a, hold ≤ 2.5 W, release ≤ 50 ms with the SVC freewheel, IEC/EN 61095, continuous duty at 55 °C. Option B (slim relay + AC contactor) stays supported.
2. **PWR-1:** the coil cap in (1) makes option (a) of PWR-1 (limit hold current per channel) viable; the core budget becomes 4 × 0.10 A + RoomBus + AUX + buck. Reviewer to disposition; F1 is not changed here.
3. **Data request (PO approval needed, generic questions only, no project files):** CNC (YCCH6Z-25/20 24 V AC/DC), CHINT (NCH8-25Z 24 V), TOMZN (TOCT1-25Z DC24V), ABB (ESB25-20N-01) — ask for the coil inrush profile, hold power, coil topology (pure DC / rectifier / PWM), internal suppression, release time with an external freewheel, certificates for the exact code, CN volume price at 100/500/1000.
4. **Bench qualification after the gate (not authorized now):** capture inrush and release time on the SVC output with the SS110 fitted; 4/6-channel simultaneous pull-in with the stagger disabled; 1000 h at 55 °C in a closed consumer unit (EVT-15 extension); hum level; 10,000-cycle test (EVT-14 extension).
5. **ECO only if** the bench data breaks a requirement in §3, e.g. if a preferred contactor's release time with the freewheel exceeds 50 ms (then the option is a faster freewheel such as diode + zener, i.e. a focused schematic ECO on the output stage).

## Sources (read 2026-12-23)
- CNC Electric YCCH6Z product page — https://www.cncele.com/ycch6z-acdc-coil-modular-contactor-product/
- CHINT NCH8-Z product page — https://www.chintglobal.com/global/en/products/low-voltage/iec/industrial-control/nch8-z.html
- ABB ESB25-20N-01 listings (Onninen, RS UK 211-1485) and ESB40-20N-01 datasheet (Farnell 4793258)
- Finder 22.32 datasheet — https://cdn.findernet.com/app/uploads/T2232_34TEN.pdf ; RS Thailand 789-2708
- TOMZN TOCT1-25Z listings (AliExpress, Epicentr) ; Heschen CT1-25 DC24V (Domadoo)
- LCSC CHINT NCH8-25/20 220/230V C4254756 ; Hongfa 41F-1Z-C2-1-24 (Rapid) ; Murrelektronik MIRO 6.2 (RS)

## 9. Multi-brand acceptance envelope (replaces brand selection, PO decision 2026-12-23)
Any 24 V DC or 24 V AC/DC modular contactor may be installed on an SVC output if **all** rows hold. The SVC hardware (limit, freewheel, keep-alive, fault latch, inhibit) does not change per brand.

| # | Parameter | Limit | Why | How it is checked |
|---|---|---|---|---|
| E1 | Coil voltage | 24 V DC or 24 V AC/DC on the label | 24 V-only output family | label |
| E2 | Hold power | ≤ 2.5 W per coil | PSU / F1 budget (PWR-1 option a) | datasheet or label; else measure hold current ≤ 0.10 A |
| E3 | Pull-in current | ≤ 1.0 A peak lasting > 1 ms | stays under the TPS4H160B 1.33 A limit | datasheet, else incoming check T-C1 |
| E4 | Release time with the SVC freewheel | ≤ 50 ms | fail-safe reaction time | incoming check T-C2 (first lot of each new brand) |
| E5 | Drop-out | contact opens at ≥ 2.4 V (0.1 U_N) | OFF-state voltage on OUT is mV | datasheet or T-C2 |
| E6 | Contact rating | ≥ the circuit's MCB rating, AC-7a / AC-1 | load | label |
| E7 | Standard | IEC/EN 61095 or IEC/EN 60947-4-1 marked | basic safety of the contactor | label / datasheet |
| E8 | Duty | continuous (100 % ED) at the consumer-unit temperature | heat | datasheet |
| E9 | Width | 1 module per 2P preferred; 2-module parts allowed only if the cabinet layout has room | DIN budget | drawing |
Not allowed on an SVC output: AC-only coils (230 V or 24 V AC-only), latching/impulse relays without a datasheet, and any coil above E2/E3.

### Incoming check per new brand (bench, only after the energizing gate is approved)
- **T-C1 inrush:** 24 V lab supply → SVC output (or a 1.33 A current-limited supply), scope across a 0.1 Ω shunt; peak and duration of the pull-in.
- **T-C2 release:** with the SS110 freewheel across the coil, cut the supply; time from cut to contact open (contact continuity). Pass ≤ 50 ms.
- One sample per brand/model, record in `contactor_register.csv` (brand, model, ordering code, coil type, T-C1, T-C2, date). A brand that fails E3/E4 is not installed on SVC outputs.
Field rule (installer guide): any listed brand that has passed T-C1/T-C2 may be mixed in one cabinet.
