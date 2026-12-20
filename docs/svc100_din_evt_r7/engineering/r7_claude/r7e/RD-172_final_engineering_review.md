# RD-172 — EVT-R7E final engineering review (CAD)

Branch `hardware/svc100-din-evt-r7e-claude` (from R7D `d16aca6`). Every R7/R7C/R7D checkpoint is kept.
- Canonical, SVC-200 and RoomBus are untouched.
- Nothing was uploaded.
- No PCB was ordered and nothing was energised.

## 1. Native checks on the final files (KiCad 10.0.4, rules unchanged)

| Check | Main PCB `6e21f6ff…f626` | LAN adapter `18ce8beb…de8b` | Required | Result |
|---|---|---|---|---|
| Native DRC errors | **0** | **0** | 0 | PASS |
| DRC warnings | 6 × `lib_footprint_mismatch` (J1 MKDS rratio, J2/J3 pin-1 silk, H1–H3 board_only), explained in RD-171; was 129 | 0 | none suppressed | reported |
| ERC | 0 errors / 0 warnings | 0 / 0 | 0 | PASS |
| Unconnected (union-find incl. zone fills) | 0 (110 nets) | 0 (8 nets) | 0 | PASS |
| Fresh netlist export ↔ PCB parity | 0 mismatches (542 nodes; H1–H3 PCB-only) | 0 mismatches | PASS | PASS |
| MAINS identity vs R7D `508c0e4a` | identical, 0.000 mm² on all 6 layers | — | PASS | PASS |
| MAINS identity vs `f8b7aa4` | identical | — | PASS | PASS |
| MAINS vs R3 `e376d57` | identical on F/In1/In2/B; In3/In4 = THT pad rings of the later 6-layer stack; no MAINS footprint moved | — | report | consistent |
| MAINS ↔ SELV copper (iso_check) | ≥ 8.500 mm, all layers; NPTH ≥ 9.007 mm | SELV only | ≥ 8.5 mm layout | PASS-SCREEN |

## 2. What changed against R7D and against R3

| Area | vs R7D (`d16aca6`) | vs R3 (`e376d57`) |
|---|---|---|
| MAINS copper | none | none on common layers (stack grew 4 → 6 layers in R4–R6) |
| SELV copper | J9 area: 8 LAN nets re-routed (RD-166) | R4–R7 history (LAN option, HMI, buffers) |
| Footprints | J9 → Amphenol 1.27 mm; 123 bottom footprints re-stored in KiCad's convention (absolute geometry identical); 4 DNP attributes | — |
| Adapter | new connector, board cut to y 119.2, re-routed | did not exist |
| Enclosure CAD | T2 rebuilt from real PCBs, retention, J9 relief, FPC clips | — |

## 3. Three separate kinds of evidence

### 3a. CAD screening (done in R7E)
- Native DRC/ERC/connectivity/parity/MAINS identity: table 1.
- Insulation distances on CAD: RD-167.
  - T2 LAN items: strict PASS.
  - J6, HMI harness, U2, U.FL cable, screw2: strict FAIL / Level-C PASS.
  - BT1: not fitted.
- Footprint audit and land patterns: RD-171. Open: TMOV lead vs 0.8 mm drill, Schurter pads, Amphenol hole, MKDS ring.
- Electrical calculations for the LAN link: RD-166 (current, voltage drop ≈ 16 mV, keying, retention).

### 3b. Physical testing: **none done**

Needed before any safety claim:
- hi-pot / electric strength;
- creepage and clearance measured on real parts;
- test finger / IP20;
- temperature rise;
- relay and PS1 surge;
- ESD/EMC;
- RF S11/TRP with the FPC vs the Espressif reference;
- SPI waveforms;
- LAN supply drop;
- assembly of the ribbon and antenna cable.

Plans: R7D RD-164 and R7E RD-169.

### 3c. Independent safety approval: **not obtained**

The F4 package (RD-168) goes to an independent assessor. It covers:
- relay creepage 6.0 vs 6.4 mm;
- the sealed-case credit for the coil-end items;
- PS1 at OVC III;
- the screw2 credit.

The VDE 137575 certificate text and the UL E41515 conditions are not yet in hand. The request is prepared and not sent.

## 4. Gates

| Gate | Status |
|---|---|
| CAD engineering review package | **built locally** (`_review_export/R7E_review_package`, not uploaded) |
| PCB fabrication | **NO-GO** (assessor F4 decision + open MAINS DFM items) |
| Physical energisation / 230 VAC | **NO-GO** |
| Production release / tag | **none** |

## 5. Findings new in R7E (summary)
1. All 123 bottom-side footprints were stored in a non-KiCad mirror. Fixed; this removes 123 warnings and the risk of an "update from library" rotating parts.
2. DNP existed only in the schematic. The PCB attribute is now set, so the position file excludes BT1, U5, C25 and D39.
3. The firmware has no Wi-Fi TX-power limit: e.i.r.p. could reach ≈ 22 dBm with the 3.0 dBi FPC, against the NBTC 20 dBm limit. A cap is required (RD-169).
4. The firmware has no DIN EVT board profile; the Rev A profile sets `HAL_CAP_RTC` (RD-170).
5. PS1 IRM-10 is certified to 62368-1 only (OVC III question, RD-168 M5).
6. RV1 TMOV hole 0.8 mm is unverified against the lead diameter (RD-171).
7. The IDC contact resistance (≈ 50 mΩ) doubles the earlier voltage-drop estimate, which is still < 0.5 %. RD-166 is corrected.
