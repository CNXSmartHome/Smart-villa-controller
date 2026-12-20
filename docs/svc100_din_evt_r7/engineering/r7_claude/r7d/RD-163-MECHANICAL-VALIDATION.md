# RD-163: mechanical validation (EVT-R7D) and fit-trial files

**Assembly CAD:**
- `svc100_din_assembly_r7d_T2_FPC.step`: recommended trial configuration, T2 LAN + FPC antenna;
- `eval_r7d_*.json` for all six variants.

**Solid interference:** none in T0, T2_SMA, T2_PIGTAIL, T2_FPC and T3. T1 interferes (J1 IDC socket / HMI harness, 4.5 mm³).

## 1. Tolerance stack (method as R7C)
Linear worst case:
- PCB ±0.2 mm X/Y/diagonal/Z;
- moulded body −0.3 mm;
- printed enclosure −0.2 mm.

T2_FPC, the pairs under 1 mm worst case:

| Pair | Nominal | Worst | Note |
|---|---|---|---|
| J1 / cover | 1.10 | 0.33 | R7C relief pocket kept |
| WIZ850io / cover opening | 0.92 | 0.42 | R7C 0.9 mm opening kept |
| RJ45 plug / cover | 1.10 | 0.60 | |
| LAN adapter J1 (1.27 header) / bracket window | 0.90 | 0.60 | new window |
| USB-C overmold / base, cover | 0.75 / 0.77 | 0.05 / 0.07 | The 12.35 × 6.5 mm overmold is the USB maximum, so the body tolerance does not apply: realistic 0.35 / 0.37 |
| antenna cable / cover | 1.13 | 0.73 | route moved 1 mm off the nose wall in the final run |

## 2. Cable movement
Envelopes of ±3 mm between the fixed ends are given in RD-160. Cable-to-cable gaps (SELV–SELV, no insulation requirement):

| Pair | Gap |
|---|---|
| antenna cable ↔ LAN ribbon | 0.69 mm (worst 0.48 mm) |
| ribbon ↔ HMI harness | 2.0 mm |

Keep them apart with the clip positions below so they do not chafe.

## 3. Assembly sequence (to verify on the fit trial)
The model lifts the cover 30 mm with the free cable lift shared linearly from the PCB end to the cover end, then compares cable lengths.

| Cable | Closed path | Cover lifted 30 mm | Slack to stow when closed |
|---|---|---|---|
| HMI harness J6 → J7 | 70.3 mm | +19.5 | 19.5 mm |
| LAN ribbon (T2) adapter → J9 | 67.1 mm | +16.0 | 16.0 mm |
| FPC antenna cable U.FL → FPC | ≈ 75 mm | +20 | ≈ 20 mm (the 100 mm stock cable leaves ≈ 25 mm, which must be dressed) |

**Proposed sequence:**
1. Fit the FPC antenna between the cover ribs.
2. Fit the LAN bracket + adapter + WIZ850io in the cover.
3. Fit the HMI in the cover.
4. Hold the cover upright beside the base.
5. Mate J9 ribbon, J6 harness and the U.FL. The U.FL is mated last, with a mating tool.
6. Lay the slack into **two cover clips**: one on the LAN bracket arm (harness + ribbon) and one on the −Y nose wall (antenna cable). They are not yet modelled; to be added after the fit trial.
7. Close the cover and fit screws 1–3.

**Pass criteria for the fit trial (unpowered):**
- no cable pinched;
- U.FL not loaded;
- antenna cable ≥ 8.5 mm from relay contact halves in the closed state (measure with a feeler or the CAD overlay);
- cover closes without force;
- RJ45 and USB-C plugs insert.

## 4. Files for the unpowered fit trial (`hardware/enclosure/svc100_din_evt/r7d/print/`)
STL + STEP:
- `svc100_din_base_r7d_T2_FPC`, `svc100_din_cover_r7d_T2_FPC` (FPC ribs; no SMA hole);
- `svc100_din_foot_r7d_T2_FPC`, `svc100_din_button_r7d_T2_FPC`;
- `svc100_din_lan_bracket_r7d_T2_FPC` (header window);
- `svc100_din_lan_blank_insert_r7d_T2_FPC` (Wi-Fi build).

**Print notes:**
- Any FDM/SLA material is fine for the **fit** trial.
- Printed parts are **not** valid as insulation or for any energised test.
- The T2 adapter and J9 changes are not built yet. For the fit trial, a dummy 19.2 mm adapter blank can be cut from 1.6 mm FR4 or printed, to check the bracket window.

**Status: CAD validation done; physical fit OPEN.** No energisation.
