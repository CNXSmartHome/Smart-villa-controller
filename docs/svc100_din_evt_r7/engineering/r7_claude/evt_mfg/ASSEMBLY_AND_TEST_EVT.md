# EVT assembly and test procedure (traveler per unit) — R7I, Wi-Fi only

Each unit gets a record sheet: serial EVT-R7I-01…05, the date of each step, the signature of the person who did it, and the measured values.
**Stage A/B = SELV only (no mains).** Stage C/D is allowed only after the gate in `EVT_RELEASE_CHECKLIST.md` is signed.

## A. Incoming (as soon as the PCBA arrives)
| # | Check | Pass |
|---|---|---|
| A1 | Visual + compare against the assembly drawing: DNP parts not fitted (main BT1, C25, D39, F5, U5, LAN group; HMI D42–45, R142–145, J8) | matches |
| A2 | Mains-side THT joints: J1, K1–K4, RV1, F1/F2 — full barrel fill, no solder bridge, **no residue/solder ball in the gap between MAINS and SELV** | Class 3 fill |
| A3 | Part markings on the safety parts match the BOM (F1/F2 3403.0279.11, RV1 TMOV14RP300E, K1–K4 G5NB-1A4-EL-HA DC5, U11–U15 LTV-817S) | matches |
| A4 | PS1 (loose): photo of the label with **TÜV EN 61558** / date code; record it | label OK |
| A5 | HMI cable: continuity 1:1 pin 1–10, no short between neighbouring pins (meter) | 10/10 |

## B. SELV bench (USB / current-limited supply, PS1 **not yet fitted**)
Follows RD-187 (amended in R7H). Summary:
| # | Step | Limit |
|---|---|---|
| B1 (T1) | Resistance TP3/TP4/TP5/TP6 to TP2 | > 100 Ω |
| B2 (T2) | USB 0.5 A limit: VBUS, +5V, +3V3, EN | 4.75–5.25 V / 3.20–3.40 V |
| B3 (T3a) | 5.1 V / 0.6 A into TP3 (**PS1 not fitted only**): PSU_OK high, USB_EN low, PSU_SENSE ≈ 3.2 V | interface spec §3 |
| B4 (T4) | Flash Codex firmware for **target esp32** (build passes F16) | MAC / flash ID read |
| B5 (T5–T9) | Strap/boot, gates on with no ARM → RLY_5V 0 V; with ARM toggling → coils on (35–45 mA, test supply on TP3, PS1 not fitted); measure **t_W** on TP30; EN inhibit < 1 ms | t_W 80–125 ms (record) |
| B6 (T10–T12) | DI1–4/PLS, RS-485 loopback, HMI (SET, NET LED, PWR LED). **Relay LEDs not fitted — do not test** | pass |
| B7 (T14) | Wi-Fi RSSI (once FW-05 exists) | record |

## C. Fit PS1 (after B passes)
| # | Step |
|---|---|
| C1 | Hand-solder PS1 (IRM-10-5). Barrel fill to Class 3. Clean |
| C2 | **T3b:** USB only, **measure** TP3 < 0.2 V. Never apply a supply to TP3 again |
| C3 | Unit #3 → safety sample for the assessor / test house (not used in the field) |

## D. 230 VAC in the lab — **NOT ALLOWED until checklist stage 2 (2.1–2.10) is signed**
- Qualified person, isolation transformer + RCD, the unit in its closed enclosure.
- Hi-pot / IR on every unit before the first mains power.
- First power-up: no load, then contactor coils only.

## E. Mechanical / final assembly
| # | Step |
|---|---|
| E1 | Fit the main board + HMI into the R7G T2 FPC enclosure (screws per mech) |
| E2 | Route the U.FL antenna cable as in RD-169/RD-167: up the HMI side, held by both clips. **Keep it away from the K1–K4 cases** (record photo) |
| E3 | Plug the HMI cable (pin 1 to pin 1). Check the lock |
| E4 | Labels: "ENGINEERING PROTOTYPE — NOT FOR SALE", serial, "J3-8 NOT USED" |
| E5 | Final record: firmware version, MAC, t_W, test results, photo |

## F. Customer pilot — **NOT ALLOWED until checklist stage 3 is signed** (licensed electrician, contactors + bypass, pilot agreement)
