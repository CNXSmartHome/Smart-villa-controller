# SVC-100 DIN R1.3 - RELAY-HEARTBEAT-ANALYSIS

**Evidence classes:** D = datasheet value read, N = netlist exported by KiCad (`netlist_check.txt`), C = calculation (`design_calc.txt`), S = simulation, T = physical test, A = assumption. Nothing in this document is T. **No PASS is claimed.**

GPIO12 = `RLY_ARM` (conditional approval) and GPIO39 = `PSU_SENSE` are kept. GPIO23/19/18/4 relay drive is unchanged.

## 1. Decision: replace the charge pump with a retriggerable monostable
| Option | ON evidence | OFF / timeout evidence | Single fault that keeps the relays armed | Parts |
|---|---|---|---|---|
| R1.2 charge pump (C13, D38, C14, R9) | Q10 VGS 1.84-2.42 V: **below the 2.5 V point where AO3400A RDS(on) is specified**, so ON relied on VGS(th) only | 58-404 ms, set by C14, R9 and diode leakage | **C13 short**: a static high on GPIO12 then holds ARM_DC high = armed without a heartbeat | 4 |
| Schmitt trigger + RC (e.g. 74LVC1G14) | logic level | RC + AC coupling, same as pump | same AC-coupling capacitor fault | 3-4 |
| Watchdog supervisor (TPS3823/TPS3430 class) | logic level | fixed timeout | none, but the output is a **reset pulse that repeats** on timeout: relay supply would toggle unless a latch is added | 3+ latch |
| **Selected: SN74LVC1G123 (U16)** | Q = VOH >= VCC-0.1 V (D) drives Q10 at >= 3.1 V, inside the 2.5 V RDS(on) specification | edge-triggered: static high or static low cannot hold Q; timeout tw = K x Rext x Cext | Rext open: Q could stay high after one trigger (latent). Detected by the factory timeout test EVT-04c | 1 IC + R16 + C13 + C17 |

The monostable is the simplest option for which both states rest on datasheet points rather than on a threshold.

## 2. Circuit (N)
| Ref.pin | Net | Function |
|---|---|---|
| U2.14 (GPIO12) - R7 1k | `RLY_ARM` -> `ARM_B` | heartbeat, series 1k |
| R8 10k | `RLY_ARM` - GND | strap low at reset |
| U16.1 A | GND | trigger only on B rising |
| U16.2 B | `ARM_B` | trigger input (Schmitt) |
| U16.3 CLR | `EN` | EN low forces Q low |
| U16.7 Rext/Cext, R16 100k 1% from +3V3 | `ARM_RC` | timing |
| U16.6 Cext, C13 1 uF | `ARM_CX` | timing |
| U16.5 Q, R9 100k to GND | `ARM_Q` -> Q10.1 | Q10 gate, held off when U16 unpowered |
| Q10 (D) - Q7 (S) in series | `RLY_INH_A` | Q7 gate = EN |
| R6 10k | `+5V_PSU` - `RLY_INH` | Q8 gate pull-up |
| Q8 AO3401A | `+5V_PSU` -> `RLY_5V` | coil supply |

Pinout from the TI datasheet: 1 A, 2 B, 3 CLR, 4 GND, 5 Q, 6 Cext, 7 Rext/Cext, 8 VCC (D). Removed: C14, D38 (N, `netlist_diff_R1.2_R1.3.md`).

## 3. ON state
| Item | Value | Class |
|---|---|---|
| Sink current through Q7 + Q10 | 5.125 V / 10k = 0.51 mA max | C |
| Q10 VGS | U16 VOH >= VCC - 0.1 V at IOH -100 uA, so >= 3.10 V (R9 load 33 uA) | D + C |
| Q7 VGS | EN >= 3.2 V | C |
| Q7, Q10 RDS(on) | <= 48 mohm at VGS 2.5 V (applies, both VGS >= 3.1 V) | D |
| `RLY_INH` low level | about 49 uV | C |
| Q8 VGS | -4.71 V at 70 C ambient (PSU valley), magnitude above the -4.5 V specification point | C |
| Q8 RDS(on) | <= 60 mohm at VGS -4.5 V (AOS product page; an older datasheet says 55) | D |

## 4. OFF state and cutoff time
| Step | Time | Class |
|---|---|---|
| Last rising edge on B -> Q falls | tw = K x Rext x Cext. K 0.9-1.3 from the TI figure; check point 10k/10nF = 100-110 us at 3.3 V | D (plot) |
| tw with Rext 100k 1 %, Cext 1 uF X5R (-10 % tolerance, -15 % temperature, -10 % DC bias) | **61-166 ms** | C, A |
| Q8 off after Q10 opens: 10k x 645 pF to |Vth| 0.5 V = 15 us; gate charge 7 nC / 0.51 mA = 14 us | <= 23 us | D + C |
| Q7/Q10 leakage holding Q8 slightly on | <= 10 mV gate drive (IDSS 1 uA not read) | A |
| Relay K1-K4 release with the 1N4148W freewheel clamp | **not known**: G5NB release time was not readable; a plain diode clamp lengthens release | T needed (EVT-04b) |
| Contactor drop-out | NCH8 drop-out 20-75 % Us; time not read | D (range), T needed |

Cutoff is therefore stated as **tw (61-166 ms) + 23 us + relay release (to be measured) + contactor drop-out (to be measured)**. VGS(th) is not used to decide ON or OFF anywhere above.

Acceptance (EVT-04b): from the last heartbeat edge to the relay contact opening <= 250 ms, on 3 boards at 25 C and 70 C, 4 relays energised.

## 5. Transients and strapping
| Case | Behaviour | Class |
|---|---|---|
| EN low (power-up, brown-out, EN reset, auto-reset by DTR/RTS) | CLR low -> Q low regardless of B; Q7 also off | D (function table), N |
| EN rising | CLR rising triggers only if A low **and B high**; B = GPIO12 held low by R8 | D, N |
| GPIO12 during ROM boot and download mode | MTDI input with internal pull-down, not driven | D |
| Strap sampling | GPIO12 must read 0 for 3.3 V flash (WROOM-32UE). R8 10k + B input leakage +-1 uA -> about 10 mV | D + C |
| Strap hold time | tSU 0 ms, tH 1 ms after CHIP_PU [Espressif]. The app configures GPIO12 as output long after 1 ms | D |
| Heartbeat HIGH or LOW held (task hang) | no edge -> Q low after tw | D |
| Single glitch edge during flashing | arms for <= 166 ms; relays still need GATEx high, which are hi-Z with 4.7k pull-downs during flashing | D, N |
| Watchdog reset, software reset (EN stays high) | GPIOs return to input -> no edges -> Q low after tw; GATEx also low | D |

## 6. Firmware requirements
1. Toggle GPIO12 from the control task itself, once per loop, so that a rising edge occurs at least every 20 ms (3.1x margin to tw min).
2. Never generate the heartbeat with LEDC, RMT, MCPWM, a hardware timer or a timer ISR: these keep running when the control task hangs.
3. Start the heartbeat only after the relay self-test, and stop it on any fault.
4. Read back `RLY_5V` (TP15) through the production test, not in normal operation (no spare ADC pin is assigned).

## 7. Fault separation (SD-9)
| Fault | Detected | Outcome | Residual |
|---|---|---|---|
| Firmware hang | yes, heartbeat stops | all relays off after tw + release | heartbeat generated by hardware timer: forbidden by requirement 2, verified by code review and EVT-04 |
| Q1-Q4 short D-S | no | that channel follows `RLY_5V` (on while armed) | contactor aux contact to a DI would let firmware detect it and stop the heartbeat |
| Q8 short, or Q7 and Q10 both short | no (latent) | master inhibit lost; per-channel drive still works | factory test EVT-04c |
| U16 Rext open | no (latent) | Q may stay high after one trigger | factory test EVT-04c measures tw on every board |
| Welded K1-K4 or contactor contacts | no | output stays on, electronics cannot open it | aux contact to a DI for alarm; isolate with the breaker |

## 8. Supply risk
TI listed SN74LVC1G123 DCT/DCU as active but out of stock when checked, with a 26-week lead time at DigiKey for DCUT. TI lists TPUL1G113 as a newer pin-to-pin device in preview. **OPEN:** a second source or alternative must be named before release (Nexperia 74LVC1G123 has not been checked for pinout).
