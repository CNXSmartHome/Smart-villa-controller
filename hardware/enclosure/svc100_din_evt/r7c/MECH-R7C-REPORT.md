# EVT-R7C enclosure assembly (reviewer corrections C1 and C2)

**Script:** `gen_case_evt_r7c.py`. It is derived from `gen_case_evt_r7.py`. Part positions come from `positions_r7.json`; the board placement is unchanged by R7C.

**Run:** CadQuery with the KiCad STEP part models. Run time is 60 s, EXIT 0, and **solid interference: none**. Logs are `run_r7c.log`, `interference_r7c.json` and `tolerance_insulation_r7c.json`.

## C1: antenna cable path (trial)

| | R7 | R7C |
|---|---|---|
| SMA panel jack | −Y wall at x −33, z 21, directly below PS1 | −Y wall (SELV side) at **x +31, z 26**, right of J5 and above the USB window |
| Coax route | over U2, then along −Y past J3 to the PS1 corner | U.FL exits horizontally towards −Y (away from the K4 coil end), runs over U2, turns +X below y −29 (clear of J6 and the HMI harness), then rises to the jack |
| Internal coax path | — | 39.2 mm; tightest modelled bend ≈ 7.8 mm radius (≥ 5 × OD for 1.37 mm coax; the cable maker's static minimum must be confirmed) |
| Insulated feedthrough | none | PA66 V-0 **insulating boot**, 1.2 mm wall, over the jack rear body, seated on the wall. The coax carries **0.3 mm polyolefin heat-shrink** over its whole internal length (modelled as a 2.0 mm bundle). |
| Strain relief | none | **Clip moulded on the cover** (post + rib to the −Y wall) 2.4 mm in front of the boot. It pinches the coax in a 1.9 mm slot, so cable pull goes into the cover and not into the U.FL. |

**Gaps after re-route (nominal, surface to surface)**

| Pair | R7 | R7C |
|---|---|---|
| coax → PS1 | 2.00 | **36.60** |
| SMA jack → PS1 | 4.25 | **48.80** |
| coax → K4 housing | 4.85 | 5.60. This is the U.FL plug at the K4 **coil (SELV) end**. It is fixed by the U2 placement and cannot be moved without a PCB change. |
| coax → K4 contact half / MAINS pins | — | **15.85 / 17.64** |
| coax → J6 / HMI harness / J9 socket / J5 | — | 4.02 / 4.18 / 7.14 / 8.35 |
| boot → J9 IDC socket | — | 2.15 |

**Cable movement:**
- A free-movement envelope of ±3 mm around the coax between its fixed points (U.FL and the clip) stays **21.3 mm** from the nearest live region (K4 contact half) and **23.3 mm** from MAINS pins.
- With ±6 mm, for a longer service loop, the figures are 20.9 mm and 23.3 mm.

**Assembly sequence still to prove on a first article** (OPEN):
1. Mate the U.FL with the cover held open.
2. Fit the coax into the clip.
3. Close the cover.

The chosen cable length (≈ 50 mm with the jack) has to allow this sequence without a loose loop. If it does not, add a PCB-side tie point and run the envelope check again.

## C2: worst-case tolerances

**Method:**
1. The PCB and all PCB-mounted parts are shifted ±0.2 mm in X, Y and the four diagonals. This is the M3 screw in a 3.4 mm hole.
2. They are also shifted ±0.2 mm in Z, for the printed bosses.
3. From each minimum gap, 0.3 mm is subtracted where a moulded body takes part (body tolerance).
4. 0.2 mm is subtracted where the printed enclosure takes part (print tolerance).

This is a linear worst case, not RSS.

| Pair | Nominal | Worst case | Note |
|---|---|---|---|
| J1 / cover (+Y wall) | 0.70 → **1.10** | 0.00 → **0.33** | **Corrected:** 0.4 mm relief pocket in the +Y wall in front of J1 (wall 2.0 → 1.6 mm locally, base and cover) |
| RJ45 (WIZ850io) / cover opening | 0.63 → **0.92** | 0.13 → **0.42** | **Corrected:** opening clearance 0.6 → 0.9 mm per side; the blank insert follows |
| RJ45 plug / cover | 0.80 → 1.10 | 0.30 → 0.60 | as above |
| LAN adapter / K4 housing | 1.04 | 0.54 | fits; **insulation open, see the assessment** |
| LAN adapter J1 / K4 | 1.32 | 0.82 | fits |
| J1 IDC socket / K3 housing | 0.82 | 0.32 | fits; **insulation open** |
| HMI harness / K4 | 1.64 | 1.34 | |
| J6 / K4 | 1.65 | 1.35 | both on the PCB (no relative shift) |
| BT1 / PS1 | 1.70 | 1.40 | BT1 is on B side under PS1's DC end; the PCB lies between them |
| antenna coax / K4, cover, J6, harness | 5.60 / 6.00 / 4.02 / 4.18 | 5.30 / 5.60 / 3.72 / 4.18 | |
| USB-C plug overmold / base, cover | 0.75 / 0.77 | 0.05 / 0.07 | Not changed. The 12.35 × 6.5 mm overmold is the maximum plug size, so the 0.3 mm body tolerance does not apply: realistic worst case 0.35 / 0.37 |
| RV1 / cover, PS1 / cover | 1.90 / 2.40 | 1.20 / 1.70 | |

**Outer envelope:** unchanged at 105 × 90 mm, a 6-module DIN 43880-style profile with a 45 mm nose.

**Not claimed:** physical fit. A printed first-article fit check is still required for J1, RJ45, USB-C and the coax assembly sequence.
