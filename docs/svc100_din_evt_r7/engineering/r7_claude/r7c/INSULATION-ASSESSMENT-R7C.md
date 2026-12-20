# SVC-100 DIN EVT-R7C: insulation assessment (all conductive parts)

> **Independence statement.** This assessment was prepared by the same engineering agent (Claude) that produced the layout and enclosure model. It is therefore **not independent**. It is a complete, reproducible basis for the independent assessor: inventory, method, measured distances and open findings. The reviewer's request for an *independent* assessment remains **OPEN** until a person who did not design the product reviews it, or a test laboratory does. No PASS is claimed.

## 1. Basis
- **Requirement in the project rule set** (`svc100_din_main_evt.kicad_dru`, RD-27):
  - reinforced insulation MAINS → everything else: **5.5 mm clearance / 6.4 mm creepage**;
  - conditions: OVC III, PD2, material group IIIa;
  - IEC 60730-1:2024 is the primary candidate standard. Its status is "pending SD-2A".
  - The layout rule is **8.5 mm** (8.0 mm + 0.5 mm margin).
- **MAINS nets:** AC_L, AC_LF, AC_N, COM, COM_F, OUT1–OUT4.
- **Geometry:**
  - board `508c0e4a…` (R7C);
  - enclosure model `gen_case_evt_r7c.py`;
  - numbers from `tolerance_insulation_r7c.json` (3D, surface to surface) and `R7C_iso_check.txt` (copper).
- **Live-part model:**
  - every MAINS pad as a lead plus solder-joint cylinder, from 1.8 mm below to 1.5 mm above the PCB;
  - where internal live metal is not drawn, the live end of the housing:
    - relays K1–K4: contact half, COM/NO pins at y 9.2 / 16.2; the coil pins at y −2.3 are SELV;
    - PS1 IRM-10: input half; the AC pins are at the top and the DC pins at the bottom end;
    - J1, F1, F2 and RV1: whole bodies.

## 2. Insulation systems in the product

| System | Evidence | Status |
|---|---|---|
| PCB, MAINS copper → all other copper, all 6 layers | iso_check: ≥ 8.500 mm on every layer; MAINS copper → NPTH 9.007 mm; native DRC creepage/clearance rules 0 errors | Screen PASS (copper only) |
| Relays G5NB-1A4-EL-HA, coil ↔ contacts | Omron datasheet: reinforced (sealed type), creepage 6.0 mm, clearance 6.0 mm, material group IIIa; HA type housing GWT 750 °C, V-0 | Component-level. **6.0 mm creepage is below the project's 6.4 mm reinforced creepage requirement.** Acceptance relies on the relay's own approval covering OVC III / PD2 / 250 V. **OPEN for the assessor** |
| Relay housing, internal contacts ↔ outside surface | No manufacturer data found for the housing as an insulation barrier | **OPEN** (see F1) |
| PS1 MEAN WELL IRM-10-5, input ↔ output | Encapsulated module. The I/P–O/P withstand rating must be taken from the current MEAN WELL datasheet and CB report (not re-checked in this session) | **OPEN** (document evidence) |
| RV1 TMOV | Formex 0.43 mm barrier (RD-29) towards PS1 | as before |
| Enclosure (base, cover) | EVT parts are printed. Production material must be specified: V-0, glow-wire per the final standard, CTI. Printed parts are **not** valid as solid insulation | **OPEN** |
| Coax (new) | FEP-jacketed 1.37 mm coax + 0.3 mm heat-shrink + PA66 boot at the jack | Supplementary layers only; distance alone already gives ≥ 15.9 mm to live parts |

## 3. Conductive parts: distance to MAINS (nominal R7C, mm)

| SELV / accessible conductive part | Accessible? | → MAINS pins | → live region | → MAINS housing |
|---|---|---|---|---|
| SMA jack + antenna connector | **yes** | 43.83 | 40.43 (K4 contact half) | 30.36 |
| Antenna coax (internal) | no | 17.64 | 15.85 (K4) | 5.60 (K4 coil end) |
| USB-C shell J5 | **yes** (service) | 43.79 | 42.54 | 32.29 |
| USB-C plug overmold (cable) | **yes** | 52.20 | 50.95 | 40.70 |
| RJ45 / WIZ850io shield | **yes** | 26.74 | 15.94 (K4) | 16.04 |
| M3 screw 1 / 2 / 3 (rail face) | **yes** (when removed from the rail) | 10.27 / 45.55 / 50.33 | 9.78 (F2) / 27.97 / 49.08 | 9.78 / 5.75 (PS1 DC end) / 40.51 |
| LAN adapter (PCB, SELV) | no | 14.80 | **1.00 (K4 contact half)** | 1.04 |
| LAN adapter J1 | no | 15.12 | **1.32 (K4)** | 1.32 |
| J1 IDC socket (LAN ribbon) | no | 14.62 | **0.82 (K3 contact half)** | 0.82 |
| LAN ribbon | no | 20.96 | 8.25 (K3) | 4.96 |
| LAN bracket | no | 22.60 | 12.22 | 12.22 |
| HMI harness | no | 13.95 | 11.85 (K4) | 1.64 (K4 coil end) |
| J6 | no | 13.18 | 11.90 | 1.65 |
| J9 + J9 IDC socket | no | 21.73 / 22.94 | 20.39 / 20.35 | 16.45 / 16.53 |
| BT1 (B side) | no | 12.60 | 1.70 (PS1, through the PCB) | 1.70 |
| U2 ESP32 module shield | no | 15.30 | 14.05 | 3.80 |
| HMI PCB / J7 | no (behind the window) | 43.80 / 37.80 | 23.80 / 19.16 | 23.80 / 19.16 |

**Every SELV conductive part is ≥ 10.27 mm from MAINS pins and solder joints (through air).** The open question is the relay and PS1 housings: SELV parts sit 0.8–1.7 mm from those housing surfaces.

## 4. Cable movement

| Cable | Fixed points | Movement assumption | Result |
|---|---|---|---|
| Antenna coax | U.FL; cover clip | ±3 mm (±6 mm checked) | ≥ 20.9 mm to the live region, ≥ 23.3 mm to pins: OK |
| HMI harness | J6; J7 | ±3 mm (estimate by subtraction) | 11.85 − 3 = **8.85 mm** to the K4 contact half: marginal against 8.5. **Tie the harness** to the LAN bracket or cover |
| LAN ribbon | J1 IDC; J9 IDC | ±3 mm (estimate) | 8.25 − 3 = **5.25 mm < 8.5** to the K3 contact half. **Needs a restraint (cover clip) or a barrier.** Ribbon insulation is functional only |
| MAINS field wires at J1 | terminal screw | stripped strand escape | Nearest SELV part is > 14 mm from J1 terminal metal (model). Strip length and wire-guard to be in the installation instructions |

## 5. Findings and recommended actions (no product change made for these)

| # | Finding | Recommended action | Owner decision |
|---|---|---|---|
| F1 | LAN adapter, J1 IDC socket and LAN adapter J1 sit **0.82–1.32 mm** above the **contact half** of K3/K4 housings. Reinforced insulation then depends on the relay housing, for which no data exists. | (a) Ask Omron for the contact-to-housing-exterior insulation data. (b) Barrier trial: a 0.43 mm Formex sheet on the relay tops does **not** fit worst case under the J1 IDC socket (0.32 mm worst case). (c) Raise the LAN stack ≥ 1.5 mm or move the J1 IDC socket clear of the relays. That needs a nose-geometry change. | required |
| F2 | LAN ribbon free movement may bring it within 5.3 mm of the K3 contact half | Moulded ribbon clip on the cover, then re-check the envelope | required |
| F3 | HMI harness margin 8.85 mm with movement | Tie point on the LAN bracket | recommended |
| F4 | Relay coil–contact creepage 6.0 mm < 6.4 mm project requirement | Confirm that the relay approval (EN 61010 reinforced, sealed) is acceptable under the final product standard, or choose a relay with ≥ 8 mm creepage | required |
| F5 | PS1 insulation evidence not on file | Add the MEAN WELL datasheet / CB certificate (I/P–O/P rating, class II) to the evidence package | required |
| F6 | Enclosure material and solid-insulation thickness are not specified for production; printed EVT parts don't count | Specify the material (V-0, glow-wire, CTI) before DVT | required |
| F7 | Accessible metal (SMA, USB-C, RJ45, screws) | ≥ 9.78 mm to any live body and ≥ 10.27 mm to live pins | none (meets 8.5 by distance) |

**Status: assessment basis complete; independent review OPEN; F1, F2, F4, F5, F6 OPEN.** Physical energisation and 230 VAC remain NO-GO.
