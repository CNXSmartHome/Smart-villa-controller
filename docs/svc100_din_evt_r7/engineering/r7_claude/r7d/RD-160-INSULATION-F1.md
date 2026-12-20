# RD-160: insulation finding F1, LAN adapter raise / reposition (EVT-R7D)

**Rule applied (reviewer):** the relay housing is **not** credited as reinforced insulation towards external parts. Two criteria are reported for every conductive SELV item, both as worst case (PCB ±0.2 mm X/Y/Z, moulded-body tolerance −0.3 mm):

| Criterion | Distance measured to | Credit given |
|---|---|---|
| **Strict** | any MAINS component housing (relays K1–K4, PS1, J1, F1, F2, RV1) and the MAINS pins / solder joints | none |
| **Level C** | the live region (relay **contact half**, PS1 **input half**, whole J1/F1/F2/RV1 bodies) and the MAINS pins | only the manufacturer-rated reinforced coil↔contact insulation of the relay (RD-161) and the PS1 module insulation (evidence still OPEN, F5) |

**Requirement:** layout rule 8.5 mm (project reinforced requirement 5.5 mm clearance / 6.4 mm creepage).

- **Creepage:** a creepage path is never shorter than the straight-line distance between its ends, so every clearance ≥ 8.5 mm below also bounds creepage ≥ 8.5 mm.
- **Solid insulation:** none is relied upon for the T2 LAN items; they pass by distance alone.

## Variants modelled (gen_case_evt_r7d.py, CadQuery + KiCad STEP models, board 508c0e4a unchanged)

| Variant | What changes | Result for F1 (LAN items) |
|---|---|---|
| **T0** (R7C) | none | **FAIL**: J1 IDC socket 0.32 mm, LAN adapter 0.50 mm to the K3/K4 contact half |
| **T1** maximum raise with the existing 2.54 mm 2×8 box header | Adapter bottom 25.4 → 31.9 mm (+6.5 mm). The header must stay below the module socket pins, because its 17.8 mm pin span cannot fit between the socket columns. Bracket arms raised. | **FAIL**: J1 IDC socket 4.38 mm, adapter J1 5.46 mm, adapter 6.96 mm. Also a **solid interference** between the J1 IDC socket and the HMI harness (4.5 mm³). |
| **T2** adapter raised to z 34.0 mm (+8.6 mm) with a **2×8 1.27 mm shrouded header** between the module socket columns | Adapter PCB shortened to ≈ 19.2 mm; bracket plate window; **main-board J9 → 2×8 1.27 mm**; 16-way 0.635 mm IDC ribbon | **PASS (strict and Level C)**: adapter 9.10, adapter J1 10.30, J1 IDC socket 9.80, ribbon 11.92 (strict) / 14.18, bracket 11.72, WIZ850io 15.58, J9 socket 19.23 mm; no interference |
| **T3** LAN stack removed (Wi-Fi variant + blank insert; Ethernet as a separate module) | LAN items removed from SVC-100 | **PASS by removal**. The separate LAN module needs its own enclosure (SELV only, fed from J9 through the −Y wall, or an RS-485/Ethernet DIN module). |

**Recommendation:**
- **T2** is the engineering correction for F1. It needs two SELV board changes, not made in R7D:
  1. **LAN adapter PCB** (`hardware/kicad/svc100_lan_adapter`):
     - board height 27.8 → ≈ 19.2 mm (bottom edge at enclosure z 34.0);
     - J1 → 2×8 1.27 mm shrouded vertical header (e.g. Harwin M50-36 / Samtec FTSH-108 class, keyed) centred between the J2/J3 socket columns on the B side;
     - pinout unchanged (R4b: 1 LAN_3V3, 2 GND, … 16 NC).
  2. **Main board J9** → the same 2×8 1.27 mm footprint at the same place. This needs re-routing of the 16 J9 nets; it is SELV only, with **no MAINS copper**.
  3. **Cable:** 16-way 0.635 mm flat ribbon, 1.27 mm IDC both ends, 1:1. Length ≈ 67 mm closed, plus a 16 mm service loop (see RD-163).
- **T3** is the fallback if a fine-pitch interconnect is not wanted. It removes F1 entirely, at the cost of a separate Ethernet product.

## Other conductive items (all variants; T2_FPC values; worst case, mm)

| Item | Live region (Level C) | Housing (strict) | Strict | Level C | Note |
|---|---|---|---|---|---|
| HMI harness (plug on J6) | 11.55 | **1.34** (K4 coil end) | FAIL | PASS | The plug sits on J6 next to the K4 **coil** end. Strict would need J6 moved (main-PCB change) or a reinforced-rated sleeve/barrier. |
| J6 (on board) | 11.60 | 1.35 | FAIL | PASS | same location; PCB copper ≥ 8.5 mm (iso_check) |
| U2 module shield | 13.75 | 3.50 (K2 coil end) | FAIL | PASS | on-board, coil side |
| antenna cable at the U.FL | 15.55 | 5.30 (K4 coil end) | FAIL | PASS | fixed by the U2 placement |
| screw2 (rail face) | 27.48 | 5.25 (PS1 **DC** end) | FAIL | PASS | relies on PS1 encapsulation (F5) |
| **BT1 (B side, under PS1)** | **1.40** | 1.40 | FAIL | **FAIL** | Separated from the PS1 input half only by the 1.6 mm PCB. Distance to PS1 AC pins is 12.30 mm. **New finding F7:** needs PS1 internal-insulation evidence, or BT1 moved (main-PCB change). In the current BOM BT1 is **DNP** (RTC option), so F7 applies only to builds that fit BT1. |
| FPC antenna (T2_FPC) | 29.05 | 28.60 | PASS | PASS | no metal outside |
| SMA jack (SMA variants) | 39.91 | 29.83 | PASS | PASS | accessible metal |
| WIZ850io / RJ45 shield, RJ45 plug | 15.48 / 30.52 | 15.58 / 30.61 | PASS | PASS | accessible metal |
| USB-C plug | 50.65 | 40.40 | PASS | PASS | accessible metal |
| screw1 / screw3 | 9.21 / 48.51 | 9.21 / 39.93 | PASS | PASS | accessible metal |

**Cable movement (±3 mm envelope between fixed ends, T2_FPC):**

| Cable | To live region | To housing |
|---|---|---|
| Antenna cable | 18.91 mm | 8.66 mm (K4) |
| LAN ribbon | 20.65 mm | 12.13 mm |
| HMI harness | 13.27 mm | 11.13 mm |

## What this does NOT close
- **The safety gate is not closed by CAD.** All values are model distances.
- They need:
  - the T2 boards to be built and measured;
  - the relay contact-to-housing question answered by Omron or accepted by the assessor;
  - PS1 insulation evidence (F5);
  - F7 (BT1) resolved;
  - an independent assessor's review.
- Open findings after R7D: F1 (T2 board changes not yet made), F4 (RD-161), F5, F6 (production enclosure material), **F7 (new)**, and strict-criterion items next to relay coil ends (HMI harness, J6, U2, U.FL), which depend on the relay approval.
