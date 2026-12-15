# SVC-100 DIN R1.3a - EVT-TEST-PLAN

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
| EVT-04c | Production test on every board: measure tW at TP30 after one trigger; short Q1 D-S (fixture) and confirm stopping the heartbeat drops RLY_5V | TP30, TP15 | tW 70-140 ms (Nexperia typ 100 ms; window covers R 1 %, C +/-10 %, datasheet max +5 %; minimum is not specified by Nexperia so the lower limit is a production limit, not a datasheet limit); RLY_5V off |
| EVT-03b | LAN SKU boot with R123 fitted (RD-01): serial flashing via CH340C auto-reset, W5500 init after firmware releases ETH_RST, ROM boot log absent but application log present on UART0 at 115200; repeat on the WiFi-only SKU | U2, U7, J5 | all three pass on 3 boards per SKU |
| EVT-06c | Clamp leakage: inputs open, board powered, chamber at 25/70/85 C; measure the voltage across R72/R82/R92/R102/R113 and GPIO state | DIx_A-DIx_C | no input reads closed; leakage < 90 uA (half the 181 uA threshold) at 85 C |
| EVT-06d | Miswire +28 V and -28 V on each input and on all five together, powered and unpowered, 1 h | J3, J4 | no damage, +5V rail stays within -0.3..+5.5 V unpowered; inputs recover. Only after this may +/-28 V immunity be claimed |
| EVT-05 | RS485 with SDM120M / DDSU666 at 9600 bps | TP11-TP14 | 10,000 polls, no CRC error |
| EVT-06 | Inputs: (a) 10,000 pulses at 25 Hz, 15/25 ms, 100 m cable (b) +28 V and -28 V on each input 10 min, powered (c) same, unpowered: measure +5V and +3V3 (d) -28 V on all five, 1 h, enclosure closed (e) wetting current with a 0R contact | TP27, TP4, TP5, R(2512) temperature | (a) no missed/extra count (b) no damage (c) +5V not below -0.3 V, +3V3 not above 0.3 V, normal after power-up (d) resistor <= 125 C, no discoloration (e) 0.7-1.3 mA |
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
| EVT-15 | Temperature rise inside the closed IP65 consumer unit with the contactor energized and 4 loads at rated current | K1-K4, contactor | contactor ambient within its rating; derating applied if above 40 C |
| EVT-13 | Abnormal: RV1 overvoltage with barrier; short-circuit of each F1-functional gap (COM-OUTx, OUTx-OUTy) with the SD-1 gG fuse; output short | no fire, no exposed live part, PS1 and J1 undamaged |
| EVT-14 | NCH8 contactors x4, 10,000 cycles with the SD-5 suppressor; coil inrush and holding VA measured | F2 does not open, no welding; VA recorded |
