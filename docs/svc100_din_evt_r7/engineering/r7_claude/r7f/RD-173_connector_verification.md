# RD-173 — LAN connector verification (J9 main, J1 adapter, IDC sockets)

Sources: Amphenol customer drawings **20021511 rev D** (released 2026-04-07) and **20021444 rev N** (2026-06-29), read in the browser from cdn.amphenol-cs.com. Also Amphenol product page 20021511-00016T4LF and product specification GS-12-629.

## 1. MPN

| Position | MPN | Description | Status |
|---|---|---|---|
| Main J9 | **20021511-00016T4LF** | Minitek127 shrouded IDC header, 2 × 8, 1.27 mm, THT vertical; plating code 4 = 0.25 µm gold at contact; T = tube; LF | confirmed by drawing ordering code 20021511-000XXXXLF |
| Adapter J1 | **20021511-00016T4LF** | same | confirmed |
| Cable side, both ends | **20021444-00016T4LF** | Minitek127 IDC receptacle, 16 pos, 0.25 µm Au; the header drawing names 20021444 as its mate; 30 AWG wire recommended | confirmed. The R7E note "P/N to confirm" is closed |
| Cable | 16-way flat cable, 0.635 mm pitch, 30 AWG | e.g. 0.025" pitch ribbon; exact cable P/N to be agreed with the assembler | OPEN (cable P/N) |

## 2. Drawing vs footprint

| Item | Drawing 20021511 rev D | Footprint before (R7E) | Footprint now (R7F) |
|---|---|---|---|
| Pitch / row spacing | 1.27 / 1.27 | 1.27 / 1.27 | same |
| Post | SQ 0.40 ± 0.03, tail 2.30 | — | noted |
| **PCB hole** | **Ø0.70 ± 0.05**, position ⌖0.05, layout tolerance ± 0.05 | drill 0.65 (provisional) | **drill 0.70** |
| Post diagonal vs hole | 0.40√2 = 0.57 mm (max 0.61) | clearance 0.04 mm at 0.65 | min hole 0.65 − max diagonal 0.61 = 0.04 mm (worst); nominal 0.13 mm |
| Pad | not specified | 1.0 mm | 1.0 mm → annular ring 0.15 nominal, 0.125 at hole max |
| Body | 16.46 (16 pos DIM.B) × 5.10 × 5.40 | 16.46 × 5.1 × 5.4 | same |
| DIM.A (pin 1 → pin 15) | 8.89 | 8.89 | same |
| Key slot | 2.40 wide, on one long wall | 3.0 (Fab only) | 2.40, Fab only, on the odd-row side |
| Pin 1 | triangle on the housing at the pin-1 end | silk triangle at pin 1 | same |
| Pin-1 row vs key | receptacle 20021444: pin 1 is in the row next to its key bump, and the bump goes into the header slot → the header's **odd row is on the slot side** | odd row on the slot side | confirmed |

Board change: only the 16 drill diameters of J9 and of adapter J1 (0.65 → 0.70) plus the Fab key line. Pad size, position and copper outline are unchanged, so no other copper changed. MAINS untouched.

## 3. Checks after the change (KiCad 10.0.4)

| Board | DRC | lib_footprint_mismatch on J9/J1 |
|---|---|---|
| Main | 0 errors, 6 warnings (the same 6 as R7E) | none |
| Adapter | 0 errors, 0 warnings | none |

CAD position (RD-167 model) is unchanged: the body is the same, and the J9 origin stays at KiCad (146.6, 92.4). The mated receptacle (14.39 × 4.05 mm, inside the shroud) lies within the 17 × 5.5 × 5.0 mm envelope used in RD-167.

## 4. Current rating and derating

| Item | Value | Source |
|---|---|---|
| Rating | 1.0 A max per pin, 30 °C rise above ambient (all contacts loaded, EIA-364-70, 25 °C still air) | drawing note 2-2; GS-12-629 §6.4 |
| Contact resistance | 20 mΩ max initial, 40 mΩ max after test | drawing note 2-3 |
| Temperature range | header −55…+125 °C; receptacle (PBT) −40…+105 °C | product page; GS-12-629 §3.3 |
| Load | LAN_3V3 ≤ 0.2 A over pins 1 + 13 → 0.1 A/pin; signals < 10 mA | RD-166 |
| Derating used | ≤ 50 % of rating (0.5 A/pin) at ≤ 60 °C ambient inside the consumer unit | engineering rule |
| Result | 0.1 A/pin = 10 % of rating; I²R rise ≈ 0.3 °C (scaled from 30 °C at 1 A) | CAD calculation |

Voltage drop recalculated with drawing values (20 mΩ initial / 40 mΩ end-of-life, 2 interfaces): ≈ 0.062–0.082 Ω loop → 12–16 mV at 200 mA.

## 5. Open
- Cable P/N and length (≈ 80 mm, RD-167).
- Assembly note: press both receptacles with the key towards the same cable edge (pin 1 = red conductor) so the link is straight-through.
