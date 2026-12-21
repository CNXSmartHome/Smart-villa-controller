# R8 Schematic A2 — Verification Record

| | |
|---|---|
| Schematic revision | **R8-SCH-C6-A2** (Core `svc_core.kicad_sch`, Expansion `svc_expansion.kicad_sch`) |
| Baseline accepted by reviewer | ERC checkpoint `7b8ad2d` (A1) |
| Schematic commit | `cdec057` (this record and the BOM are in the following commits) |
| Date | 2026-12-21 |
| Author | Claude (hardware). Firmware owner: Codex — firmware notes are in `R8_CODEX_HANDOFF_BUS_MANAGER.md` §10 only. |
| Status | **Schematic Freeze NOT requested.** Items marked OPEN or PROPOSAL below block freeze. |

**Gates unchanged:** PCB fabrication NO-GO · energizing NO-GO · 230 VAC NO-GO · production tag NO-GO. Nothing in this record is an independent safety review. "PASS (datasheet)" means "consistent with the cited datasheet values by calculation"; it is not bench evidence and does not close a safety gate.

**Result legend:** PASS (datasheet) · PASS (by calculation, bench verify) · OPEN · PROPOSAL (needs focused engineering review before it goes into the schematic) · CHANGED IN A2 (needs focused engineering review — safety-relevant circuitry).

---

## 0. What changed from A1 to A2

| # | Change | Why | Safety-relevant? |
|---|---|---|---|
| C-1 | `IN_ANY` / `IN_ANY_X` pull-down 100 k → **10 k** | TCA9555 has internal 100 kΩ pull-ups on every P-port (SCPS200E §8.3). With 100 k pull-down the node idles at ≈ 1.65 V: undefined input. With 10 k: 3.3·10/(110) = 0.30 V < V_IL. | Yes (wired-OR "any output commanded" readback) → **ER-1** |
| C-2 | SFL PRE̅ gate 74LVC1G00 (NAND2) → **SN74LVC1G10 NAND3**, third input **PG_3V3** | In A1, PRE̅ and CLR̅ could both be low while PG_3V3 was low and FLT_REL high (SN74LVC1G74 SCES794G Table 7-1: both low → Q = Q̅ = H, not stable on release). | Yes (System Fault Latch) → **ER-2** |
| C-3 | 4 × 74LVC1G08 → one **74LVC08APW,118** (Nexperia, C6053) per board + **4.7 kΩ series resistor** on every TPS4H160 INx | TI SLVSCV8E §8.2.1 (p.26): series resistor ≥ 4.7 kΩ on I/O pins for a 3.3 V MCU (limits current in loss-of-GND / reverse cases). | Yes (relay inhibit path) → **ER-3** |
| C-4 | TPS4H160 FAULT: 4.7 kΩ series (DRV_FLT → OUT_FAULT_N) on both boards, pull-up **47 kΩ** on Core only (one shared wired-AND net) | Same TI recommendation. Pull-up sized so that VOL stays low through 2 × 4.7 k in parallel paths: 3.3 V/47 k = 70 µA → 0.33 V across 4.7 k + VOL(FAULT). | Yes → **ER-3** |
| C-5 | TPS26600: library symbol `TPS26600PWP`; **SHDN̅ = PG_24V**; IMON left open; MODE/UVLO/OVP to RTN; RTN = GND (§2) | Reviewer item 2. | Yes (RoomBus feed) → **ER-4** |
| C-6 | Bulk 470 µF → **220 µF/50 V** (VZH221M1HTR-1010) | 470 µF/50 V 10×10 not stocked at JLC; hold-up recalculated (§8.4). | No (hold-up only; firmware power-fail rule updated) |
| C-7 | Fuses: Core F1 **JFC1206-1450FS 4.5 A**, Expansion F1 **JFC1206-1350FS 3.5 A**, buck F2 **0466.500NRHF** | Real MPNs (V-6). See §8.3: Core F1 is **under-rated** → OPEN PWR-1. | Yes (input protection) — value change only to stocked MPNs; rating issue left OPEN for review |
| C-8 | Inductor **FNR6045S220MT** 22 µH, Isat 2 A (footprint `L_Changjiang_FNR6045S`); buck FB **68 k / 22 k**; C_IN 10 µF/50 V 1206 | Stocked parts; FB values are E24 basic parts. | No |
| C-9 | BZT52C12 → **BZT52C12S** (SOD-323, C14643) | Stocked; SOD-123 not needed. | Gate clamp; same voltage |
| C-10 | RTC crystal **CJK08-327680720B20** (7 pF, 2.0 × 1.2 mm); supercap marked **DNP** | §5. | No |
| C-11 | Termination 600 Ω → **604 Ω 1 %** (E96) | 600 is not an E-series value. 604 ∥ 120 = 100.1 Ω. | No |
| C-12 | GPIO3 10 k pull-up to 3V3 | ESP32-S3-WROOM-1 DS v1.8: GPIO3 has no internal pull — "external circuit must drive it" (JTAG-source strap). | No |
| C-13 | 1G123 / 2G08 package **DCT (SSOP-8)** | DCU variant of 1G123 has 3 212 pcs; DCT has 13 260; 2G08 DCT 33 524. | No |
| C-14 | THVD2410 package **DR (SOIC-8)** instead of DRB (VSON-8) | DRB not in JLC stock. Same pinout (SLLSF20B §5). | No |
| C-15 | MPN / Manufacturer / LCSC fields on **every** symbol (gen/partdb.py) | Reviewer item 7. | — |

**ER-1 … ER-4 must be reviewed one by one by the independent reviewer** (rule: "ห้ามเปลี่ยน MAINS, relay inhibit, watchdog, buck และ safety-critical circuitry โดยไม่มี engineering review เฉพาะจุด"). They were made because the reviewer's items 2 and 4 found A1 defects; they are not accepted until that review.

---

## 1. V-1 … V-10

### V-1 — TPS4H160B fault reporting · **PASS (datasheet) with 2 OPEN sub-items**
Source: TI **SLVSCV8E, Rev E (Jun 2025)**.
- Table 7-2 (p.22), version B: FAULT goes low on any fault. Current limit, open load, short to battery, reverse polarity and thermal swing are auto-recovering; with **THER = HIGH** a thermal shutdown latches the channel off until INx is toggled (p.22, p.24; Table 5-1 p.5). This is the behaviour the SFL design assumes.
- Delays (p.8, p.18): current-limit deglitch t_CL(deg) **80–180 µs**; open-load off-state detection t_d(ol,off) **300–800 µs**; hard short response < 1 µs. Worst case FAULT assertion after a short = 180 µs; the SFL then trips in < 50 ns (logic). **Worst-case channel-off latency after FAULT = 180 µs + 2 gate delays.**
- On-state open load is **not reported** (p.23 §7.3.6.2.1). Off-state open load / short-to-battery asserts FAULT while a channel is off. With the 100 k / 15 k readback divider on every output the unloaded off-state output is pulled to 0 V, so no false off-state open-load FAULT is expected → **bench verify (B-1)**.
- **OPEN V-1a:** FAULT state during UVLO (VS < 3.0–3.4 V falling) and on loss of GND is **not specified** (p.25). Design does not rely on it: the rail switch is opened by KA_CLR (PG_24V low at 19.x V, long before VS UVLO), so the driver is de-powered before UVLO. Bench test B-2.
- **OPEN V-1b:** Expansion driver FAULT shares the wired-AND OUT_FAULT_N with Core. If only the Expansion 24 V input browns out, its driver goes to UVLO with FAULT unspecified (see V-1a). Expansion outputs are still OFF (UVLO = outputs off), so this is a diagnostics gap, not a safety gap.

### V-2 — DMPH6050SSD SOA and R_DS(on) · **OPEN (SOA figure not read numerically)**
Source: Diodes **DS38681 Rev.1-2 (Sep 2016)**: V_DSS −60 V, V_GSS ±20 V, I_D −5.2 A (T_A 25 °C), I_DM −35 A (10 µs), E_AS 33 mJ, R_θJA 75 °C/W (1 in² pad), R_DS(on) max 48 mΩ @ −10 V.
- Steady state (a2_calcs.py, R_DS(on) × 1.5 for hot [ESTIMATE]): Q1 reverse-polarity, both halves parallel, 3.46 A → 0.43 W, T_J ≈ 92 °C at 60 °C ambient. Q2 rail switch, back-to-back (series), 2.0 A → 0.58 W, T_J ≈ 103 °C. Both < 150 °C. PASS (by calculation).
- **8 A ≤ 1 ms transient** (4 channels short simultaneously before current limit, 220 µF bulk): Fig. 12 SOA not available as numbers (diodes.com blocks automated fetch). **OPEN** — reviewer or bench (B-3) must read Fig. 12.
- **OPEN V-2b sourcing:** `DMPH6050SSDQ-13` (LCSC C5273044, 1 647 pcs) is **not in the JLC assembly stock** list. Options: JLC global sourcing (adds lead time + fee), or 2 × `DMPH6050SK3Q-13` DPAK (C461102, 3 061 pcs) per function (larger footprint). Decision needed before layout.

### V-3 — 74LVC1G123 pulse width · **OPEN (bench)**
Source: TI **SCES586E (Mar 2024)**. t_W = K·R_ext·C_ext; K is given only as a graph (Fig. 5-6, p.9) that cannot be read reliably as text. With K ≈ 1.0 (typical for C_ext > 1 nF at 3.3 V on this family) t_W ≈ 100 k × 220 nF = **22 ms** (C_ext X7R −20 %… with DC bias at 3.3 V on 25 V 0603 ≈ −5 %; R 1 %): 17–24 ms band [ESTIMATE]. Firmware toggles KA_ARM every 5 ms → ≥ 3.4 × margin at minimum t_W. R_ext ≥ 1 kΩ at V_CC ≥ 3 V met. Bench B-4: measure t_W on 5 boards, cold/hot.

### V-4 — TPS26600 SHDN̅ / IMON / RTN · **PASS (datasheet), CHANGED IN A2 → ER-4** (full analysis in §2)

### V-5 — PCF85063A pinout and 7 pF crystal · **PASS (datasheet)** (§5)

### V-6 — fuses, bulk capacitor, inductor MPNs · **PASS for MPN choice; OPEN PWR-1 for Core F1 rating** (§8.3)

### V-7 — Bus series protection vs passive-PoE miswire · **OPEN (unchanged)**
A 0.2 A/48 V PTC (1206L020/54NR, 0.35–2.7 Ω) in series with SMAJ30CA does not protect against a sustained 48 V passive-PoE miswire: the TVS conducts (V_BR ≈ 33 V) at a current the PTC takes seconds to limit, and the SMA TVS (P_D ≈ 1–3 W steady) overheats. TBU parts are low-stock. Placeholders `F3/F4` (Core) and `F2/F3` (Expansion) stay **TBD** in the BOM. Options for the reviewer: (a) installation rule "no PoE injector on the bus cable" + accept TVS sacrifice, (b) TBU-CA085 class part from global sourcing, (c) 0.1 A PTC + SMBJ30CA (5 W) and accept a bus-port repair. Not decidable from datasheets alone.

### V-8 — THVD2410 · **PASS (datasheet) with 1 OPEN sub-item**
Source: TI **SLLSF20B (Oct 2021)**. Pinout DR/DRB: 1 R, 2 RE̅, 3 DE, 4 D, 5 GND, 6 A, 7 B, 8 VCC — matches the new box symbol. |V_OD| ≥ 1.5 V at 54 Ω (min, over the full VCC range), ≥ 2 V at 100 Ω. Short-circuit current ±250 mA with fold-back < 5 mA above ±25 V. Bus input current unpowered (VCC = 0): +75…125 µA at 12 V, −100…−40 µA at −7 V → with 32 unit loads the bus sees ≤ 4 mA leakage from unpowered nodes. Fail-safe thresholds V_TH+ 40/125/200 mV, V_TH− −200/−125/−40 mV, fail-safe ±40 mV, t_D(OFS) 7–18 µs: open / short / idle bus → R = high.
- **OPEN V-8a:** the 1.5 V min at 54 Ω is specified over VCC 3–5.5 V without a separate 3.3 V curve; the bias/termination network in `R8_BUILDING_BUS_PHY_REVIEW.md` Rev B was computed with 1.5 V and still meets the ≥ 200 mV receiver margin. Bench B-5 at 3.15 V.

### V-9 — footprints vs package drawings, LCSC codes · **PARTLY PASS** (§7)

### V-10 — Expansion 3V3 budget · **PASS (by calculation)** — Expansion draws ≤ 85 mA from Core 3V3 through J_EXP pin 5 (§8.1).

---

## 2. TPS26600 (RoomBus 24 V feed) — reviewer item 2

Source: TI **SLVSDG2G (Dec 2019)**.

| Pin | A2 connection | Datasheet requirement | Result |
|---|---|---|---|
| 7 SHDN̅ | **PG_24V** (TPS3808 open-drain, 10 k pull-up to 3V3) | Low = shutdown and fault-latch reset; enables at ≥ 1 V; falling threshold 0.55–0.94 V; recommended 0–4 V, abs max 62 V; the driver must sink 10 µA at 400 mV. | High = 3.17–3.37 V (≤ 4 V ✓, ≥ 1 V ✓). Low = TPS3808 V_OL ≤ 0.4 V at 1 mA (SBVS050N); pull-up current 0.34 mA → V_OL < 0.4 V < 0.55 V ✓. **PASS (datasheet).** Side effect (wanted): RoomBus power is off until 3V3 is up and the 24 V UV is clear, and is cut at UV (hold-up energy is kept for the MCU). If the buck fails, PG_24V cannot be pulled high → RoomBus feed off (fails safe). |
| 10 IMON | **open** | "May be left floating if not used"; no capacitor. | **PASS (datasheet).** RoomBus current is not measured in R8 (firmware uses FLT̅ only). |
| 8, 17 RTN | **GND** | RTN is the reference for all control pins. **Shorting RTN to GND disables the TPS26600's own reverse-polarity protection**; tie RTN/GND/PowerPAD together only if reverse protection is not needed. | Reverse input polarity is already blocked for the **whole board** by Q1 (DMPH6050SSD P-MOS, gate clamp BZT52C12S) before 24V_RAIL. With RTN = GND the TPS26600 still blocks **reverse current OUT→IN** (comparator −10 mV, 1.5 µs) — that function does not depend on RTN. **PASS (datasheet) on condition that Q1 stays in the design.** If Q1 is ever removed, RTN must move to a separate RTN plane with the TI reverse-protection layout. |
| 9 GND, PowerPAD | GND | PowerPAD to the RTN plane (= GND here). | PASS. |
| 3 UVLO, 5 OVP | RTN | Internal defaults: UVLO 14.25–15.75 V rising; OVP ≈ 32.6 V rising / 30.3 V falling. | Within 24 V SELV band. Board UV (19.x V) acts first. PASS. |
| 6 MODE | RTN | Current-limit **auto-retry**. | Matches RB-04 decision. |
| 11 ILIM | 10 k 1 % | I_LIM ≈ 12 kΩ / R_ILIM → 1.2 A; tolerance scaled from 0.95–1.05 A at 12 k → **1.14–1.26 A**. | ≥ RoomBus 1.0 A budget (RB-04). PASS. |
| 12 dVdT | 22 nF | t_ss ≈ 8·10³ × V_IN × C → 4.2 ms at 24 V | Inrush into the RoomBus cable capacitance limited. PASS. |
| 14 FLT̅ | RB_PWR_FLT → MCU | open-drain | PASS. |
| 4, 13 NC | not connected | NC | PASS. |

---

## 3. 3V3 crowbar (buck high-side short) — reviewer item 3

**Scenario:** LMR51610 high-side switch fails short; 24 V reaches +3V3 through L1 (22 µH, DCR 116 mΩ).

**Clamp values used (not standoff):** Vishay **SMBJ3V3**, doc 88940 (rev 24-Jan-2019): V_BR min 4.1 V at 1 mA; **V_C = 7.3 V at 50 A (10/1000 µs)**; V_C = 10.3 V at 200 A (8/20 µs); P_PPM 600 W. The 3.3 V **standoff** voltage is not used anywhere in this analysis.

**What happens (by calculation):**
1. Current is limited by the source impedance: 24 V − 7.3 V across L1 DCR + F2 (0466.500, cold R ≈ 0.25 Ω [VERIFY]) + PCB → I ≈ 16.7 V / ~0.4 Ω ≈ **40 A peak**, decaying as the PSU current-limits (a 24 V DIN PSU will usually fold back well below this). The TVS holds +3V3 at **≈ 6–7.3 V**.
2. F2 (very fast, 0.5 A) opens. At 10× I_n the 0466 series opens in a few ms [VERIFY against Littelfuse t–I curve, not fetched]. TVS energy for 5 ms at 7.3 V × 40 A ≈ **1.5 J**, which **exceeds** the energy of one rated 10/1000 µs pulse (600 W × ~1.4 ms ≈ 0.8 J). The TVS is therefore expected to be **overstressed and may fail short** — still a safe failure mode (it keeps the rail clamped and F2 still opens), but it is not "survives".
3. During the event all 3V3 parts see **6–7.3 V > ESP32-S3 abs max 3.6 V** and > 74LVC abs max 6.5 V. **Board damage is likely.** This design does not claim the board survives.

**Why the outputs still fail OFF:**
- After F2 opens, +3V3 decays to 0. All gating has pull-downs to the OFF state that do not need a supply: TPS4H160 INx 100 k to GND, rail-switch gate 10 k pull-up to RAIL_S (P-MOS off), NPN base pull-down 100 k, KA_KILL_N 100 k pull-down.
- 24V_RAIL is still present, but with 3V3 gone PG_24V cannot go high → KA_CLR low → monostables cleared → KA_EN = 0 → rail switch open.
- If 3V3 logic is damaged in a way that drives a gate high while 3V3 is still present (during the few ms before F2 opens), outputs could switch for that interval. **This is the residual risk.** It is bounded by F2's opening time. **OPEN CB-1:** bench-test with a deliberate HS short (sacrificial board) is required; datasheet analysis alone cannot close it.

**Result: fails safe by design intent; damage control is "fuse opens, outputs end OFF", not "board survives". Not PASS until bench test CB-1.**

---

## 4. System Fault Latch and keep-alive — reviewer item 4

Logic (Core): SFL = SN74LVC1G74 used as SR latch (CLK and D tied to GND). `SFL_CLR_N = TRIP_OK & PG_3V3`, `TRIP_OK = OUT_FAULT_N | KA_DLY_N`, `SFL_PRE_N = NAND3(FLT_REL_F, OUT_FAULT_N, PG_3V3)`. `KA_CLR = AND3(PG_24V, KA_KILL_N, SFL_OK)` clears both 1G123 monostables; `KA_EN1/2` gate the outputs (74LVC08) and the rail switch. Expansion: its monostables are retriggered only by `KA_PULSE1/2 = KA_ARM & KA_EN1/2` from Core and cleared by the Expansion local POR.

**PRE̅/CLR̅ exclusivity (static):** CLR̅ low needs TRIP_OK low → OUT_FAULT_N low → NAND3 input low → PRE̅ high. When PG_3V3 is low, CLR̅ is low and PRE̅ is high. **PRE̅ and CLR̅ cannot both be low in any static input combination** (proof by the two cases above). Dynamic overlap during an OUT_FAULT_N edge is bounded by the gate-delay skew (a few ns); FLT_REL_F has a 10 k/100 nF filter (τ = 1 ms) and the firmware rule FW-SFL-5 (handoff §10) asserts FLT_REL only after FAULT_N has read high for ≥ 1 ms, so no edge of OUT_FAULT_N can coincide with an active PRE̅ request in normal operation. **PASS (by analysis), ER-2.**

| Case | Core | Expansion | Result |
|---|---|---|---|
| **Brown-out 3V3** (< 2.87–2.99 V, TLV803S SBVS157E) | PG_3V3 low → CLR̅ low → SFL tripped; KA_CLR low → KA_EN1/2 = 0 → outputs and rail OFF. Below 1.1 V the TLV803 output is high-Z (pull-up to the collapsing rail): node follows the rail down; every gate input is pulled to its OFF level by resistors, so no supply is needed for OFF. | Expansion 3V3 is the same rail (J_EXP pin 5): pulses stop (KA_EN = 0 on Core) → monostables time out in t_W ≤ 24 ms; with no supply the INx pull-downs and gate pull-ups hold OFF. | OFF. PASS (by analysis), bench B-6. |
| **Brown-out 24 V** (< 18.4–20.1 V) | PG_24V low → KA_CLR low → outputs OFF; eFuse SHDN̅ low → RoomBus feed OFF; MCU runs on hold-up (§8.4). | Expansion has **no own UV detector**. Its outputs go OFF through Core (pulses stop). If only the Expansion 24 V browns out, its TPS4H160 reaches UVLO → outputs OFF; FAULT behaviour unspecified (V-1b). | OFF. Diagnostic gap noted (V-1b). |
| **MCU reset / hang** | GPIO high-Z: KA_KILL_N 100 k pull-down → KA_CLR low **immediately**; KA_ARM 100 k pull-down → no edges; FLT_REL 100 k pull-down → no PRE. | No pulses → OFF within t_W. | OFF in < 1 µs (Core) / ≤ 24 ms (Expansion). PASS (by analysis). |
| **I2C hang** (bus stuck low) | OUTx_CMD latched in the TCA9555 stay at their last value, but the outputs also need KA_EN, which needs KA_ARM edges. Hardware does **not** know about the I2C hang. Safety depends on firmware rule FW-KA-3 (KA_ARM toggled only by the supervisor that proves I2C read-back every cycle — never by a free-running timer/PWM/RMT). | Same; TCA6416A latches too. | **Depends on firmware rule** (handoff §10 FW-KA-4). OPEN until Codex confirms implementation. |
| **PRE̅ and CLR̅ asserted together** | Impossible statically (above). | No SFL on Expansion. | PASS (by analysis). |
| **Power-up** | 3V3 rising: PG_3V3 low for 120–280 ms (TLV803S td) → SFL forced TRIPPED; KA_KILL_N, KA_ARM, FLT_REL pulled low. 74LVC1G123 has a "glitch-free power-up reset" (SCES586E). | Local POR (RC + 2 × 74LVC1G14) holds TCA6416A RESET̅ and monostable CLR̅ low. | Starts OFF and LOCKED. PASS (by analysis). |

---

## 5. RTC — reviewer item 5 · **PASS (datasheet) with supercap OPEN**

Source: NXP **PCF85063A data sheet Rev 7.3 (14 Jul 2026)**.
- **Pinout** (TSSOP8, PCF85063ATT): 1 OSCI, 2 OSCO, 3 INT̅, 4 VSS, 5 SDA, 6 SCL, 7 CLKOUT, 8 VDD — matches the CNX symbol. PASS.
- **Crystal:** CAP_SEL default 0 = **7 pF** internal load; crystal **CJK08-327680720B20**, C_L = 7 pF, 2.0 × 1.2 mm (C2875269, 1 052 pcs); NXP R_s max 100 kΩ — CJK08 ESR ≤ 70 kΩ [VERIFY vendor sheet]. No external load capacitors (they would pull the frequency). Layout: crystal ≤ 5 mm from pins 1–2, guard ring to VSS. The OS flag stays set until the oscillator is stable (200 ms – 2 s): firmware must not trust time until OS = 0.
- **Supercap:** no 0.22 F/5.5 V part in the JLC stock list. **Proposal:** footprint kept, part **DNP** for EVT; time is invalid after a power loss until NTP or Modbus time sync. Needs **PO/reviewer approval** (OPEN RTC-1). If the supercap is later fitted: 0.22 F from 3.3 V to 1.2 V (oscillator start minimum; keeps time down to 0.9 V) at 450 nA max (Table 40, interface inactive) → (3.3 − 1.2) × 0.22 / 450 nA ≈ **12 days** (supercap self-discharge not included [VERIFY]).
- **Backfeed:** RTC_VDD is fed from +3V3 through BAT54WS (D, C168799). When 3V3 is off, the RTC is supplied from the supercap; SDA/SCL are pulled up to the dead 3V3 rail. NXP gives abs max −0.5…6.5 V on SDA/SCL and shows the input structure in Fig. 24 (not read). If the pins have ESD diodes to VDD, the supercap would feed the dead 3V3 rail through the pull-ups' reverse path — only through 2 × 4.7 k/10 k pull-ups, i.e. **≤ 0.33 mA**, which would drain the supercap in hours. **OPEN RTC-2** (only relevant if the supercap is fitted): read Fig. 24 or bench-measure; mitigation = I2C pull-ups on RTC_VDD side not used / series 1 k.

---

## 6. ERC review (reviewer items 9, 10)

Native KiCad ERC on the Mac (KiCad 10.0), no rule changed, no warning suppressed: **Core 0 errors / 1 warning, Expansion 0 errors / 2 warnings** (was 0 / 12 and 0 / 8 in A1). All three remaining warnings are "symbol doesn't match library copy" for **derived** library symbols (MMBT3904, 2N7002) that the generator flattens; pins are identical; fix planned for A3. Full table: `hardware/kicad/r8_claude/reports/ERC_KiCad_Mac_2026-12-21.md` (third run). Pin-to-net check: Core 235 parts / 153 nets, Expansion 114 / 82, **0 errors**.

---

## 7. Footprints vs manufacturer package drawings (reviewer item 7, V-9)

| Part | Footprint | Package (manufacturer) | Result |
|---|---|---|---|
| TPS4H160BQPWPRQ1 | HTSSOP-28-1EP 4.4×9.7, EP 2.85×5.4 | TI PWP0028V; SLVSCV8E layout example EP ≈ 2.94 × 5.62 | **OPEN FP-1:** EP size differs from TI land-pattern example by ~0.1–0.2 mm. Use TI's PWP0028V land pattern (EP + thermal vias) in A3. |
| TPS26600PWPR | HTSSOP-16-1EP 4.4×5, EP 3.4×5 | TI PWP (HTSSOP-16) | **OPEN FP-2:** confirm EP vs TI mechanical page (not read). |
| SN74LVC1G123DCTR, SN74LVC2G08DCTR | SSOP-8 2.95×2.8 P0.65 | TI DCT (body 2.95 × 2.8, 0.65 mm) | PASS |
| SN74LVC1G74DCUR | VSSOP-8 2.3×2 P0.5 | TI DCU | PASS |
| 1G08/1G14/1G32 (DBV-5), 1G10/1G11 (DBV-6), TPS3808 (DBV-6), LMR51610 (DBV-6) | SOT-23-5/-6 | TI DBV | PASS |
| TLV803SDBZR | SOT-23 (3) | TI DBZ | PASS |
| 74LVC08APW,118 | TSSOP-14 4.4×5 | Nexperia SOT402-1 | PASS |
| TCA9555PWR, TCA6416APWR | TSSOP-24 4.4×7.8 | TI PW | PASS |
| THVD2410DR | SOIC-8 3.9×4.9 | TI D | PASS |
| PCF85063ATT | TSSOP-8 3×3 | NXP SOT505-1 | PASS |
| DMPH6050SSDQ-13 | SOIC-8 | Diodes SO-8 | PASS (footprint); sourcing OPEN (V-2b) |
| CJK08 32.768 kHz | Crystal_SMD_2012 | 2.0 × 1.2 mm | PASS (pad size [VERIFY vendor drawing]) |
| FNR6045S220MT | L_Changjiang_FNR6045S | 6.0 × 6.0 × 4.5 | PASS (KiCad footprint is for this series) |
| VZH221M1HTR-1010 | CP_Elec_10x10 | 10 × 10.2 | PASS |
| JFC1206-xxxxFS, 0466.500 | Fuse_1206 | 1206 | PASS |
| SMBJ*/SMAJ*/SS110 | D_SMB / D_SMA | DO-214AA / AC | PASS |
| BZT52C12S, 1N4148WS, BAT54WS | D_SOD-323 | SOD-323 | PASS |
| USB4105-GF-A-060 | USB_C_Receptacle_GCT_USB4105 | GCT | PASS |
| TS-1187A-B-A-B | SW_Push_1P1T_XKB_TS-1187A | XKB | PASS |
| **DSIC04TSGET** (DIP-4) | SW_DIP_SPSTx04_Slide_6.7x11.72 LowProfile | Kingtek | **OPEN FP-3:** pad geometry not compared. |
| **KF2EDGR-5.08 / DB128V-5.08 / WJ15EDGRC-3.81** | Phoenix MSTBA / MKDS / MC footprints | Kefa / Dinkle-type / Kangnex | **OPEN FP-4:** same pitch, but hole diameter, body outline and header orientation differ from Phoenix. Make CNX footprints from each vendor drawing in A3. |
| J_AUX 2P 5.08 | MSTBA_2,5_2 | — | **OPEN:** LCSC code not chosen. |

---

## 8. Power budget (reviewer item 8) — worst case, `calc/a2_calcs.py`

### 8.1 3V3 (LMR51610, 1.0 A rated)
| Load | mA |
|---|---|
| ESP32-S3 TX peak (DS v1.8: 355 mA) | 355 |
| THVD2410 #1, #2 (I_CC 5.6 mA + driving 2.5 V into 54 Ω) | 2 × 51.9 |
| TCA9555 (standby, inputs low, 100 k internal pull-ups) | 1.8 |
| Logic, supervisors, RTC, pull-ups held low, LEDs, timing | 9.4 |
| **Core subtotal** | **470** |
| Expansion: THVD2410 #3, TCA6416A, logic, pull-ups, IR LED (30 mA [VERIFY head]) | **85** |
| **Total** | **555 mA → 45 % margin** to 1.0 A (ESP32 asks ≥ 0.5 A supply ✓) |

Buck output 68 k/22 k, V_REF 0.8 V ±1.5 %, 1 % resistors: **3.175–3.373 V** (ESP32 3.0–3.6 V ✓; above TLV803S max trip 2.99 V ✓). Inductor ripple at 1.1 MHz [VERIFY switching frequency of the LMR51610X variant], 22 µH −20 %: 141–152 mA → I_pk ≈ 0.73 A < HS current-limit min 1.25 A < I_sat 2 A ✓. 24 V input power ≈ 2.15 W (η 85 % [ESTIMATE]).

### 8.2 Output channels
TPS4H160 R_CL = 1.2 k → I_LIM = 0.8 × 2500 / 1200 = 1.67 A, ±20 % → **1.33–2.0 A** ≥ 1.0 A inrush (Load A, CHINT NCH8 class coil) ✓. Hold current per channel is **not known** until CHINT answers (coil data request still in draft, not sent). The budget below assumes **0.5 A hold per channel** [ASSUMPTION].

### 8.3 24 V input fuse — **OPEN PWR-1**
| Board | Load (A) | Fuse | Usable continuous (75 % × 0.9 at 60 °C [VERIFY derating curve]) | Result |
|---|---|---|---|---|
| Core | 4 × 0.5 + RoomBus 1.26 + J_AUX2 0.2 + buck 0.14 = **3.60** | JFC1206-1450FS 4.5 A | 3.04 A | **OVER (−19 %)** |
| Expansion | 4 × 0.5 + J_AUX3 0.2 = **2.20** | JFC1206-1350FS 3.5 A | 2.36 A | OK (+7 %, thin) |

Not changed in A2 (input protection is safety-relevant). Options for focused review: (a) limit Core hold current to ≤ 0.35 A/ch in the product spec (needs CHINT data), (b) Core F1 → **JFC2410-1800TS 8 A time-lag** (C136390, 21 680 pcs; usable ≈ 5.4 A, margin 33 %) with copper and connector rated for 8 A (MSTBA 5.08 is 12 A), (c) 0451007.MRL 7 A fast (C99548) — fast-acting is less suited to the bulk-cap inrush. Recommendation: (b), pending review.

### 8.4 Hold-up (220 µF, −20 %)
From the UV trip (19.2 V) down to 5 V (buck still in regulation): ½·C·(19.2² − 5²) = **30 mJ** → **13 ms at full 3V3 load** (outputs already OFF, RoomBus feed already cut by SHDN̅ = PG_24V), **52 ms at 150 mA** (radio idle). A flash **page program (≤ 3 ms) fits; a sector erase (up to 300 ms) does not** → firmware must write the power-fail record into a **pre-erased** region (handoff §10 FW-PF-1). This replaces the "≈ 200 ms hold-up" assumption in FW-SFL-2.

### 8.5 UV detector thresholds — **PROPOSAL PWR-2** (not applied)
Current A2 network 499 k / 10 k / 1 M (TPS3808G01, V_IT 0.405 V ±2 %, SBVS050N): falling **18.37–20.06 V**, rising **20.00–21.65 V** (1 % R, 3V3 3.17–3.38 V). A 24 V DIN PSU at −10 % = 21.6 V could **fail to release PG_24V** (board stays OFF — safe side, but a field nuisance). Proposal: 499 k / **10.7 k** (C22857) / **2 M** (C22976, Basic) → falling **17.80–19.38 V**, rising **18.64–20.17 V**. Needs focused review (PG_24V gates KA_CLR = relay inhibit path).

---

## 9. Preliminary BOM and cost (reviewer item 11)

File: `R8_SCH_A2_BOM_PRELIM.csv` (136 lines, MPN, manufacturer, LCSC, JLC stock 2026-12-21, unit price at 5/100/500, price source). Price source: **L** = LCSC listing seen in Dec 2026, **B** = JLC Basic part, **E = [ESTIMATE]** (most lines — the parts tools give no price; must be re-quoted in the JLC BOM tool before ordering).

| Per board (USD) | Core @5 | Core @100 | Core @500 | Exp @5 | Exp @100 | Exp @500 |
|---|---|---|---|---|---|---|
| Parts | 22.52 | 17.01 | 14.71 | 11.21 | 8.29 | 7.10 |
| JLC extended-part fee ($3 × unique ext. parts / qty) | 26.40 (44 parts) | 1.32 | 0.26 | 13.80 (23) | 0.69 | 0.14 |
| PCB 4-layer at the size in §10 [ESTIMATE] | 6.00 | 1.80 | 1.20 | 5.00 | 1.40 | 1.00 |
| SMT setup + stencil, amortised [ESTIMATE] | 5.00 | 0.25 | 0.05 | 5.00 | 0.25 | 0.05 |
| SMT joints (~720 / ~360 × $0.0017) | 1.20 | 1.20 | 1.20 | 0.60 | 0.60 | 0.60 |
| THT terminals hand-solder [ESTIMATE] | 0.90 | 0.90 | 0.90 | 0.60 | 0.60 | 0.60 |
| **Total [ESTIMATE]** | **≈ 62** | **≈ 22.5** | **≈ 18.3** | **≈ 36** | **≈ 11.8** | **≈ 9.5** |

Core at 100 units is **≈ $1.8 above** the accepted $20.70 target. Largest movers: TPS4H160B ($2.30–3.07), ESP32-S3 module, extended-part count (44 — consolidating passives onto Basic values would cut the 5-unit fee most), the 4-layer area increase (§10). Open BOM lines: series protection (V-7), supercap (DNP), J_AUX 2P LCSC code.

---

## 10. 4-layer block placement estimate (reviewer item 12) — no routing locked

`calc/placement_a2.py` sums nominal courtyard areas and applies routable-utilisation factors (0.40 small-signal, 0.30 power, 0.55 connectors; ESP32 + antenna keep-out counted as solid).

| | Core | Expansion |
|---|---|---|
| Parts | 235 | 114 |
| Routable area needed (single-side SMT) | ≈ 9 570 mm² | ≈ 5 370 mm² |
| Terminal edge needed (all field terminals on the two DIN-facing edges) | **197 mm → ≥ 107 mm per edge** | 125 mm → ≥ 70 mm per edge |
| Fits the earlier 75 × 60 mm assumption? | **No (213 %)** | No single-side (159 %); 75 × 60 with passives on the bottom |
| Smallest workable estimate | **≈ 110 × 70 mm**, 4-layer (L1 signal/parts, L2 GND, L3 3V3 + 24 V pours, L4 signal), single-side SMT; or 105 mm if J_DI moves to 3.81 mm pitch (edge 189 mm → 103 mm per edge) | **≈ 90 × 60 mm**, single-side |

Block order along the board (proposal for the layout engineer, not locked): 24 V entry + reverse/fuse/TVS at one corner → buck (keep its hot loop < 15 mm², away from the ESP32 antenna) → safety logic (SFL, monostables, AND) next to the TPS4H160 → TPS4H160 with thermal vias under the EP → output terminal strip; ESP32 at the opposite edge with antenna overhanging or in a copper-free keep-out; RS-485 transceivers and their TVS/PTC directly behind their terminals. **The DIN enclosure width must be decided by PO before placement (OPEN MECH-1):** the earlier 75 × 60 mm / $1.50 PCB assumption in `R8_ARCHITECTURE_DECISIONS.md` no longer holds for Core.

---

## 11. Items that have NOT passed

| ID | Item | Blocks | Who closes it |
|---|---|---|---|
| ER-1…ER-4 | Focused engineering review of A2 changes C-1, C-2, C-3/C-4, C-5 (safety-relevant) | Schematic freeze | Independent reviewer |
| PWR-1 | Core 24 V fuse under-rated for 0.5 A/ch hold (−19 %) | Schematic freeze | Reviewer + CHINT coil data |
| PWR-2 | UV thresholds may not release at 21.6 V PSU (proposal 10.7 k / 2 M) | Schematic freeze | Reviewer |
| V-1a, V-1b | TPS4H160 FAULT during UVLO / loss of GND unspecified; Expansion UV diagnostic gap | Bench | Bench B-2 |
| V-2 | DMPH6050SSD SOA (Fig. 12) for 8 A ≤ 1 ms not read | Layout | Reviewer / bench B-3 |
| V-2b | DMPH6050SSDQ not in JLC assembly stock | Layout | PO (global sourcing vs DPAK) |
| V-3 | 74LVC1G123 K factor (graph) → t_W | Bench | B-4 |
| V-7 | Bus series protection vs 48 V passive-PoE miswire | Schematic freeze | Reviewer/PO decision |
| V-8a | THVD2410 V_OD at exactly 3.15 V | Bench | B-5 |
| CB-1 | Buck HS-short crowbar: outputs OFF during the ms before F2 opens | Safety gate | Sacrificial-board bench test |
| RTC-1 | Supercap DNP for EVT (time invalid until sync) | Schematic freeze | PO approval |
| RTC-2 | PCF85063 I/O backfeed (only if supercap fitted) | — | Fig. 24 / bench |
| FP-1…FP-4 | Exposed-pad and terminal footprints vs vendor drawings | Layout | A3 (Claude) |
| ERC W1/W2 | Derived-symbol flatten warnings (pins identical) | — | A3 (Claude) |
| FW-KA-4, FW-SFL-5, FW-PF-1 | Firmware rules the hardware analysis relies on | Safety gate | Codex |
| MECH-1 | Core board needs ≈ 110 × 70 mm (DIN width decision) | Layout | PO |
| COST-1 | Core ≈ $22.5 @100 vs $20.70 target | — | PO |
| Prices | Most unit prices are [ESTIMATE] | Order | JLC BOM-tool re-quote |
| Fuse t–I curves, CJK08 ESR, LMR51610X f_sw, fuse derating | [VERIFY] values used in §3, §5, §8 | — | Datasheet read (Claude, A3) |
