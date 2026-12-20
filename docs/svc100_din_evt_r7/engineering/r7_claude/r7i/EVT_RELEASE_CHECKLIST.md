# SVC-100 DIN — EVT Release Checklist (single list, R7I freeze, Wi-Fi only, 5 units)

Owners: **USER** = CNX / Taweesak (decisions, approvals, ordering, contact with external parties) · **CLAUDE** = hardware/DFM/BOM/safety documents · **CODEX** = firmware · **ASSESSOR** = independent safety assessor · **FAB** = PCB/PCBA maker · **LAB** = test house / qualified person · **ELEC** = licensed electrician.
Status: ✅ done (with evidence) · ⬜ open · ⚠ open + condition. Each stage needs the previous stage closed.

## Stage 1 — Before ordering the prototype (5 EVT units)
| # | Item | Owner | Status | Evidence |
|---|---|---|---|---|
| 1.1 | Hardware freeze R7I (H1 closed, fiducials, F5 DNP, HMI LED DNP) | CLAUDE | ✅ | R7I_REPORT, R7I_FREEZE |
| 1.2 | DRC 0 errors, ERC 0, netlist parity, MAINS copper unchanged | CLAUDE | ✅ | evidence/R7I_* |
| 1.3 | BOM integrity + DNP per reference, Wi-Fi variant | CLAUDE | ✅ | R7I_bom_integrity.txt |
| 1.4 | Package per-file audit + SHA-256 | CLAUDE | ✅ | R7I_package_file_audit.csv |
| 1.5 | HMI cable fault analysis (74 cases, 0 relay activation) | CLAUDE | ✅ | R7I_hmi_cable_fmea.csv |
| 1.6 | **Independent review of the MAINS layout + product standard/OVC/PD**, with written permission to build an EVT (questions B1–B3) | ASSESSOR (USER contacts) | ⬜ | — |
| 1.7 | **DFM confirmation** (A1–A14): stackup 1.6 mm, 0.2 mm drill, via tenting, panel/rails, stencil closure, PS1 not fitted | FAB (USER contacts) | ⬜ | — |
| 1.8 | PS1 purchase rule (TÜV EN 61558 label) + photo at incoming | USER / FAB | ⚠ rule ready | — |
| 1.9 | **User approves the R7I package and the question list before anything is sent** | USER | ⬜ | — |
| 1.10 | Order PCB/PCBA (after 1.6–1.9) | USER | ⬜ not allowed yet | — |

## Stage 2 — Before 230 VAC (lab, qualified person, isolation transformer + RCD)
| # | Item | Owner | Status |
|---|---|---|---|
| 2.1 | SELV bench T1–T3a (before PS1), T3b (PS1 fitted, measure only), T4–T15 without mains | CLAUDE (procedure) + LAB | ⬜ |
| 2.2 | **F16** build target guard + regression (esp32 builds, esp32s3 fails) | CODEX | ⬜ |
| 2.3 | FW-03 SELV evidence: default-off, EN inhibit, ARM edge loss, **t_W measured** (H3 decision) | CODEX + LAB | ⬜ |
| 2.4 | **F1** /api/io gate, **F2** confirm, **F3** OTA self-test | CODEX | ⬜ |
| 2.5 | CB DE 2-043198 in the evidence set, verified VALID on IECEE | CLAUDE | ✅ |
| 2.6 | PS1 OVC III + conditions of acceptability (report CN244P0C 001, or the assessor accepts) | USER → Mean Well / ASSESSOR | ⬜ |
| 2.7 | Relay evidence VDE 137575 / assessor acceptance (G2) | USER → Omron / ASSESSOR | ⬜ |
| 2.8 | Electric strength / insulation resistance on every unit before mains, IP20 test finger on 1 sample (unit #3) | LAB | ⬜ |
| 2.9 | Fuse breaking capacity vs the installation point (G14), screw G10, relay case G4 | ASSESSOR | ⬜ |
| 2.10 | **Written approval to energize the EVT in the lab** | ASSESSOR | ⬜ |

## Stage 3 — Before installing at a customer site (pilot)
| # | Item | Owner | Status |
|---|---|---|---|
| 3.1 | G1–G14 closed for limited pilot use (including G7 installation instructions, G11 GWT, type tests the assessor requires) | ASSESSOR | ⬜ |
| 3.2 | **FW-05 Wi-Fi + provisioning (with a timeout for a stuck SET) + RF policy TH/15 dBm (F7)** | CODEX | ⬜ |
| 3.3 | **FW-07 MQTT local broker + F5 (stale/replay)**; F6: broker on the site LAN only, or TLS with a CA | CODEX | ⬜ |
| 3.4 | Single MQTT contract (StayLock SVC-100-MQTT v1.1 vs 40_MQTT) | CODEX + USER | ⬜ |
| 3.5 | **I7-1 / F9** behaviour without a presence sensor (required sensor, or a profile option) | CODEX + USER | ⬜ |
| 3.6 | F8 no relay chatter under Wi-Fi load; F15 RS-485 mode on the bench | CODEX + LAB | ⬜ |
| 3.7 | F4a OTA disabled. **F4b–e risk acceptance in writing** (locked panel, USB updates by CNX, erase at device return) | USER (sign) + CODEX (verify) | ⚠ |
| 3.8 | Install by ELEC: contactors only + manual bypass + RCD/MCB. J3-8 not connected. Separate 230 V and SELV wiring | ELEC | ⬜ |
| 3.9 | Pilot agreement with the site owner (prototype status, rollback, CNX contact, liability) | USER | ⬜ |
| 3.10 | Quick Start / installation manual issued (EVT_QUICK_START) | CLAUDE | ✅ draft |

## Future Improvements (evaluated as not needed for EVT or the pilot)
- Relay LEDs through an I2C expander.
- Fitting F5 again / a protection diode on +5V_FIELD (after Mean Well answers).
- LAN variant and WIZ850io adapter.
- RTC.
- Series resistor on LED_STAT (unless the assessor requires it).
- H2 coil indication.
- F11, F13.
- Secure Boot / FE / signing / OTA **for production** (the pilot uses the 3.7 conditions).
- Cost reduction; full production jig.
