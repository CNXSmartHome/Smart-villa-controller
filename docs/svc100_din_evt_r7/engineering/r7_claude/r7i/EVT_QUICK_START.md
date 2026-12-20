# SVC-100 DIN — EVT Quick Start Guide (R7I, Wi-Fi only)

> **ENGINEERING PROTOTYPE — NOT A PRODUCT.** No certification. Do not install for a customer, and do not connect 230 VAC, until the gates in the EVT Release Checklist are signed. Only qualified people may work on this unit.

## 1. What is in the EVT unit
| Part | EVT status |
|---|---|
| Main board (ESP32-WROOM-32UE-N4, external antenna U.FL) | Fitted, **Wi-Fi only** |
| HMI board (PWR green, NET blue, SET button) | Fitted. **Relay LEDs R1–R4 are not fitted** (see §4) |
| LAN adapter / WIZ850io | **Not supplied.** J9 not fitted |
| RTC (U5 DS3231 + BT1 battery) | **Not fitted.** Time comes from the network only |
| Relays K1–K4 (G5NB, 5 V coil) | Fitted. Switch **contactor coils only** |
| PS1 IRM-10-5 | Fitted after SELV test T3a |

## 2. Terminals
| Terminal | Pin | Function | EVT note |
|---|---|---|---|
| **J1 (MAINS, 5.08 mm)** | 9 AC L · 7 AC N · 5 COM · 4 OUT1 · 3 OUT2 · 2 OUT3 · 1 OUT4 · 6/8 not used | Mains in + relay contacts | **DO NOT CONNECT until the 230 VAC gate is approved.** Pins 6 and 8 are spacers — leave them empty |
| J2 (RS-485, 3.5 mm) | 1 A · 2 B · 3 GND | Presence sensor (Modbus 9600 8N1) | JP1 fitted = 120 Ω termination |
| J3 (field I/O, 3.5 mm) | 1–4 DI1–DI4 · 5 PLS · 6/7 GND · **8 5V FIELD** | Dry contacts to GND | **J3-8: not powered in EVT (F5 not fitted). Do not connect anything to J3-8 — no sensor supply, and never an external 5 V** |
| J5 USB-C | — | Power for the SELV bench, console, programming | USB alone cannot energize the relays (the relay supply comes from PS1) |
| J6 → HMI J7 | 10-pin PH cable | HMI | Pins 7–10 are not connected (R7I) |

## 3. First power-up on the SELV bench (no mains)
1. Check the HMI cable pinout (pin 1 to pin 1) and that J1 has no wires.
2. Connect USB-C to a computer or a current-limited supply (≤ 0.5 A). PWR LED on.
3. Flash with Codex's firmware for the target **esp32** (`sdkconfig.defaults;sdkconfig.defaults.svc100din`). Auto-program goes through the CH340; SW1 is the BOOT button.
4. Open the console at 115200. You should see "relays de-energized, keep-alive disarmed".
5. Do not apply external 5 V to TP3 / +5V_PSU while PS1 is fitted (jig T3b = measure only).

## 4. Known EVT limitations
| Item | Limitation | Reason |
|---|---|---|
| **J3-8 5V FIELD** | No 5 V output. Do not connect any external supply | No PS1 back-feed path (F5 DNP) |
| **Relay LEDs** | No relay status on the HMI. Check status in the Web UI / Home Assistant | Safety (the relay gates no longer go through the HMI cable) |
| **RTC** | No hardware clock. Time is lost on power loss until the network time is back | U5/BT1 DNP |
| **LAN** | Wi-Fi only. No Ethernet | LAN variant frozen (future) |
| Presence | The current firmware requires a presence sensor on RS-485. Without it, the board stays in failsafe and the relays cannot be commanded (finding I7-1, waiting for a decision) | firmware profile |
| Firmware update | By USB only, done by CNX. No OTA | F4 |
| SET button | Short = beep, long = provisioning mode | No factory reset on the DIN board |

## 5. Installation (only after the customer-install gate)
- Licensed electrician only, in a closed and locked consumer unit, with an RCD/MCB upstream.
- Relays → **contactor coils only.** Every circuit needs a manual bypass switch.
- Keep the 230 V wiring (J1) apart from the SELV wiring (J2/J3/antenna). Do not route them in the same channel.
- When the device leaves a site: CNX erases the flash (Wi-Fi / MQTT credentials).
