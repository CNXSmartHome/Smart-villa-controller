# RD-170 — F7 RTC safety: BT1 stays DNP for EVT-1

**Status: CAD/BOM/config check only.** No physical test was done.

## 1. What is DNP (schematic, fresh export)

| Ref | Part | Sheet | DNP |
|---|---|---|---|
| BT1 | Keystone 3000 holder, CR1220 | 03_MCU_USB | yes |
| U5 | DS3231MZ+ RTC | 03_MCU_USB | yes |
| C25 | 100 nF decoupling for U5 | 03_MCU_USB | yes |
| D39 | rail clamp Schottky (RD-30, part TBD) | 01_POWER | yes (not RTC-related) |

The whole RTC block (U5 + C25 + BT1) is unfitted in EVT-1. Nets VBAT (BT1.1–U5.6), SDA/SCL (shared with J6 and U2) stay routed. U5 unfitted leaves the I²C bus without the 0x68 device; the pull-ups R53/R54 are fitted.

## 2. Findings and fixes

| # | Check | Finding | Action in R7E |
|---|---|---|---|
| 1 | BOM | R7E BOM export marks BT1, U5, C25, D39 as DNP | none |
| 2 | PCB | The 4 footprints did **not** carry the DNP attribute on the board (DNP set only in the schematic). A position file exported from the PCB would have listed them for placement | `dnp` attribute added to BT1, U5, C25, D39 on the PCB (attributes only, no copper). Native DRC after the change: 0 errors, 129 warnings (same set). Position export with *exclude DNP*: none of the 4 present |
| 3 | Assembly | Assembly drawing in the RD-172 package is plotted with DNP footprints crossed out on the fab layers | see RD-172 |
| 4 | Firmware | The repository has no board profile for SVC-100 DIN EVT. The only SVC-100 profile (`components/hal_svc100/include/svc100_profile.h`, "SVC-100 Pro Rev A") sets `HAL_CAP_RTC`. No RTC driver is implemented (only the I²C bus comment in `board.h`) | **Not changed** (firmware is outside this hardware branch). Requirement for the DIN EVT profile: no `HAL_CAP_RTC`; time from SNTP; any I²C scan must tolerate a missing 0x68 |

## 3. Insulation of the pads that remain (bare pads, no part fitted)

Same-layer distance from each pad to the nearest MAINS copper (board after R7E):

| Pad | Net | Layer | To MAINS copper | Layout rule 8.5 mm |
|---|---|---|---|---|
| BT1.1 (two pads) | VBAT | B.Cu | 11.78 / 27.53 mm | PASS-SCREEN |
| BT1.2 | GND | B.Cu | 16.46 mm | PASS-SCREEN |
| U5.1–U5.8 | various | F.Cu | min 9.34 mm (U5.8 SCL) | PASS-SCREEN |
| C25.1/.2 | +3V3/GND | B.Cu | 30.07 mm | PASS-SCREEN |

The R7D finding F7 (BT1 holder 1.40 mm from the PS1 input half, Level-C FAIL) applies **only when the holder and cell are fitted**. With BT1 DNP there is no holder body, so in EVT-1 only the pads remain, and they meet the layout rule on CAD.

## 4. RTC as a future variant (not in R7E)

Variant `SVC100-DIN-RTC` would need:
1. BT1 moved so that holder and cell are ≥ 8.5 mm from the PS1 input half and from every MAINS housing, or an insulation barrier approved by the assessor. This is a PCB placement change, needs review and is not done here.
2. U5, C25 and BT1 fitted; a cell to IEC 60086-4 / UL 1642. The DS3231 VBAT input does not charge the cell. Check the cell temperature next to PS1 under the thermal test.
3. A firmware profile with `HAL_CAP_RTC` and an RTC driver.
4. A separate BOM, label and model number (and its own NBTC/TISI listing if the model number changes).
