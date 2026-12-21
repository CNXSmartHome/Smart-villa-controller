# R8 Schematic Review Record — R8-SCH-C6-A1 (first KiCad schematic, Core + Expansion)

**Date:** 2026-12-21. **Branch:** `hardware/svc100-din-r8-claude`. **Basis:** `R8_SCH_CORRECTIONS_C6.md`, `R8_BUILDING_BUS_PHY_REVIEW.md` Rev B, reviewer decisions on `2ddceb3` (item 13: start schematic, close [VERIFY] items in schematic review).
- **PCB fabrication: NO-GO. Energizing: NO-GO. Production tag: NO-GO.** R7I unchanged. This is a draft for review, not a release. CAD/AI checks are not an independent safety review.

## 1. Files
| File | Content |
|---|---|
| `hardware/kicad/r8_claude/svc_core.kicad_sch` | Core (SVC-100), 231 components, 149 nets, A0 single sheet, 8 blocks |
| `hardware/kicad/r8_claude/svc_expansion.kicad_sch` | Expansion (SVC-200 = Core + Expansion), 109 components, 77 nets, A1 single sheet |
| `hardware/kicad/r8_claude/gen/*.py` | Generator (`core.py`, `expansion.py`, `common.py`, `schgen.py`) — **edit the generator, not the .kicad_sch** |
| `hardware/kicad/r8_claude/*.intended.json` | Intended pin → net map written by the generator |
| `hardware/kicad/r8_claude/reports/*.pdf` | Schematic PDFs |
| `reports/*_netcheck.md`, `reports/*.net.xml` | Netlist check report + KiCad netlist |
| `reports/*_bom.csv` | Draft BOM grouped by value/footprint/LCSC |

**How it was made:** the schematic is generated (label-per-pin connectivity) with KiCad 7.0.11 library symbols where they exist and box symbols for TPS4H160B, LMR51610, TLV803S, 74LVC1G74, TPS26600, PCF85063ATT and TCA6416APWR. Pin numbers of the box symbols come from the TI datasheets (TPS4H160-Q1 pin table, LMR51610 DBV, TLV803 DBZ, SN74LVC1G74 DCU, TPS2660 PWP, TCA6416A PW). PCF85063ATT pins are **[VERIFY]** (NXP datasheet not fetched).

## 2. Check results
| Check | Core | Expansion |
|---|---|---|
| KiCad netlist export (`kicad-cli 7.0.11 sch export netlist`) | OK | OK |
| Every pin of every symbol has an intended net or an explicit no-connect; netlist == intended map | **0 errors** | **0 errors** |
| Single-pin nets (unconnected labels) | 0 | 0 |
| power_in pins without a power source / PWR_FLAG | 0 | 0 |
| Push-pull outputs of different parts on one net | 0 | 0 |
| Input-only nets (no driver) | 0 | 0 |
- **[A1] KiCad ERC run on the Mac (S9 closed): Core 0 errors / 12 warnings, Expansion 0 errors / 8 warnings** after fixing 6 + 4 ERC errors of the first run (pin-type conflicts on paired driver/eFuse outputs) and the footprint-name warnings. Remaining warnings: library-version symbol differences, pin numbers checked identical. Report: `hardware/kicad/r8_claude/reports/ERC_KiCad_Mac_2026-12-21.md`.
- The Mac worktree is still at `2ddceb3`; pull the branch before opening the files.

## 3. Implementation decisions taken in the schematic (for review)
| # | Item | Schematic | Reason |
|---|---|---|---|
| SD-1 | KA clear network | **KA_CLR = AND3(PG_24V, KA_KILL_N, SFL_OK)** (74LVC1G11) drives both monostable CLR. PG_3V3 enters through the SFL (TLV803 low → SFL tripped → SFL_OK = 0) | keeps PG_3V3 separate for the SFL power-on trip; avoids wired-OR hysteresis interaction on the TPS3808 |
| SD-2 | KA_KILL_N default | **100 k pull-down → killed by default**; firmware must drive GPIO37 **high** to allow arming | fail-safe if the GPIO floats or the MCU is in reset |
| SD-3 | Monostable trigger | 74LVC1G123 B input, Ā tied low → **retrigger on rising edges of KA_ARM**. Toggle every 5 ms = rising edge every 10 ms; t_W ≈ 25 ms (100 k / 220 nF, [VERIFY] K factor) | stuck high or low = no edges = OFF |
| SD-4 | SFL logic | 74LVC1G74 (Q = SFL_OK). CLR̄ = TRIP_OK AND PG_3V3 (1G08); TRIP_OK = FAULT_N OR NOT KA_DLY (1G32 + 1G14 Schmitt, 47 k/100 nF ≈ 4.7 ms blanking); PRĒ = NAND(FLT_REL filtered 1 ms, FAULT_N) (1G00) | C6 §1: power-on = tripped; release refused in hardware while FAULT is reported |
| SD-5 | 24 V UV | TPS3808G01: 499 k / 10 k divider + 1 M hysteresis from PG_24V → **19.2 V falling, 20.8 V rising** (calculated, [VERIFY] with tolerances) | O5 closed by part choice |
| SD-6 | Buck | LMR51610: 22 µH, 69.8 k/22.1 k (3.3 V), EN divider 100 k/15 k → starts ≈ 9.4 V; 0.5 A fast fuse before VIN + SMBJ3V3 crowbar on 3V3 | C6 §5.3/5.4 |
| SD-7 | USB | USB-C data only; **VBUS is not a supply** (100 k bleed only), CC 5.1 k, USBLC6 | RoomBus V1 P10 / S6: no back-feed in any power state → **S6 closed by design** |
| SD-8 | RoomBus | THVD2410 + SMAJ30CA, DIP: TERM120 / TERM600 (→100 Ω) / BIAS_A / BIAS_B; bus 24 V via **TPS26600PWPR** (12 kΩ/R → 10 k = 1.2 A, MODE→RTN current-limit auto-retry, OVP→RTN 33 V, UVLO→RTN 15 V); two J_RB in V1 pin order | RB-04 |
| SD-9 | TPS26600 SHDN̄ | **left unconnected [VERIFY internal pull-up in datasheet]**; IMON 10 k to GND [VERIFY] | to be confirmed before sign-off |
| SD-10 | Building Bus ports (#2 Core, #3 Expansion) | series element footprint 1206 (PTC / low-R / TBU per BB §13), TVS behind it, terminators behind it, 2 × J_BUS 3.81 mm (A, B, COM, SHLD) + J_AUX 5.08 mm | BB Rev B §13–15 |
| SD-11 | DI inputs | 10 k series + 10 k pull-up to 3V3 + BAT54WS clamp + 100 nF; wetting current ≈ 165 µA [VERIFY for wall switches / keycard contact] | 24 V-tolerant |
| SD-12 | TCA9555 (0x24) map | P00 keycard, P01–04 DI1–4, P05 service button, P06 IN_ANY, P07 rail readback, P10–13 OUT1–4 readback, P14 KA_EN1, P15 KA_EN2, P16 **PG_24V**, P17 SFL_OK | C6 §9 (PG_24V instead of a wired PG_ALL) |
| SD-13 | TCA6416A (0x20) map | P00–03 OUT5–8 CMD, P04–07 OUT5–8 readback, P10 rail readback, P11 KA_EN1X, P12 KA_EN2X, P13 IN_ANY_X, P14–17 spare; RESET̄ = Expansion local POR (RC + 2 × 1G14) | C6 §3.3 |
| SD-14 | IR head | J_IR: 24 V via 0.1 A PTC, LED low-side 2N7002 (LED + resistor in the head), RX open-collector input with 1 k + clamp | v3 design rule; head design [VERIFY] |
| SD-15 | Expansion 3V3 budget | J_EXP pin 5: TCA6416A, gates, monostables, THVD2410 (≈ 30–40 mA while driving 50 Ω) | ≈ 45 mA worst case vs 50 mA budget [VERIFY]; option: Expansion local LDO from 24 V |

## 4. Open [VERIFY] items to close in schematic review
| ID | Item |
|---|---|
| V-1 | TPS4H160 fault-report delay; FAULT behaviour under UVLO/loss of supply (table 7-2) |
| V-2 | DMPH6050SSD SOA (Fig. 12) for 8 A ≤ 1 ms; R_DS(on) vs T_J |
| V-3 | 74LVC1G123 t_W = K·R·C for 100 k / 220 nF |
| V-4 | TPS26600 SHDN̄ and IMON connection |
| V-5 | PCF85063ATT pinout; crystal load 7 pF |
| V-6 | Fuse MPNs (5 A slow input, 0.5 A fast buck input), bulk capacitors, inductor MPN |
| V-7 | Series protection element choice (BB §13) and TVS dissipation for its trip time |
| V-8 | THVD2410 V_OD at 54 Ω / 3.3 V, unpowered bus leakage, failsafe thresholds |
| V-9 | Footprint names for HTSSOP-28/16 (exposed-pad size), VSON-8, terminals; LCSC codes for every line |
| V-10 | Expansion 3V3 current budget (SD-15) |
| ~~S9~~ | ~~KiCad ERC on the Mac~~ — **closed (A1)** |

## 5. Firmware-relevant facts for Codex (also in the Modbus/Bus handoffs)
- GPIO37 KA_KILL_N: **drive HIGH to allow arming** (board pull-down = killed).
- KA_ARM: monostables retrigger on **rising** edges; keep toggling every 5 ms.
- GPIO35 FLT_REL: drive HIGH ≥ 10 ms to release the SFL (only after the C6 §7 checks); a release is refused by hardware while FAULT_N is low.
- TCA9555 / TCA6416A bit maps: SD-12 / SD-13.
