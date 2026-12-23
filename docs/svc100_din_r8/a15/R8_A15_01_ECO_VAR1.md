# R8 A15-01 — ECO-VAR-1: SVC-100 Lite assembly variant (candidate, for Independent Review)

**Basis:** reviewer disposition on `9662a90` (ACCEPT WITH REQUIRED CHANGES — Engineering GO only), items 1–6.
**Status:** candidate. The engineering baseline (`svc_cpu.kicad_sch`, `svc_pwr.kicad_sch`, both PCBs) is unchanged. R7I and canonical are not touched.
EVT Prototype-5 stays **SVC-100 Standard, fully populated**; ECO-VAR-1 does not apply to the Prototype-5 build unless the reviewer accepts R30/R31 before the build.
PCB fabrication NO-GO, energizing NO-GO, no production tag, no external upload.

## 1. Scope (item 1)
| Variant | MODEL_ID1:0 | RS-485 RoomBus (#1) | RS-485 Field A (#2) | Field B (#3) | Outputs |
|---|---|---|---|---|---|
| SVC-100 Standard | **10** | FIT | FIT | DNP (as today) | OUT1–4 |
| SVC-200 Standard | **01** | FIT | FIT | FIT | OUT1–6 |
| SVC-100 Lite | **00** | DNP | DNP | DNP | OUT1–4 |
| — | **11** | invalid code (never assembled) | | | |

One PCB A + one PCB B for all three; only the assembly manifest differs (`a15/variants/R8_A15_VARIANT_MANIFEST.csv`).

## 2. Schematic change: R30 / R31 (item 2)
| Ref | Net | Part | Variants |
|---|---|---|---|
| R30 (new) | +3V3 → RB_RX (ESP32 IO15, U1.8) | 100k 0603, 0603WAF1003T5E, UNI-ROYAL, LCSC C25803 (basic) | FIT on all |
| R31 (new) | +3V3 → FA_RX (ESP32 IO18, U1.11) | same | FIT on all |

Same part and topology as the existing **R13** (FB_RX idle high, populated both), so no new part number, no new feeder.
Candidate: `hardware/kicad/r8_claude/candidates/a15_var1/svc_cpu_var1.kicad_sch` (+ intended.json), produced by `gen/a15_var1_candidate.py`
as a pure text insertion into a copy of the accepted file; self-check `A15_VAR1_CANDIDATE_CHECK.md` (insertion-only proof, pin→wire→label geometry).

### Effect on Standard (SVC-100 and SVC-200)
| Check | Result |
|---|---|
| Driver | THVD2410 receiver: RE̅ (pin 2) is tied to GND on U4/U5 (netlist), so RO is always enabled and push-pull → RX net has exactly one driver plus the 100k pull-up |
| Load on RO | 3.3 V / 100 kΩ = **33 µA** when RO = LOW. RO V_OL is specified at mA-level sink current in the TI datasheet [VERIFY exact I_OL row in SLLSFE5] → V_OL shift negligible |
| Idle level | RS-485 idle / fail-safe = RO HIGH → pull-up carries no current at idle; static power ≤ 0.11 mW per line only while RO is LOW |
| Edge rate | 100k with ESP32 pin + trace ≈ 10 pF → τ ≈ 1 µs only matters when RO is Hi-Z (never on Standard). At 115 200 baud bit = 8.7 µs; RO drives both edges, so no timing change |
| Power-up / reset | Before the THVD2410 supply is valid RO is undefined; the pull-up now defines the RX line HIGH (= UART idle) during ESP32 boot → removes a false start-bit source on Standard too |
| Boot strapping | IO15 and IO18 are not ESP32-S3 strapping pins (strapping: GPIO0, GPIO3, GPIO45, GPIO46) → no boot-mode effect. IO15 is also XTAL_32K_P; R8 uses the external PCF85063A RTC, no 32 kHz crystal on IO15/16 |
| ESD / bus side | none (logic side only; the bus side, TVS and V-7 path are unchanged) |
| PCB | 2 × 0603 to place on PCB B near U1 / U4 / U5, short +3V3 stub. **Not yet placed** (KiCad MCP place_component fails; placement + DRC need the Mac). CPL rows are marked NOT PLACED |

## 3. DNP table (item 3) — R140 is FIT, safety circuits untouched
Lite DNP (31 parts, all in three interface groups that are dropped as a whole):

| Group | Terminal | Parts DNP on Lite |
|---|---|---|
| RB (RoomBus #1) | pwr J5 | cpu U4, SW4, R14–R17; pwr U48 (TPS26600), R136–R139, C60, C61, D27, D28, D29 |
| FA (Field Bus A #2) | pwr J6 | cpu U5, SW5, R18–R21; pwr F3, F4, D30, D31 |
| AUX2 (24 V field feed) | J1.3 pad only | pwr D32, F5 |
| MODEL_ID1 strap swap | — | R115 (pull-up) DNP, R116 (pull-down) FIT |

**FIT on every variant (checked by test V2):** **R140** (RB_PWR_FLT pull-up, keeps U47 input defined), **U47** TCA9555 #2 (GND_OK, RAIL_OK_A/B, LATCH_OK, PWR_OK, KA_CLR, CPU_PRESENT readback), **R10 / R11** (RB_DE / FA_DE pull-down), R12, R13, **R30 / R31**, J1, B2B J8/J2, ESP32 U1.
All SFL, keep-alive, seen-latch, supervisor, OVP/crowbar, inhibit, CPU_PRESENT and GND-sense parts stay FIT — connectivity check in `A15_SAFETY_NET_COMPARE.md` (0 signal-net differences on 116 nets that touch 47 core safety parts; connectivity only — scope limits listed there, A16 item 4).
R135 (RoomBus eFuse MODE option) is already DNP on every variant (EVT default) and is listed only for traceability.

## 4. MODEL_ID (item 4)
**[A16 correction, IR-A15-01]** Straps on PCB A, read through U47 (TCA9555 #2, **I²C 0x21** — A2 = GND, A1 = GND, A0 = +3V3; the value text "0x25" is wrong, ECO-DOC-1): **MODEL_ID0 = P03 (pin 7), MODEL_ID1 = P04 (pin 8)**. 10 kΩ, one strap per bit. (A15 text said 0x25 / P07 / P10 — wrong; P07 = PG_3V3, P10 = KA_CLR.) See `../a16/A16_IOX_MAP_CHECK.md`.
MODEL_ID goes **only** to U47 (netlist: MODEL_ID0 = R113, R114, U47.7; MODEL_ID1 = R115, R116, U47.8) — no hardware safety logic depends on it.

| Variant | ID1 strap | ID0 strap | Code |
|---|---|---|---|
| SVC-100 Standard | R115 pull-up | R113 pull-down | 10 |
| SVC-200 Standard | R116 pull-down | R114 pull-up | 01 |
| SVC-100 Lite | R116 pull-down | R113 pull-down | 00 |
| invalid | — | — | 11 |

### MODEL_ID fault cases (single fault)
**[A16 correction, IR-A15-01]** **This fault table is superseded by `../a16/R8_A16_02_MODEL_ID_FMEA.md`**: the TCA9555 has an internal I/O pull-up (TI SCPS200E §5), so an open strap reads 1, not floating.

| Assembled | Fault | Read | Firmware sees | Consequence | Safe? |
|---|---|---|---|---|---|
| any | strap open (missing / cracked) | floating input (TCA9555 has no internal pull) | random or unstable | 3-read mismatch → INVALID, or a wrong valid code (rows below) | yes, see rows |
| any | both straps of one bit fitted (10k/10k) | ≈ 0.5 VCC, inside V_IL…V_IH | undefined, may be stable | caught by factory test T-VAR-1 (expected code per work order) + FW-VAR-03 cross-check | yes |
| SVC-100 Std (10) | ID1 stuck 0 | 00 | Lite | RS-485 not started → bus functions lost, alarm via FW-VAR-03 mismatch | yes (loss of function, no unsafe output) |
| SVC-100 Std (10) | ID0 stuck 1 | 11 | INVALID | outputs stay OFF (no KA_ARM), fault reported | yes |
| SVC-200 Std (01) | ID0 stuck 0 | 00 | Lite | OUT5/6 never commanded (stay OFF), RS-485 off, mismatch alarm | yes |
| SVC-200 Std (01) | ID1 stuck 1 | 11 | INVALID | outputs OFF, fault | yes |
| Lite (00) | ID0 stuck 1 | 01 | SVC-200 | FW may command OUT5/6: the Output 5–6 section (drivers, rail switch, terminal J3) is DNP on SVC-100, so nothing can switch; OUT5_RB/OUT6_RB are held by R110/R112 (FIT on SVC-100; divider half R109/R111 DNP) so a commanded ON reads OFF → readback-mismatch fault, plus FW-VAR-03; RS-485 started on absent transceivers → RX held HIGH by R30/R31, no traffic, bus-offline alarm | yes |
| Lite (00) | ID1 stuck 1 | 10 | SVC-100 Std | RS-485 started on absent transceivers → bus-offline alarm only | yes |

Hardware safety (SFL, keep-alive, inhibit, OVP) does not read MODEL_ID, so no MODEL_ID fault can enable an output or defeat a trip. The worst case is loss of function, detectable by FW-VAR-03 (MODEL_ID vs factory NVS record) and the factory test.

## 5. Lite mechanical / terminal statement (item 5)
- J5 and J6 are not fitted on Lite; their housing openings are **closed mechanically** (printed blank inserts in the same Thai 3D-print job, same housing CAD).
- J1 (KF2EDGRH-5.08-2×2P) stays fitted on all variants. On Lite: **J1.1 = 24V_IN, J1.2 = 0V, J1.3 = NC (24V_FIELD pad, D32/F5 not fitted, no source), J1.4 = GND (0V)**. J1.4 is still connected to 0V and must not be labelled NC.
- The AUX2 (rear) opening of J1 is closed mechanically on Lite (blank insert covering the rear plug position J1.3/J1.4); no rear plug is shipped.
- Label on Lite: "AUX2: not available" at the rear position; front label unchanged (24V / 0V).
- Housing drawing update and insert part are **open** (mechanical CAD on the Mac); mating with the KEFA drawing must be checked on the real connector drawing before EVT-Lite.

## 6. Manifest, BOM, CPL and tests (item 6)
`a15/variants/`: `R8_A15_VARIANT_MANIFEST.csv` (401 lines × 3 variants), `BOM_<variant>.csv`, `CPL_<variant>_<pwr|cpu>.csv` (review copies; **not for upload**).
`gen/test_variant_manifest.py`: V1 core-safety DNP guard, V2 must-fit list, V3 interface groups all-or-nothing and "no protection DNP with terminal FIT",
V4 MODEL_ID code and one-strap-per-bit, V5 variant mismatch (undeclared differences, SVC-200-only parts on Lite), V6 ECO parts (presence on all variants, MPN/LCSC, candidate nets),
V7 BOM/CPL vs manifest, V8 Lite floating-input scan. Result: **0 failures; 15/15 mutations caught**. Existing `test_bom_integrity.py` 0 failures, `test_bom_mutations.py` 48/48 (unchanged).
Known limits: the A13/A14 netlists do not yet contain R30/R31 (added from the candidate intended.json); USB-C J1 line in the source BOM is still USB4105 (A14-04 BOM regeneration pending, same on every variant).

## 7. Open before acceptance
1. Mac (KiCad 10): candidate ERC, netlist export, `check_netlist.py`, place R30/R31 on PCB B, DRC; then the netlist-based tests run on the real export.
2. Housing inserts + AUX2 cover CAD; KEFA drawing mating check.
3. Factory test T-VAR-1 (MODEL_ID read = work-order code) added to the DFT plan.
4. Firmware FW-VAR-01…03 (Codex).
