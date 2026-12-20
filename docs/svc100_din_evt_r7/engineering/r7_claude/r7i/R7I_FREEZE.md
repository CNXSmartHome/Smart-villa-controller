# R7I — Hardware Engineering Freeze: EVT, Wi-Fi only, 5 units

**Status: FROZEN at commit `7f0db57` + the documents in this round.** No new revision was made: none of the checks below found a defect that blocks safety or manufacturing.
The freeze is not an approval to manufacture or energize. Those still need the gates in `EVT_RELEASE_CHECKLIST.md`.

| Frozen item | Value |
|---|---|
| Main board | `rd140_claude/svc100_din_main_evt.kicad_pcb`, sha256 in `evidence/R7I_SHA256.txt` (verified again 8/8 OK) |
| HMI board | `svc100_din_hmi_evt/svc100_din_hmi_evt.kicad_pcb` |
| Variant | **Wi-Fi only**: `main_bom_wifi.csv` + `main_cpl_wifi.csv`. The LAN adapter is not built. WIZ850io unchanged |
| Package | `_review_export/R7I_mfg_pkg/` + zip sha256 `6c1c82c8…274d` |

## 1. Mean Well CB certificate DE 2-043198 (IEC 61558) — added to the evidence set
**File:** `evidence/vendor/MeanWell_IRM-05_10_CB_DE2-043198_IEC61558.pdf`, sha256 `2b905912…623b`.
- The PDF was supplied by the user under Mean Well's file name `IRM-05_10-CB-3nd-cer_61558.pdf`.
- I could not download it myself from the Mean Well direct link: the IRM-10 product page returned 404 in this session.
- I checked it against the IECEE registry instead (certificates.iecee.org, 2026-12-21). It shows **DE 2-043198 = VALID**, 2024-11-15, TÜV Rheinland LGA Products GmbH, Switching Power Supply, MEAN WELL, IEC 61558-1:2017 and IEC 61558-2-16:2021. These details match the PDF (screenshot `evidence/vendor/IECEE_DE2-043198_status_2026-12-21.jpg`).

| Checklist (RD-192) | Result from the certificate | Status |
|---|---|---|
| P1 model | "IRM-10-x (x can be 3.3, 5, 12, 15, 24)" → **covers IRM-10-5** | **PASS** |
| P2 standard/edition | IEC 61558-1:2017 + IEC 61558-2-16:2021, national differences in the report | PASS (record). The assessor still has to choose the product standard |
| P3 OVC III | **Not stated on the certificate.** Only datasheet 2025-08-08 says 61558 = OVC III ≤ 2000 m | **OPEN** → needs test report CN244P0C 001 (or a Mean Well letter) |
| P4 factories | 5 factories: Taiwan, Yongden (Philippines), Mean Well India, **Suzhou**, Guangzhou | PASS |
| P5 label/date code | The CB covers all 5 factories. The PCN (TÜV EN 61558 label, Suzhou, 2025-10…12) is about the TÜV mark | The incoming label check stays (record the label + date code of every PS1) |
| P6 conditions of acceptability | In the report, not on the certificate | **OPEN** (CN244P0C 001) |
| P7 fuse/MOV ahead of PS1 | Not on the certificate | OPEN (report / assessor) |
| P8 output back-feed | Not on the certificate | OPEN. Handled in hardware: F5 = DNP |
| Ratings | Input 100–240 Vac 50/60 Hz 0.25 A (IRM-10), Class II | 230 V nominal is within the certified rating |

**Gate G5 / E1:** the certificate is now in the evidence set. **OVC III and the conditions of acceptability are still open**: the assessor decides whether report CN244P0C 001 is needed before 230 VAC.

## 2. Manufacturing package — per-file audit (`evidence/R7I_package_file_audit.csv`)
- 71 files. **Every file matches `R7I_SHA256SUMS.txt`** (0 mismatches). The zip matches the recorded sha256.
- Gerbers: X2 FileFunction, mm units, M02 end — all present.
  - Main: 6 copper layers (L1…L6) + mask/paste/silk/edge.
  - HMI and adapter: 2 copper layers.
- Drill files: METRIC, M30 end. Tool count: main PTH 13 / NPTH 2; HMI 3 / 1; adapter 2 / 0.
- gbrjob: main 6 layers, **1.5384 mm**, 100.1 × 85.1 mm. HMI 2 layers 1.6 mm. Adapter 2 layers 1.6 mm.
- BOM/CPL rows:
  - main raw/grouped/lan 93, wifi 97 lines; CPL all 169 / lan 164 / **wifi 153**;
  - HMI BOM 11, CPL assembly **6**;
  - adapter 5 / 5.
- Content issues found: **none.**
- Note for DFM: the main board thickness in the job file is 1.5384 mm (from the stackup). Confirm with the fab that it can be built as 1.6 mm nominal.

## 3. DNP and stencil plan (`evidence/R7I_stencil_dnp.txt`)
| Board | Not fitted in the EVT build | Paste apertures on unfitted parts |
|---|---|---|
| Main (Wi-Fi) | DNP: BT1, C25, D39, F5, U5. Wi-Fi variant: U17, U18, C61–63, R122, R124–126, R132, J9 (THT) | **52** (U18 TSSOP-14 = 14, U5 SOIC-8 = 8, U17 = 6, the rest 2 each) |
| HMI | D42–45, R142–145, J8 (THT) | **16** |

**Stencil plan:**
1. Use one stencil per side (main: top + bottom; HMI: top only).
2. **Ask the assembler to close the apertures of every unfitted reference listed above**, especially U18 (0.65 mm pitch) and U5. Otherwise solder bumps are left on empty pads.
3. The package Gerbers are **not** changed. The stencil file follows the frozen Gerbers plus this closure list.
4. Fiducials have no paste aperture (Cu + Mask only).
5. THT parts (J1, J2, J3, J6, JP1, K1–K4, PS1, RV1, J5 shield; HMI J7) take no paste. **PS1 is fitted after jig step T3a.**

## 4. Hardware Interface Specification ↔ Codex firmware (`firmware/svc100-din-evt-development` @ `47e3464`)
| Item | Spec | Firmware | Result |
|---|---|---|---|
| GPIO map 23 signals | netlist R7I | `svc100din_board.h` | **MATCH 23/23** |
| Relay polarity / safe state | active-high, de-energised | `RELAY_ACTIVE_HIGH`, `SAFE_STATE_DEENERGIZED` | MATCH |
| Keep-alive | toggle 15 ms, stop at heartbeat > 750 ms, t_W ≈ 100 ms | `ARM_TOGGLE_MS 15`, `ARM_MAX_BEAT_AGE_MS 750` | MATCH (t_W measured on the bench B3) |
| RS-485 | auto-direction, DE = −1 | `DIN_GPIO_RS485_DE (-1)` | MATCH (F15 UART mode, bench) |
| RTC | U5/BT1 DNP, do not initialise | "RTC/I2C is not initialised" | MATCH |
| LAN | Wi-Fi only, `SVC_DIN_LAN_FITTED=n` | default n | MATCH |
| HMI relay LEDs | **R7I: removed, J6-7…10 NC** | firmware drives nothing on the HMI except LED_STAT | MATCH. The spec text was updated in this round (it still said "J6-7 R1 LED") |
| PSU_SENSE | ADC1_CH3 about 3.2 V = PSU OK | read once with `gpio_get_level` (digital) | Consistent as a digital level. F11 (read once) remains |
| **Presence requirement** | — | profile `require_presence_modbus = true`, `has_presence_modbus = true` | **New finding I7-1:** without a presence sensor on RS-485, the board is in presence-stale failsafe and the relays cannot be commanded. Codex/User must decide the EVT/pilot configuration (sensor required, or a profile option). Not a hardware change |
| SET button | IO13, the only button | short = beep, long = provisioning | The cable fault table shows a stuck SET → provisioning. Needs a timeout (FW-05) |

## 5. HMI cable — fault analysis extended (`evidence/R7I_hmi_cable_fmea.csv`)
74 cases covered:
- every single conductor open (10);
- **every pin-pin short including non-adjacent pairs (45)**;
- every pin to +3V3 / GND;
- a cable reversed end to end.

**Result: no case energizes a relay** (71 = no effect on the relays, 3 = relays go off, the safe direction). Items to note, none of which affects relay activation:
- **LED_STAT (GPIO2) shorted to +3V3/GND** while it drives the opposite level: about 110 mA into the pin, which can damage GPIO2/U2. If U2 fails, the keep-alive stops and the relays turn off. → Robustness item (series resistor on LED_STAT) = **Future, unless the assessor requires it**.
- **+3V3 shorted through the cable** → reset, relays off. Current is limited by the buck/IRM-10 (LPS on the datasheet) → **ask the assessor** about the cable/connector rating.
- **Stuck SET** → provisioning → Codex adds a timeout (FW-05).
- **Reversed cable**: the PH housing is keyed. Only a wrongly crimped cable can do this → check the cable pinout at incoming.

## 6. Firmware items for the pilot — evaluated one by one (none moved to Future without evaluation)
| # | Evaluation for the pilot | Required by |
|---|---|---|
| F1 /api/io bypass | Unsafe relay command during failsafe | **Before 230 VAC** |
| F2 safe-off race | FW-03 probably fixed it; Codex confirms | **Before 230 VAC** |
| F3 OTA self-test | Needed before any OTA is enabled | **Before 230 VAC** (as the user set) |
| F4a OTA transport | Pilot updates by USB only. **Condition:** `/api/ota` must stay disabled / reject uploads | Pilot: verify it is disabled |
| F4b/c/d signing / Secure Boot / FE | Risk: whoever opens the consumer unit can reflash via USB-C. **Not moved to Future silently** → the pilot needs written risk acceptance by the user + a locked panel + a pilot agreement. For sale = mandatory | Pilot: risk acceptance; production: mandatory |
| F4e credentials in plain NVS | Same as above. When a device leaves a site, CNX must erase the flash | Pilot: procedure + acceptance |
| F5 MQTT stale/replay | The pilot controls relays through MQTT from HA → **must be fixed** | **Before customer install** |
| F6 TLS without CA | Acceptable only if the broker is on the site LAN/VLAN, not reachable from the internet. Otherwise a blocker | Before customer install (condition) |
| F7 RF policy not applied | Wi-Fi (FW-05) must apply TH / 15 dBm at the same time | **Before customer install** |
| F8 arm-task priority | Measure on the bench: no relay chatter under Wi-Fi load | Before customer install (bench B3) |
| F9 / I7-1 health/presence | Must decide the behaviour without a presence sensor | **Before customer install** |
| F10 / F16 | Build hygiene, target guard + regression | **Before the firmware bench** |
| F11 PSU_SENSE read once | Diagnostics only, no safety effect | Future (evaluated) |
| F12 factory reset / NVS | Covered by the CNX erase procedure at device return | Pilot: procedure |
| F13 heartbeat wrap | Harmless against t_W | Future (evaluated) |
| F15 RS-485 mode | Presence uses RS-485 → bench verification | Before customer install |
| FW-05 Wi-Fi + provisioning timeout, FW-07 MQTT local broker, single MQTT contract | Basic requirement of the trial | **Before customer install** |
