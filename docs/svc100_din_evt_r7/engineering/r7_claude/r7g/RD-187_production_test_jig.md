# RD-187 — Production test jig (SELV only)

**Scope:** functional test of the assembled main board (and the HMI/LAN as plug-ins) on **SELV only**. No mains is connected to the fixture, and the fixture has **no mains inlet**. Mains tests are §6 and belong to a qualified test house.

## 1. Fixture concept (CAD in `_review_export/R7G_mfg_pkg/jig/`)
| Part | Description |
|---|---|
| Probe plate | 130 × 115 × 10 mm (POM or FR4), 30 × Ø1.67 holes for R75 receptacles + P75 probes on the 30 bottom test points (drill table `svc100_din_jig_drill_table_r7g.csv`) |
| Location | 3 × Ø2.9 locating pins in H1–H3 (Ø3.2), on Ø6 support posts. 55 edge support posts (3 × 3 mm) placed only where no bottom courtyard is within 1.5 mm |
| Board height | board bottom 6 mm above the plate (bottom parts ≤ 4 mm) |
| Press plate | 8 × Ø5 POM pushers on top-side spots free of courtyards (1.5 mm margin), near the TP clusters; actuated by a toggle clamp |
| Plug-ins (operator) | USB-C cable (J5); push-in ferrule harness into J2 (RS-485) and J3 (DI1–4, PLS, GND, 5V field); golden HMI board on J6; golden LAN adapter + WIZ850io on J9 (LAN variant) |
| Interface box | 2-channel 0–6 V current-limited supply, 32-ch relay/mux + DMM or a MCU test head, USB-RS485 adapter, 5 dry-contact relays for DI/PLS, Ethernet switch + PC |
| CAD | `svc100_din_jig_probe_plate_r7g.step/.stl`, `svc100_din_jig_press_plate_r7g.step/.stl`, `svc100_din_jig_assembly_r7g.step`, generator `gen_jig_r7g.py` |

**Safety rules for the fixture:**
- no mains in the fixture;
- J1 (MAINS terminal) is never probed;
- the supply into TP3 (+5V_PSU) is limited to 5.2 V / 0.6 A.

**Amended R7H RD-192:** no external supply on TP3 / +5V_PSU while PS1 is fitted (no back-feed into the PS1 output) until Mean Well evidence supports it. T3 is split: T3a runs before PS1 is fitted (staged assembly); T3b checks D1 blocking with PS1 fitted, measuring TP3 only. The TP3 probe is measure-only in the PS1-fitted program. See `../r7h/RD-192_certification_evidence.md` §4.

## 2. Test sequence (one board, about 90 s target)
| # | Step | Stimulus | Measurement (TP / interface) | Limit |
|---|---|---|---|---|
| T1 | Short check | none | resistance TP3–TP2, TP4–TP2, TP5–TP2, TP6–TP2 | > 100 Ω (no short) |
| T2 | USB power | USB 5 V on J5 (current-limited 0.5 A) | TP6 VBUS, TP26 USB_EN high, TP4 +5V, TP5 +3V3, TP7 EN | 4.75–5.25 V / 3.20–3.40 V; EN high after about 200 ms |
| T3a | PSU path (**PS1 NOT fitted** — staged, R7H RD-192) | 5.1 V / 0.6 A into TP3 (+5V_PSU), USB connected | TP25 PSU_OK high, TP26 USB_EN **low**, TP1 PSU_SENSE about 3.2 V | as interface spec §3 |
| T3b | D1 blocking (**PS1 fitted, no supply on TP3**, R7H RD-192) | USB on J5 only | TP3 voltage **measure only** | < 0.2 V (record) |
| T4 | Programming | CH340 auto-program via J5 | flash test firmware, read MAC/flash ID | pass/fail |
| T5 | Strap / boot | reset | TP8 IO0 high at run; boot log on TP9/TP10 | — |
| T6 | Relay drive (inhibit OFF) | test FW: gates on, **no** RLY_ARM toggling | TP17–20 GATE high; TP15 RLY_5V **0 V**; TP16 RLY_INH high | keep-alive barrier works |
| T7 | Relay drive (inhibit ON) | gates on + RLY_ARM toggling (15 ms) | TP30 ARM_Q high, TP16 low, TP15 ≈ 5 V; TP21–24 COIL ≈ 0 V (coil energised) | coil current 35–45 mA each |
| T8 | Keep-alive timeout | stop toggling | TP30 falls; t_W measured on TP30 | 80–125 ms (record) |
| T9 | EN inhibit | pull EN low (via TP7 relay) during T7 | TP15 RLY_5V off immediately | < 1 ms |
| T10 | DI1–DI4, PLS | close each dry contact J3-n to GND | read GPIO by FW (and edge time for PLS) | correct channel, no crosstalk |
| T11 | RS-485 | loopback via USB-RS485, 9600 and 115200 | frame echo by FW | 0 errors / 1000 bytes |
| T12 | HMI | golden HMI on J6 | SET button read, NET LED, R1–R4 LEDs (photo-sensor or operator) | pass/fail |
| T13 | LAN (LAN variant) | golden adapter + WIZ850io | VERSIONR = 0x04, link up, ping | pass/fail |
| T14 | Wi-Fi | test AP in the fixture shield box | RSSI at fixed distance, TX power setting read back = 60 (0.25 dBm) | RSSI window per golden unit |
| T15 | Final firmware | flash production image, write serial/label | read back | — |

The relays are energised **without any load or mains** (T7). Contact continuity, if wanted, is checked with SELV (≤ 5 V / 10 mA) through ferrule wires in J1 **only in a fixture without any mains connection**, and only with relays K1–K4 fitted.

## 3. HMI board test (separate small fixture)
10-way PH cable from a tester: drive H_R1–R4 / H_STAT high, check LEDs (photo-sensor), read the SET button. 3.3 V supply, current limited 20 mA.

## 4. LAN adapter test
Continuity of the 16-way IDC + adapter J1 → J2/J3 (RD-166 pinout) on a cable tester. Functional W5500 test in T13.

## 5. Records
Serial, MAC, firmware hash, each measured value, operator and date: stored per unit (CSV). Fails are quarantined.

## 6. MAINS tests (not part of this jig, qualified lab or trained personnel only)
- **100 % production:** electric strength (hi-pot) MAINS ↔ SELV at the level the assessor sets, and a functional mains power-up. Both in a dedicated, interlocked mains test station.
- **Type tests (EVT/DVT, lab):** insulation, creepage/clearance measurement, IP20 test finger, temperature rise at 4 × rated load, fuse/RV1 behaviour, glow-wire, EMC/ESD/surge (RD-189).
