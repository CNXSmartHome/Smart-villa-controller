# R8-SCH-C6-A8 — engineering analysis (Claude hardware)

Scope: reviewer decision R8-SCH-C6-A8 (A7 `dd2da6a` accepted with changes). Goal is an EVT engineering schematic and a preliminary placement for a 5-unit prototype.
Status words used here: **DONE (CAD)** = drawn and checked in KiCad, not proven on hardware. **OPEN** = needs data, a bench test or a reviewer decision.
Nothing here is a safety approval. Fabrication, energizing, fault injection, 230 VAC and production tags stay **NO-GO**.

Evidence: `hardware/kicad/r8_claude/reports/a8/` (KiCad 10 ERC/netlist/PDF), `docs/svc100_din_r8/calc/*a8*` (scripts + outputs).

---

## RD-A8-01 — driver input filter with real timing margin — DONE (CAD), bench B-16 OPEN

Change: each DRV_INx now has 4.7 kΩ 1 % series (unchanged) + **100 nF X7R 25 V** to GND + 100 kΩ pull-down, and a fast-OFF path **BAT54WS (anode at DRV_INx) + 220 Ω** back to AND_OUTx. Applied to OUT1–4 and OUT5–6 (SVC-200).

Worst-case corners (`calc/a8_drv_filter.py`):

| Item | Corner used | Result |
|---|---|---|
| Glitch rejection (input forced HIGH from 0 V) | C −10 % tol and −20 % DC bias, R −1 %, pull-down max (100 k ext ‖ 230 k int), 3V3 +0.85 % | reaches 0.8 V after **≥ 93 µs** → **3.1×** the 30 µs reviewer window |
| ON delay to VIH 2.0 V | C +10 %, R +1 %, pull-down min (100 k ‖ 100 k), 3V3 −0.85 % | **≤ 528 µs** |
| Fast OFF to below 0.8 V | C max, BAT54 Vf 0.4 V, LVC08 VOL 0.2 V | **≤ 60 µs** |
| LVC08 sink current, 4 channels off together | 220 Ω | 12.4 mA/ch, ~50 mA package |

Why 100 nF / 220 Ω and not the first draft (68 nF / 100 Ω): 68 nF gave only 2.1× once X7R DC-bias loss was included. 100 Ω gave ~109 mA total sink when all four channels turn off together, above the 74LVC08A ±100 mA VCC/GND rating **[VERIFY TI SCAS283]**.

Thresholds: VIH 2 V min is from the TPS4H160-Q1 table. VIL 0.8 V and the 100–230 kΩ internal pull-down come from the TPS2H160-Q1 sister table and still need a check in the 4H160 table **[VERIFY]**. The analysis assumes the input is undefined between 0.8 V and 2.0 V, so rejection is counted to 0.8 V.

Repeated glitches: the fast-OFF diode empties the capacitor between pulses. Pile-up therefore needs gaps shorter than about 60 µs. That is a B-16 test case.

**B-16 bench plan (not authorized to run; written for later):** low-voltage bench only, no 230 VAC. Supply 24 V from a current-limited lab PSU and use a 1 kΩ dummy load per output.
1. Inject single HIGH pulses of 10/30/60/90 µs on OUTx_CMD and on EN_A. Pass if OUT stays < 1 V.
2. Pulse trains of 30 µs ON / 10, 30, 60 µs OFF. Measure DRV_IN peak.
3. Measure ON delay and OFF delay at −20/25/70 °C.
4. Toggle all four channels OFF together and measure the LVC08 GND bounce.

## RD-A8-02 — D-05 missed-latch residual: no automatic re-arm — DONE (CAD), residual stated

Change: the seen-latch Q outputs are now used:
- `ARM_SEEN_A = SEEN_K · SEEN_A` (1G08);
- `EN_A = KA_EN1 · RAIL_OK_A · ARM_SEEN_A` (1G11);
- the same for rail B on SVC-200.

Before A8, a seen-latch that missed its clock edge only weakened the trip path; the outputs could still be enabled.

| Case | A7 | A8 |
|---|---|---|
| Seen-latch never sets (missed CLK) | outputs can enable; a later rail drop is not caught by LATCH_OK | **EN stays low → no output** (fail-safe, visible as "commanded but not on") |
| Seen-latch set, then rail drops | DROPN → LATCH_OK low → SFL_CLR_N → SFL cleared → SFL_OK low clears seen-latches, KA stops | same; plus EN drops directly with RAIL_OK |
| Rail recovers after the fault | — | SFL stays cleared; seen-latches stay cleared (CLR = SFL_OK). **Re-arm needs a new FLT_REL edge from firmware and a new KA sequence; nothing re-arms automatically.** |
| Power-up | PWR_OK low holds SFL cleared → SFL_OK low → seen-latches cleared → EN low | unchanged |

Residual (not closed): SEEN_x and its DROPN complement come from the same 74LVC1G74. A latent internal fault (for example Q stuck high) is a common cause for both the gating and the trip path. Coverage needs a start-up self-test: hold KA off and confirm EN_A is low and LATCH_OK is in its expected state. Firmware has no direct read-back of SEEN_x, only LATCH_OK. Options for the reviewer: add a TCA read of ARM_SEEN_A (P14 is reserved and free), or accept the residual for EVT. **Reviewer decision needed.**

## RD-A8-03 — TPS26600 (RoomBus eFuse): three configurations — DONE (CAD option), comparison uses typical values only

Change: MODE pin 6 now goes to `R_MODE` (0603, **DNP by default**):
- DNP = circuit breaker with auto-retry (A7 candidate, EVT default);
- 0 R = current limit with auto-retry;
- 402 kΩ 1 % = current-limit latch-off.

These modes are defined in the TPS2660x datasheet.

| | Circuit breaker, auto-retry (DNP) | Current limit, auto-retry (0 R) | Current-limit latch-off (402 k) |
|---|---|---|---|
| Overload below fast-trip | full load current for tCB(dly) **4 ms typ** (no min/max), then off; retry after ~540 ms typ | limited at I(OL) ≈ 1 A typ; FET dissipates ≈ 24 V × 1 A ≈ 24 W until thermal shutdown (157 °C **typ only**) | as current limit, then stays off |
| Hard short | fast-trip (1.87·I(OL)+15 mA, 250 ns typ); post-trip sequence **[VERIFY datasheet section]** | fast-trip then regulated limit → thermal cycling | one thermal event, then off |
| Energy per fault in the FET | lowest (ms-scale, small VDS during the timer) | highest (thermal-limited, repeats each ~512 ms retry) | one event |
| Repetitive stress | low duty (4 ms / 540 ms) | **highest**: continuous thermal cycling on a persistent short | none after first |
| Recovery | automatic | automatic | **needs SHDN/UVLO toggle. RB_SHDN is a test point only, so in the field that means a 24 V power cycle** |
| Downstream impact | RoomBus devices see 4 ms of full fault current | bus kept alive at reduced current | bus stays down |

EVT recommendation: keep CB (DNP) as the A7 baseline and build at least one of the five prototypes with each option for B-tests. None of these numbers is a guaranteed bound: tCB(dly), retry times and TSD are typical-only in the datasheet. Abs-max Tj is 150 °C, below the typical TSD.

## RD-A8-04 — B2B and GPIO — unchanged by decision; residual coverage

Kept as the reviewer decided:
- guarded B2B 2×36 and LR-3;
- no parity or complementary encoding in EVT;
- WATER1/2 not moved;
- strapping GPIO45/46 unused.

KiCad parity: B2B 72/72.

Residual field-fault coverage:

| Fault | Detection / effect |
|---|---|
| Open contact on any PCB B → A safety line | defaults on PCB A (A4 FMEA §B2B) → safe |
| PRES1/PRES2 open or GND lost | CPU_PRESENT / GND_OK low → PWR_OK low → SFL clear |
| Adjacent-pin short inside the guarded block | guard GND pins between critical signals → shorts go to GND → inactive state |
| Short between two non-guarded command lines (OUTx_CMD to OUTy_CMD) | **not detected by hardware**. Both outputs follow one command. Firmware can catch it only through output current/state read-back. |
| EMI glitch on OUTx_CMD | filtered (≥ 93 µs rejection, RD-A8-01) |
| I²C line fault | firmware I²C error → safe state by firmware (software measure, not hardware) |

## RD-A8-05 — ECO-5R option B + controlled crowbar — DONE (CAD), power budget marginal

Drawn:
- the buck now makes **+5V_BUCK** (FB 68 k / 13 k ≈ 5.0 V **[VERIFY L/COUT for 5 V per LMR51610 table]**);
- **TPS7B8633-Q1 (KVU)** makes +3V3 (pinout per TI SBVS362D Fig. 4-1).

| Protection layer | Parts | Threshold / action | Supply |
|---|---|---|---|
| 1 fast analog clamp | TLV431B + AO3401A shunt + 1 Ω 1206 | regulates +3V3 at 3.54–3.58 V (18.7 k/10 k 0.1 %) | +3V3 itself |
| 2 OV detect | TPS3700 on +3V3 (76.8 k/10 k 0.1 %) | 3.43–3.51 V → OV_TRIP_N | **+5V_LATCH** |
| 3 fault latch | 74LVC1G74 at 5 V, PRE = OV_TRIP_N, CLR = POR RC 100 k/1 µF | latched until a 24 V power cycle | +5V_LATCH |
| 4 independent cutoff | AO3400A crowbar on +3V3 **and** MMBT3904 pulling BUCK_EN low | removes the source, not only the symptom | from latch |

- **+5V_LATCH** comes from 24V_BUCK through 4.7 kΩ and a BZT52C5V1 zener. That is about 4 mA, against about 1 mA of latch load when latched (TPS3700, 1G74, base drive 0.43 mA, pull-ups). The first draft used 10 kΩ, which left only ~0.9 mA zener bias; changed.
- The supply is independent of the buck and LDO outputs. Common-cause path: the 24V_BUCK input node and the zener are shared. A zener short kills the latch supply, so the OV latch cannot fire, but the TLV431 clamp still works. Listed as an open item.
- **LDO power budget:** about 340 mA ESP32 Wi-Fi peak + 111 mA logic/IO + 50 mA margin ≈ 500 mA. The TPS7B86 current limit is 540 mA minimum, so the peak margin is **marginal**. The peak is a burst, carried by the 220 µF polymer. Average current is lower; it still needs B-test measurement. Dissipation is (5.0 − 3.3) × 0.5 ≈ 0.85 W; with RθJA 29.7 °C/W (KVU) that is about +25 °C over local ambient.
- **Charge sharing** if the LDO pass element shorts: (24.2 µF × 5 V + ~250 µF × 3.3 V) / 274 µF ≈ 3.45 V, which stays below the 3.6 V ESP32 abs max. That depends on C_3V3 ≥ ~5 × C_5V **including X7R DC-bias loss** **[VERIFY with real parts]**.
- **Clamp SOA:** layer 1 only has to hold for the tPHL of layer 2 (≈ 18 µs at 5 V) plus the latch and crowbar delay. If the LDO is shorted, the clamp sees up to the buck current limit (~1.6–2 A **[VERIFY LMR51610 peak limit]**) for tens of µs. AO3401A pulse SOA and the 1 Ω 1206 pulse rating need checking **[VERIFY]**.
- **Ordering:** the OV trip (3.43–3.51 V) sits **below** the clamp (3.54–3.58 V), so the latch normally fires before the clamp carries steady current.

## RD-A8-06 — RS-485 bias OFF default, single-point shield — analysis

- Bias stays OFF by DIP default. The shield is not bonded on the PCB; the shield pin passes front ↔ rear on PCB A. The RC shield pad stays DNP.
- **24 V miswire on A/B with bias OFF:**
  - SMAJ30CA (30 V stand-off) does not conduct at 24 V, so there is no TVS stress.
  - THVD2410 bus pins are fault-rated well above 24 V **[VERIFY ±70 V figure in THVD2410 datasheet]**, so bus current is µA.
  - The series TBU/PTC (V-7, still TBD) does not trip. Nothing needs recovery.
- **24 V miswire with bias ON (installer error):**
  - via 560 Ω to +3V3: (24 − 3.3)/560 ≈ 37 mA into +3V3, and 0.77 W in a 0805 rated 0.125 W → **resistor overstress**;
  - on B via 560 Ω to GND: ≈ 1 W.
  - The LDO cannot sink. If the 3V3 load is below 37 mA, the rail rises → the OV latch fires → controlled shutdown (safe, but latched until power cycle).
  - ECO-9R (bias resistor power rating) stays OPEN.
- **TBU recovery** only matters for surge-class events. Part selection is open (V-7).

## RD-A8-11 — open items checked

**ECO-3R powered / unpowered input behaviour — new finding.** DI1–4, KEYCARD, WATER1/2 use 10 kΩ series + BAT54 clamp to +3V3; IR_RX uses 1 kΩ.

| | Effect |
|---|---|
| Unpowered board, field 24 V on inputs | ≈ 2.1 mA per DI/water input and ≈ 20.6 mA for IR_RX flow into the unpowered +3V3 (≈ 35 mA total on SVC-200). The rail can be phantom-powered up to the TLV431 clamp (≤ 3.58 V). The OV latch has no supply (no +5V_LATCH without 24 V). **Outputs cannot enable:** PG_24V low → PWR_OK low → SFL cleared → EN low, and the drivers have no VS. ESP32 may partially boot (brown-out region) — B-test. |
| Powered board, 24 V on inputs, low 3V3 load | the same ≈ 35 mA is pushed into +3V3. If the board load is below that, +3V3 rises → **OV latch trips → nuisance latched shutdown**. Safe direction, but an availability problem caused by a field miswire. |

This is the same backfeed mechanism as the rejected ECO-3. Options for the reviewer (not implemented, per the rejected-ECO rule):
- (a) clamp to a local 3.0 V shunt instead of +3V3;
- (b) raise the series R to 47 kΩ (0.44 mA per input) and drop the clamp to the rail;
- (c) define a guaranteed minimum 3V3 load ≥ 40 mA.

**ECO-7 partial / repetitive ramp stress:**
- a partial 24 V ramp that stops between the rail supervisor window (17.39–18.26 V) and the TPS4H160 operating range leaves RAIL_OK low → EN low;
- repetitive ramps re-clock the seen-latches but cannot re-arm EN without SFL_OK (RD-A8-02);
- remaining stress is on the DMPH6050 rail switch in linear operation during a slow ramp. A5 SOA numbers still apply; repetitive SOA is **[VERIFY / B-test]**.

**PT-07 physical output isolation, external backfeed:**
- An external voltage on OUTx (for example an interface relay coil also fed from another 24 V supply) conducts through the TPS4H160 body diode OUT → VS into 24V_OUT_SW **[VERIFY TPS4H160 reverse-current behaviour]**.
- With the rail switch OFF, the back-to-back DMPH6050 blocks the path to 24V_RAIL. However, RAIL_OK_A can read "rail live" from the backfed node. Firmware's rail-off check then reports a fault (safe direction). The seen-latch A can clock but cannot enable EN.
- With the rail switch ON, backfeed reaches 24V_RAIL and can hold the board up after the input is removed.
- **PT-07 physical isolation therefore is not achieved by the PCB alone.** The installation rule "one 24 V source per controller, no shared coil supply" must stay in the installation spec until a production-phase measure is reviewed.
