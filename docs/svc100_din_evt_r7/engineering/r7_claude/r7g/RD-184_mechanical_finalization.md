# RD-184 — Mechanical finalization (enclosure, both variants)

**CAD result only.** The unpowered empty-enclosure dry fit requested in RD-184 **has not been done**: it needs printed parts and a built board. The procedure and the record sheet for it are in §5.

## 1. Variants and generator
| Variant | Tag | Contents |
|---|---|---|
| Wi-Fi + LAN | `r7g_T2_FPC` | main + HMI + LAN adapter + WIZ850io + 16-way 1.27 mm IDC ribbon + LAN bracket, FPC antenna on the cover |
| Wi-Fi only | `r7g_T3_FPC` | main + HMI, LAN opening closed by the **blank insert**, FPC antenna |

- Generator: `gen_case_evt_r7g.py`, which is the R7E generator with one R7G change (§2). Part positions come from the R7G board; RV1 is modelled at its maximum envelope (17 × 11 × 22 mm), so the drill change in RD-180 has no mechanical effect.
- Runs completed: T2 FPC and T3 FPC, both exit code 0. All solids are valid. Volumes: base 33.3 cm³, cover 51.9 cm³, foot 2.1 cm³, button 0.1 cm³.

## 2. Change made in R7G
| Item | R7E | R7G | Reason |
|---|---|---|---|
| USB-C window (cover 13.9 × 6.8 → **14.4 × 7.3 mm**; base relief 13.9 → **14.4 mm**) | worst-case gap 0.07 mm to the 12.35 × 6.5 mm cable overmold | nominal 1.02 mm, **worst 0.32 mm** | the R7E value was below the 0.3 mm target. The window is on the SELV face. Insulation result for the USB plug is unchanged: strict PASS, 40.4 mm to the K4 housing |

## 3. Results (worst case = nominal minus stack-up)
| Check | T2 (LAN) | T3 (Wi-Fi) | Status |
|---|---|---|---|
| Hard interference, all bodies | none | none | PASS-SCREEN |
| PCB screws screw1–3 (M3 × 14) to MAINS | screw1 9.21 mm (F2), screw3 39.9 mm. screw2 5.25 mm to the PS1 case and 27.48 mm to the PS1 input half | same | screw2 → **assessor decision** (RD-178/189) |
| Connectors to cover windows | J1 0.33 mm, J9 0.31 mm, RJ45 plug 0.60 mm, USB plug 0.32 mm | J1 0.33 mm, USB 0.32 mm | ≥ 0.3 mm OK |
| J9 IDC socket / cover | 0.29 mm | n/a | TIGHT (0.01 below target); check at first-article fit |
| J9 IDC socket / hold-down ledge | 0.10 mm | n/a | **intended**: retention ledge, gap ≤ 0.3 mm on purpose |
| J1 IDC socket / LAN bracket | 0.20 mm | n/a | TIGHT; bracket window can be opened 0.2 mm if the print fit fails |
| Antenna cable 1.13 / cable clips 1–2 | −0.20 mm | −0.20 mm | **intended grip** (0.1 mm nominal clearance, up to 0.2 mm interference). Check that the clip does not crush the 1.13 mm coax at first article |
| Cable slack with the cover lifted 30 mm | antenna 20.3 mm, LAN ribbon 16.8 mm, HMI harness 19.5 mm | antenna and HMI harness as T2 | PASS (assembly possible) |
| DIN rail | outer 105 × 90 mm, 6-module DIN 43880-style profile, 45 mm nose, foot/latch part unchanged since R1.2 | same | geometry unchanged. Latch force and rail fit are **physical checks** |
| Insulation (CAD, per item) | strict FAIL / Level-C PASS: HMI harness, antenna cable, screw2, J6, U2. Level-C FAIL: BT1 (DNP in EVT) | same | → assessor (no change from R7E/R7F) |

## 4. Files (`_review_export/R7G_mfg_pkg/mech/`)
- STEP: `svc100_din_assembly_r7g_T2_FPC.step`, `…_T3_FPC.step`; base, cover, foot, button, LAN bracket, and blank insert for each variant.
- STL (print): base, cover (hold-down ledge and cable clips printed with it), foot, button, LAN bracket, and blank insert.
- Evidence: `eval_r7g_T2_FPC.json`, `eval_r7g_T3_FPC.json`, run logs.
- **Material:** EVT prints are not the final material. The final material must meet GWT 750 °C / UL94 V-0 where MAINS parts are supported (RD-189 M11).

## 5. Assembly instructions (EVT, no power)
1. **Main PCB** (assembled, inspected; J1 terminals open). Check that RV1, PS1 and K1–K4 are seated flat. Fit the RV1 Formex barrier if used.
2. **HMI**: fit the 10-way PH harness to J6 on the main board and J7 on the HMI. Dress the harness along the R6 route, outside the LAN stack (y < −17.6 mm) and **away from the K4 coil end**.
3. **LAN variant only**:
   - fit the LAN adapter onto the WIZ850io;
   - put the bracket on the adapter;
   - fit the 16-way IDC ribbon to adapter J1 and to J9 on the main board (key slot to the odd row; pin 1 marked);
   - dress the ribbon against the bracket, between the retention bars, ≥ 9.6 mm lateral from the K3/K4 cases.
4. **Wi-Fi variant**: press the blank insert into the LAN opening.
5. **Antenna**: connect the U.FL to U2 (one mate, no rotation). Route the 1.13 mm cable through cable clips 1 and 2 on the cover. Fix the FPC antenna on its cover pad.
6. Place the main PCB into the base on the three bosses. Fit **screw1–3 (M3 × 14)**. Use a hand driver only; torque per insert/boss design. A first-article record of the torque is required.
7. Close the cover over the J9 hold-down and the HMI window. Snap or screw the cover. Fit the foot/latch and the SET button.
8. **Do not** fit field wiring. Do not connect mains. Label the unit "EVT – NOT ENERGISED".

**Dry-fit record sheet (to be filled on the first printed set):**

| # | Check | Method | Pass criterion | Result |
|---|---|---|---|---|
| D1 | PCB on bosses, all 3 screws, no board bow | feeler gauge | gap ≤ 0.2 mm, no crack | |
| D2 | Cover closes without force on J9, J1, USB | by hand | no contact marks | |
| D3 | USB-C cable plug fully mates through the window | insert cable | fully seated | |
| D4 | LAN ribbon and HMI harness stay in their routes after closing | open and inspect | no pinch, ≥ 9.6 mm from K3/K4 | |
| D5 | Antenna coax in the clips, not crushed | inspect | jacket intact | |
| D6 | DIN rail fit on a 35 mm rail, latch holds, release with a screwdriver | rail sample | no play, no breakage | |
| D7 | J1 / J2 / J3 wire entry and screwdriver access (J1 Ø4, J3 Ø3 shafts) | tool | reachable | |
| D8 | SET button travel and LED visibility | by hand | actuates, LEDs visible | |
| D9 | No access to MAINS parts with the IEC test finger through any opening | test finger (assessor kit) | **safety test, by the lab** | |
