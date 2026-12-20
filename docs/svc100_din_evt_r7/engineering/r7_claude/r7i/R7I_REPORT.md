# EVT-R7I — EVT Prototype blocker closure (5 units)

Branch `hardware/svc100-din-evt-r7i-claude` (from R7H `d50c386`). Scope: only items that block building the EVT prototype.
Not done: new functions, WIZ850io changes, board redesign, PCB orders, energization, uploads, tags.
Baseline after R7I: main `rd140_claude/svc100_din_main_evt.kicad_pcb`, HMI `svc100_din_hmi_evt.kicad_pcb` (sha256 in `evidence/R7I_SHA256.txt`).

## 1. Candidate C merged into the engineering baseline
| Check | Result |
|---|---|
| Routing tidy before merge | RLY3 reconnect 25 → 4 segments, RLY4 In2 12 → 2 segments (straight-line simplification with a 0.2 mm clearance check), then KiCad DRC |
| Schematic netlist vs previous R7 netlist | **Only 4 pins changed:** J6.7–10, from RLY1–4_CTRL to NC. No other net changed |
| Schematic netlist ↔ PCB pads (`netparity.py`) | **PASS** (542 schematic pins; board-only = FID1–6, H1–H3) |
| ERC | 0 / 0 |
| DRC main | **0 errors / 6 warnings.** All 6 are `lib_footprint_mismatch`, unchanged since R7G. Unconnected 0, footprint errors 0. Nothing suppressed |
| Copper diff vs R7G/R7H baseline | Tracks/vias changed only on RLY1–4_CTRL (−30 seg −2 via, +7 seg +1 via); J6.7–10 net → none; + 6 fiducials. **MAINS track/via/zone: no change.** Zone refill changed only GND / +3V3 |
| No-net copper audit | PASS (the new no-net items are FID1–6, covered by the 8.5 mm item clearance rule) |

## 2. HMI cable checked at both ends (main J6 ↔ HMI J7) — `R7I_hmi_cable_check.txt`
| Pin | Main J6 | HMI J7 | Load on the HMI side |
|---|---|---|---|
| 1 | +3V3 | H_3V3 | R140 (PWR LED) |
| 2 / 3 | SDA / SCL | H_SDA / H_SCL | J8 (DNP) |
| 4 | BTN_SET | H_BTN | SW2 |
| 5 | LED_STAT | H_STAT | R141 (NET LED) |
| 6 | GND | H_GND | LED cathodes, SW2 |
| 7–10 | **NC** | H_R1–4 | R142–145 (**DNP**) → floating copper only |

**Result: no relay-control net reaches the cable** (checked against RLYx_CTRL, GATEx, RLY_ARM/ARM_*, RLY_INH*, RLY_5V, COILx and EN).
Every adjacent-pair short (1-2 … 9-10) was reviewed:
- +3V3↔SDA or SDA↔SCL: I2C error only. U5 (RTC) is DNP.
- SCL↔BTN or BTN↔LED_STAT / LED_STAT↔GND: on DIN the firmware button only does long-press = provisioning and beep (`control.c handle_button`). **It does not command any relay.**
- LED_STAT (GPIO2 strap) short at reset: affects boot mode only when IO0 is also low.
- +3V3↔GND (insulation crushed through): brown-out → EN low → the gates are pulled down and the keep-alive stops → relay off (the safe direction).
- 6-7 … 9-10: NC/floating, no effect.

Note for Codex (not a blocker): a stuck button from a cable fault puts the unit into provisioning. Once FW-05 implements the SoftAP, it should have a timeout or need a release/press pattern.

## 3. Relay LEDs on the HMI removed for EVT (no I2C expander added)
DNP **D42–D45 and R142–R145** in both the schematic and the PCB (attribute only, copper unchanged). HMI DNP truth = J8, D42–45, R142–145. PWR (D40) and NET (D41) stay. HMI ERC 0/0. DRC 0 errors / 8 warnings, the same as before (5 lib mismatch + 3 back-layer text).

## 4. Fiducials (PCBA)
Footprint `svc_din:Fiducial_1mm_Mask2mm`: 1.0 mm Cu, 2.0 mm mask opening, local clearance 0.5 mm (copper-free radius 1.5 mm), courtyard 1.5 mm, attributes board_only / not in BOM / not in CPL.
| Board | Position (mm) | Distance to MAINS copper |
|---|---|---|
| Main F.Cu | FID1 (61, 113.5), FID2 (139, 121), FID3 (144.5, 73.5) | 43.1 / 50.3 / **15.1** |
| Main B.Cu | FID4 (54, 104), FID5 (139, 121), FID6 (145.5, 73.5) | 33.4 / 50.3 / 15.4 |
| HMI F.Cu | FID1 (60.5, 84.75), FID2 (125.5, 74.5), FID3 (127, 91) | no mains |

Placement conditions:
- **≥ 15 mm from MAINS** (the rule needs 8.5 mm for no-net items, and DRC checks it).
- Outside MAINS_ISO and ENCL_BOTTOM_SUPPORTS.
- ≥ 4 mm from the edge (main) / ≥ 3.5 mm (HMI).
- Courtyard ≥ 2 mm from other parts.
- 3 points per side, not symmetric.

**No change to any insulation value or rule.** The first trial placement overlapped the H2/H3 courtyards (DRC error). It was moved and DRC run again; 0 errors now.
LAN adapter: no fiducials added, because the adapter is not built for EVT (Wi-Fi variant). WIZ850io not touched.

## 5. Mean Well certificate DE 2-043198 — **NOT YET IN THE EVIDENCE SET**
- According to a search index, the Mean Well IRM-10 product page lists the documents "TUV Certificate_61558" and "CB Certificate_61558". So a 61558 CB certificate does exist on the site.
- But this round could not download it. The product page and `webapp/product/search.aspx?prod=IRM-10` return **404** both through WebFetch and through Chrome.
- I did not get around this with other routes, and did not guess a file URL.
- **Need:** you download the PDF "CB Certificate_61558" from the IRM-10 page and put it in `docs/…/r7i/evidence/vendor/`. I will then check the number DE 2-043198 / CN244P0C 001, the model list, the factories, the standard edition and OVC against checklist P1–P9 (RD-192).

## 6. External 5 V input through J3 suspended
- **F5 (PTC 0.1 A, +5V_PSU → +5V_FIELD) = DNP** in both the schematic and the PCB for EVT. J3.8 is then not connected to +5V_PSU, so there is no back-feed path into PS1 in either direction.
- Side effect: J3.8 does not supply 5 V to field sensors in EVT. DI1–4 / PLS are dry contacts to GND and still work.
- Fit F5 again only after Mean Well confirms back-feeding, or after a protection candidate is approved.
- The installation manual must say: "J3-8 (5V FIELD) not used in EVT — do not connect".

## 7. F16 → Codex (no firmware edit by Claude)
See `R7I_CODEX_F16.md`. Requirement: force the build target to `esp32` for `SVC_TARGET_SVC100_DIN_EVT` (ESP32-WROOM-32UE-N4), with a regression test that prevents an esp32s3 build.

## 8–9. New export + BOM integrity
Package `_review_export/R7I_mfg_pkg/` (local, NOT FOR FABRICATION). The Gerbers changed from R7H only on main Cu/Mask/inner layers/PTH and HMI F.Cu/F.Mask, matching items 1/4. The adapter is the same as before.

| Run | Result |
|---|---|
| main LAN (sch/PCB/BOM raw+lan/CPL lan, must-fit C4 …, Wi-Fi variant BOM) | **PASS** |
| main Wi-Fi (CPL wifi checked against the variant) | **PASS** |
| lan_adapter | **PASS** |
| hmi (9 DNP) | **PASS** |
| regression tests | 7/7 OK |

DNP per reference: main = BT1, C25, D39, **F5**, U5 (Wi-Fi also leaves out J9, U17, U18, C61–63, R122, R124–126, R132). HMI = **D42–45, R142–145**, J8. Adapter = none. Schematic = PCB = BOM = CPL for every reference.
Assembler note: the paste stencil still has pads for the DNP parts (KiCad default). Tell the assembler to follow the BOM/CPL.

## 10. Prototype Release Blockers still open
| # | Item | Owner | Blocks |
|---|---|---|---|
| A2/A3 | Independent review of the MAINS layout + product standard/OVC, with written permission to fabricate an EVT | Assessor | **PCB order** |
| A4 | Fab/assembler DFM confirmation (6 layers, 0.2 mm drill, via tenting, fiducials, double-sided SMT + THT) | User / assembler | PCB order |
| A6 | User approves the R7I package before anything is sent to a factory | User | PCB order |
| E1 | **DE 2-043198 PDF into the evidence set** + checklist P1–P9 | User → Claude | 230 V lab |
| C2 | Omron VDE 137575 (request drafted, not sent) | User | 230 V lab |
| C3 | F1, F2 (confirm FW-03), F3 | Codex | 230 V lab |
| F16 | DIN target guard + regression test | Codex | firmware bench build |
| B3 | FW-03 SELV bench evidence | Codex + bench | 230 V lab |
| C4–C6 | Hi-pot/IR per unit, IP20 sample, fuse breaking capacity, independent approval to energize | Test house / assessor | 230 V lab |
| D1–D7 | Pilot requirements (G1–G14 for pilot, electrician, contactors + bypass, FW-05 Wi-Fi, FW-07 MQTT, single MQTT contract, manual) | All | Field pilot |

## Future Improvements (not done in EVT)
- Relay LEDs through an I2C expander on the HMI.
- Fitting F5 again, or a protection diode for +5V_FIELD (needs the Mean Well answer).
- LAN variant and adapter fiducials.
- H2 coil indication; H3 C13 C0G (only if the bench fails).
- Secure Boot / FE / OTA (F4a–f); F7–F13, F15.
- Provisioning timeout for a stuck button.
- Cost reduction; full production jig.
- Silk "5V OUT" label at J3.
