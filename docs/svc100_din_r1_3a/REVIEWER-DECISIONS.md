# SVC-100 DIN R1.3a - REVIEWER-DECISIONS (status of RD-01 to RD-07)

Branch `hardware/svc100-din-r1.3a`. Commit 1 (`3ad9f6b`) = R1.3 baseline and the reviewer text verbatim (`REVIEWER-DECISIONS-R1.3a-ORIGINAL.md`). Commit 2 = the corrections below. No release tag. No new features (SVC-200, RoomBus, Bus Switch, Curtain Control not touched).
Evidence classes: **D** datasheet, **N** netlist, **C** calculation, **S** simulation, **T** physical test, **P** sourcing. Nothing below is CLOSED by T; no PASS is claimed.

## Checks run on R1.3a (N)
ERC 0 errors / 0 warnings (KiCad 10.0.4). `check_netlist.py` 168/168 PASS (160 from R1.3 + 8 new). `pinout_audit.py`: 42 parts, 295 pads, 0 mismatches; U16 and D61-D65 raised to level B, level C remaining: U5, U11-U14, J5, Q8, Q5, Q6, U15. `netlist_diff_R1.3_R1.3a.md`: 16 value/footprint changes, **no pin moved net, no net added or removed**, GPIO map unchanged.

| RD | Reviewer status | R1.3a action | Ref / pin / net | Evidence | Item status |
|---|---|---|---|---|---|
| RD-01 | APPROVED | R123 4.7k ETH_RST-GND kept; ROM log suppression on LAN SKU accepted; EVT-03b added (serial flash, W5500 init, SKU boot, application log present) | R123.1 ETH_RST, R123.2 GND; U7 GPIO15 | N, EVT-03b (T pending) | CLOSED for schematic; EVT OPEN |
| RD-02 | CONDITIONAL | NCH8-25/20 kept as reference; NCH8-Z evaluated, not substituted; IP65 temperature test EVT-15 added | off-board (J1 OUTx -> contactor coil); RV2-RV5 option | D (partial) | SD-6 OPEN |
| RD-03 | OPEN | Coordination criterion in MAINS-SAFETY-AUDIT section 4 corrected; required evidence listed; fallback architecture recorded, not implemented | F1, F2 (AC_L/AC_LF, AC_N) | D (graphs only) | SD-1, SD-2 OPEN |
| RD-04 | ALTERNATE IDENTIFIED | U16 -> Nexperia 74LVC1G123DP,125 on TSSOP-8 3x3; TI DCT kept as non-drop-in alternate; VSSOP-8 common footprint proposed | U16 1 GND, 2 ARM_B, 3 EN, 4 GND, 5 ARM_Q, 6 ARM_CX, 7 ARM_RC, 8 +3V3 | D, N, C | OPEN until reviewer accepts footprint strategy and EVT-04c |
| RD-05 | Change requested | D61-D65 -> PMEG6010CEJ (SOD-323F); feed R 330R, shunt 4.7k to restore leakage margin | D6x K=DIx_C / PLS_C, A=GND; R70/80/90/100/111; R72/82/92/102/113 | D, N, S | OPEN until EVT-06c/06d |
| RD-06 | Git workflow | branch + 2 commits, original R1.3 preserved in commit 1 | - | git log | DONE |
| RD-07 | Status | applied to RELEASE_GATES.md | - | - | see table at end |

## RD-04 detail - U16 second source
**Land patterns (D, KiCad library geometry):** TI DCT (SSOP-8 2.95x2.8) pads centred at x = +/-1.70 mm, 0.3x1.6 mm (copper 0.90-2.50 mm). Nexperia DP / SOT505-2 (TSSOP-8 3x3) pads at +/-2.15 mm, 1.1x0.4 mm (copper 1.60-2.70 mm). **Not interchangeable**; the TI DCT part is therefore an alternate that needs a board revision, not an assembly-time substitute. Option for the reviewer: TI DCU and Nexperia DC (SOT765-1) both fit VSSOP-8 2.3x2 P0.5, giving a true two-vendor footprint at the cost of a 0.5 mm pitch.

**Pulse width with Nexperia data (C, no TI limits used):** tW = K x REXT x CEXT, K = 1 for CEXT > 10 nF (D). R16 100k 1 %, C13 1 uF X7R +/-10 %: nominal 100 ms. Nexperia gives only typ and max (max/typ = 1.05 at 10k/0.1 uF); **minimum is not specified**. Estimated range 84-117 ms (component tolerance x 1.05 max factor, C); the lower bound is not datasheet-backed. Heartbeat period <= 20 ms -> margin >= 4x even at 84 ms. Conditions checked: REXT 100k >= 1k min at VCC >= 3.0 V (D); CEXT 1 uF > 10 nF (D); no published CEXT maximum found (figures only) -> OPEN. EVT-04c window set to 70-140 ms on every board.

**Behaviour (D, function table) applied to this circuit (N):**
- Power-on: "power-on reset on outputs" -> Q low; R9 100k holds ARM_Q low as well. Relays not armed.
- CLR (= EN) rising edge triggers only with A low and B high. At EN rising, ESP32 is in reset and R8 10k holds RLY_ARM/ARM_B low -> no pulse at power-up or after a reset.
- Brown-out / EN low: CLR low forces Q low -> Q10 off -> Q8 off -> RLY_5V off.
- Retrigger: each B rising edge with A low restarts tW; retrigger time is only in a figure -> verified in EVT-04.
- IOFF: inputs are partial-power-down tolerant (D); B is driven from the same 3V3 domain through R7 1k.
- Sink/drive: VOH >= VCC-0.1 V at -100 uA (D); Q10 gate draws only leakage plus R9 (33 uA).

## RD-05 detail - input clamp
**Selection (D + C):** the SMF28CA TVS on each terminal clamps at 45.4 V at 4.4 A (D), and node DIx_C follows the terminal through the 2.2k only during the surge, so the clamp diode sees up to about 45 V reverse in a positive surge. PMEG4010BEA/CEA (40 V) and BAT54WS (30 V) have no margin; PMEG6010CEJ (60 V) keeps 14.6 V. Hence the 60 V part, as the reviewer allowed.

**Five-input simulation (S, `clamp_candidates_sim.txt`):** diode models fitted to datasheet maximum VF at 25 C; LED, 1N4148W and rail-TVS models assumed.
- Unpowered, all five inputs at -28 V: +5V rail -0.19 V (open) / -0.17 V (1 Mohm), clamp current 12.6 mA each. R1.3 BAT54WS: -0.23 V.
- Powered 5.125 V, one input at -28 V: LED 10.2 mA, 2.2k 320 mW.
- Closed contact 4.18-5.125 V: LED 0.73-1.08 mA.

**New risk found and addressed: hot reverse leakage.** With the contact open the clamp is reverse-biased at about 3.9 V; its leakage flows through D5x and the opto LED. With the R1.3 22k shunt, 44 uA would push the GPIO below VIH (rank-B CTR max 260 %). PMEG6010CEJ is specified at 50 uA max at 60 V, 25 C, and hot leakage is published only as a graph, so 22k was not acceptable. R1.3a lowers the shunt to 4.7k (threshold 181 uA) and the feed to 330R to keep the closed-contact current. **This resistor change is an engineering proposal that the reviewer must accept**; it does not move any net. EVT-06c measures leakage at 85 C (limit 90 uA).

**Not claimed:** +/-28 V continuous miswire immunity. EVT-06d required.

## RD-03 / RD-02
See MAINS-SAFETY-AUDIT.md section 4 and SD-6. No mains-related schematic change in R1.3a.

## RD-07 status (copied to RELEASE_GATES.md)
| Item | Status |
|---|---|
| Architecture | GO |
| Preliminary placement | GO |
| Git review baseline | GO |
| Schematic freeze | CONDITIONAL (RD-04 footprint strategy, RD-05 resistor change, level-C pinouts) |
| Final PCB routing | NO-GO |
| Production | NO-GO |
| 230 VAC | NO-GO |
