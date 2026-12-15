# SVC-100 DIN R1.3b - EVT-TEST-PLAN

> R1.3b (RD-12): EVT-04c temperature characterization; EVT-06 wetting vs LED current; EVT-06c leakage measured separately; EVT-06d tightened, partial powering prohibited; EVT-13a PSU inrush on the upstream fuse; EVT-14 classified as screening; EVT-15 limited to the contactor rating.

> R1.3a: EVT-04c window updated for the Nexperia U16; EVT-03b (LAN SKU boot), EVT-06c (clamp leakage, hot), EVT-06d (+/-28 V miswire), EVT-15 (consumer-unit temperature) added.

All entries: **not tested**. Phase A-B: no 230 V on the board. Results of A-B do not approve mains operation. Each result is recorded as **T** evidence.

## Phase A: low voltage (bench 5 V at TP3, PS1 not fitted, J1 not connected)
| ID | Test | Points | Pass criteria |
|---|---|---|---|
| EVT-01 | Short check, current-limited power-up 100 mA | TP2-TP5 | +3V3 = 3.3 V +-3 % |
| EVT-01b | Buck with L1 XAL4030-472MEC: load step 0.1-0.7 A, 1 A/us; output short | TP5, L1 current probe | overshoot <= 5 %, no oscillation; L1 peak current recorded during short |
| EVT-02 | USB: (a) inrush, 10 plugs (b) hot-plug with 2 m cable (c) `lsusb -v` bMaxPower (d) current from plug-in to enumeration, LAN SKU, field load connected (e) PSU->USB and USB->PSU, 20 each | VBUS current probe, U8.1, TP6, TP4, TP25, TP26 | (a) <= 500 mA after plug-in transient (b) U8.1 <= 6.5 V (c) record (d) <= 100 mA before configuration (e) no back-feed into VBUS; reset allowed, must reboot, relays never click |
| EVT-03 | Diagnostic mode: flash 20 times; 30 min with Wi-Fi off; ETH_RST low confirmed; VBUS 4.40 V and 4.75 V | TP4, TP5, TP7, TP1 | no brown-out, +5V >= 4.0 V, PSU_SENSE = 0, J3.8 = 0 V |
| EVT-04 | Relay fail-safe, 100 cycles per case, HMI fitted and removed: power-up, EN reset, DTR/RTS auto-reset, brown-out slow and fast, download mode, flashing, WDT reset, software reset, heartbeat held high, held low, stopped; GPIO12 strap read 100 boots | TP7, TP15, TP16, TP17-24, TP29, TP30 | no contact closure unless commanded; boot 100/100 with 3.3 V flash |
| EVT-04b | Cutoff time: last heartbeat edge -> RLY_5V off -> relay contact open -> contactor open; 3 boards, 25 C and 70 C | TP29, TP30, TP15, contact sense | relay contact open <= 250 ms after last edge; contactor time recorded |
| EVT-04c | (1) Production test on every board at 20-30 C: measure tW at TP30 after one trigger; short Q1 D-S (fixture), stop heartbeat, confirm RLY_5V drops. (2) Characterization on 3 boards in a chamber at -10, 25, 55, 70, 85 C (board ambient): tW after one trigger and after retriggering every 20 ms | TP30, TP15 | (1) tW 70-140 ms; RLY_5V off. (2) tW stays > 4x the 20 ms heartbeat period (> 80 ms is the design target, > 40 ms absolute) and < 200 ms at every temperature; record the curve. Nexperia gives no tW minimum, so these are measured limits |
| EVT-03b | LAN SKU boot with R123 fitted (RD-01): serial flashing via CH340C auto-reset, W5500 init after firmware releases ETH_RST, ROM boot log absent but application log present on UART0 at 115200; repeat on the WiFi-only SKU | U2, U7, J5 | all three pass on 3 boards per SKU |
| EVT-06c | Clamp leakage, inputs open, board powered, chamber 25/70/85 C. Measure separately: (i) clamp leakage directly: current into D6x cathode with a series micro-ammeter or the voltage across a 10k sense resistor inserted in the D6x anode-GND path on an instrumented board; (ii) shunt current = V(DIx_A-DIx_C)/4.7k; (iii) LED current = feed current (V across R70/80/90/100/111 / 330R) minus shunt current; (iv) TVS (D3x) leakage with the terminal disconnected from the 2.2k on the same board; (v) GPIO state | D6x, DIx_A-DIx_C, R70.., D3x | diode leakage < 90 uA at 85 C (target; typical graph value 60-70 uA); no input reads closed at any temperature; record all four currents |
| EVT-06d | Miswire +28 V and -28 V on each input and on all five together, powered and unpowered, 1 h each, enclosure closed | J3, J4, +5V, +3V3, RLY_5V, EN | No damage; inputs recover. **Unpowered:** +5V, +3V3 and RLY_5V each within -0.25 .. +0.10 V for the whole hour (S predicts -0.19 V on +5V at -28 V); EN stays low; no LED, UART or radio activity; **any partial powering of the board from the inputs is a FAIL**. Only after this may +/-28 V immunity be claimed |
| EVT-05 | RS485 with SDM120M / DDSU666 at 9600 bps | TP11-TP14 | 10,000 polls, no CRC error |
| EVT-06 | Inputs: (a) 10,000 pulses at 25 Hz, 15/25 ms, 100 m cable (b) +28 V and -28 V on each input 10 min, powered (c) same, unpowered: measure +5V and +3V3 (d) -28 V on all five, 1 h, enclosure closed (e) with a 0R contact, measure separately the contact (wetting) current in series with the contact and the opto LED current (feed current minus V(A-C)/4.7k); (f) CTR at the actual LED current on 10 rank-B parts: IF 0.7 mA, VCE 0.4 V, 25 and 85 C | TP27, TP4, TP5, R(2512) temperature | (a) no missed/extra count (b) no damage (c) +5V not below -0.3 V, +3V3 not above 0.3 V, normal after power-up (d) resistor <= 125 C, no discoloration (e) wetting 0.9-1.3 mA, LED 0.7-1.1 mA (S: 0.94-1.29 / 0.73-1.08 mA) (f) Ic >= 110 uA at 85 C with 47k pull-up (2x margin), or per the RD-09 pull-up decision |
| EVT-07 | Hot restart at 25, 45, 50, 60, 70 C per POWER-BUDGET | TP15, TP21-24, coil R | 20/20 pull-in per relay, 3 boards; must-operate >= 10 % below coil V min |
| EVT-08 | LAN link, iperf, 100 resets, Y1 frequency and drive level | XO active probe | +-30 ppm; <= 100 uW |

## Phase B: mechanical
| ID | Test | Pass criteria |
|---|---|---|
| EVT-09 | Printed enclosure: rail, NN-HT24 cover, screws, coax, HMI cable, USB and RJ45 plugs together, 2.5 mm2 wires, screwdriver, RJ45 blanking cover, RV1 barrier; test finger and test wire at every opening | 4 RSS-only gaps assemble; blanking cover captive; no live part reachable |

## Phase C: 230 V, only in a lab the safety reviewer has approved in writing
| ID | Test | Pass criteria |
|---|---|---|
| EVT-10 | Enclosure temperature in a closed consumer unit, full load, 4 h | air inside <= 70 C; all parts within rating |
| EVT-11 | Hi-pot, insulation resistance, impulse | per the product standard named by the reviewer (SD-2) |
| EVT-12 | Surge L-N 1, 2, 4 kV with and without the SD-3 SPD | PS1 undamaged; record at which level F1 opens |
| EVT-15 | Temperature inside the closed IP65 consumer unit, contactor energized, 4 loads at rated current, start at 25 C room | K1-K4, contactor, consumer-unit air | **Stop the test if the air next to the contactor reaches 40 C (NCH8 rated -5 to +40 C)**. No operation above 40 C unless CHINT supplies written derating limits. Record the rise; derate per CHINT data only |
| EVT-13 | Abnormal: RV1 overvoltage with barrier; short-circuit of each F1-functional gap (COM-OUTx, OUTx-OUTy) with the SD-1 gG fuse; output short | no fire, no exposed live part, PS1 and J1 undamaged |
| EVT-14 | NCH8 contactors x4, 10,000 cycles with the SD-5 suppressor; coil inrush waveform, pick-up and holding VA, drop-out time measured. **Classification: initial endurance screening only, not lifetime qualification**; product life is taken from CHINT data or a separate qualification. Run in an approved laboratory if CHINT does not supply the coil data (RD-10) | F2 and the upstream fuse do not open, no welding, no relay contact damage; VA and inrush recorded |
| EVT-13a | PS1 cold start 1,000 power cycles (30 s off) through FR10GG50V2 at 230 VAC, approved laboratory | upstream fuse | no opening; fuse cold resistance change < 10 % |
