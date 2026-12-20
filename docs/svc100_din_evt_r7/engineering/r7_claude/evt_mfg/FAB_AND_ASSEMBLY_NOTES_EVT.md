# SVC-100 DIN EVT — Fabrication & Assembly Notes (R7I, Wi-Fi only)

**ENGINEERING PROTOTYPE — 5 assembled units. Do not build until CNX Smart Solutions confirms the order in writing.**

## 1. Boards
| Board | Qty bare / assembled | Layers | Size | Thickness | Files |
|---|---|---|---|---|---|
| Main (svc100_din_main_evt) | 10 / 5 | 6 (L1 sig, L2 GND, L3 sig, L4 +3V3, L5 GND, L6 sig) | 100 × 85 mm | 1.6 mm nominal (job file 1.54 mm — please confirm your stackup) | `main/gerber/*` |
| HMI (svc100_din_hmi_evt) | 10 / 5 | 2 | 80.1 × 24 mm | 1.6 mm | `hmi/gerber/*` |
| LAN adapter | **not built** | — | — | — | — |

## 2. Fabrication
- FR-4, Tg ≥ 150 °C. Copper: outer 1 oz, inner 0.5–1 oz (tell us what you propose).
- Solder mask both sides, legend both sides. Finish: ENIG preferred (or tell us what you propose).
- Smallest drill 0.2 mm. Tent or plug the vias at the U2 thermal pad.
- **Do not change the copper, clearances or slots. The isolation distances are safety-related (≥ 8.5 mm MAINS ↔ SELV).** Any DFM edit has to be approved by CNX first.
- Electrical test (flying probe) 100 %.

## 3. Assembly
| Item | Requirement |
|---|---|
| BOM / CPL | main: `main_bom_wifi.csv` + `main_cpl_wifi.csv` · HMI: `hmi_bom.csv` + `hmi_cpl_assembly.csv` |
| Not fitted | main: BT1, C25, D39, F5, U5 + LAN group (J9, U17, U18, C61–63, R122, R124–126, R132) · HMI: D42–45, R142–145, J8 |
| Stencil | Close the apertures listed in `STENCIL_CLOSURE_EVT.csv` |
| Process | Bottom SMT → top SMT → THT (selective/hand): J1, J2, J3, J6, JP1, K1–K4, RV1 (+ HMI J7). **PS1 NOT fitted; supply loose with the boards** |
| Consigned parts | per `CONSIGNED_PARTS_EVT.csv` (PS1, relays, fuses, MOV, ESP32 if consigned) |
| Substitution | **None without written approval.** Especially F1/F2, RV1, K1–K4, PS1, R73/R83/R93/R103/R114 (2512 1 W), U11–U15 (optocouplers), J1 |
| Inspection | IPC-A-610 Class 2. Mains-side THT joints (J1, K1–K4, RV1, F1/F2): barrel fill to Class 3. AOI both sides |
| Cleaning | No-clean flux OK. No residue between the MAINS and SELV areas |
| JP1 | Jumper shunt fitted (RS-485 termination on) |
| Marking | Serial label on the bottom side "EVT-R7I-xx", outside the MAINS area |
| Packing | ESD bag per board. PS1 and consigned leftovers returned |
