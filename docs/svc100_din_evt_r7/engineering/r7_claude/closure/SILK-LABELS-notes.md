# Silkscreen identification, connector labels, channel numbers and MAINS warnings (EVT-R7 closure, item 2)

Board SHA-256 `a3885905…d541f`. Native KiCad 10.0.4 after refill:
- 0 errors, 0 unconnected, **0 silkscreen warnings**. The only warnings left are the 129 lib_footprint_mismatch ones, identical item by item to the RD-152H checkpoint (`L1_drcwarn_vs_H1.txt`).
- Copper, zones, footprint positions and locked nets are unchanged (`L1_lockdiff_vs_f8b7aa4.txt`).
- Netlist parity PASS. iso_check PASS-SCREEN at 8.500 mm.

## Texts added (37 `gr_text` items; positions in `L4_labels.json`, script `labeler.py`)
| Item | Text | Where |
|---|---|---|
| Branding | `CNX Smart Solutions` (1.2 mm) | top edge, F.SilkS |
| Product ID | `SVC-100 DIN` (1.2 mm) | bottom-right, F.SilkS |
| Board revision | `REV EVT-R7` (0.8 mm) | bottom-right, F.SilkS |
| J1 (MAINS, 9-pole) | `L` `N` `COM` `OUT1`…`OUT4` per terminal, plus `230V~ OUTPUTS` | below J1 |
| Relay channels | `CH1`…`CH4` (1.2 mm) at K1…K4 | relay row |
| J2 RS-485 | `A` `B` `GND`, plus `RS-485` | above J2 |
| J3 inputs | `DI1`…`DI4` `PLS` `GND` `GND` `5V`, plus `INPUTS` | above J3 |
| Others | `USB` (J5), `HMI` (J6), `LAN` (J9), `TERM` (JP1), `BOOT` (SW1), `RTC BAT` (BT1, bottom side) | next to each part |
| MAINS warnings | `DANGER 230V~ MAINS` (F, near F1/PS1), `DISCONNECT SUPPLY BEFORE SERVICE` (F), `DANGER 230V~` (B side, under J1) | MAINS area |

## Checked against the actual netlist
`label_netlist_check.txt` works from the fresh schematic export:
- For every connector label, the nearest pin of the same connector is the intended pin, and that pin's net matches the label: J1 pin 1 = OUT4 … pin 9 = AC_L; J2 = 485A/485B/GND; J3 = DI1_T…DI4_T, PLS_T, GND, GND, +5V_FIELD.
- J1 pads 6 and 8 have no net and get no label.
- CHn sits at relay Kn, whose contact pin 14 is net OUTn and whose coil pin A2 is COILn.
- **Result: all 18 pin labels match.**

## Limits and open points
- **Some labels are 0.8 mm** (COM, J2 GND, DI2, DI4, HMI, BOOT, LAN, REV, `DANGER 230V~ MAINS`). That is the project's minimum text height. Readability depends on the assembler's silkscreen process and should be checked on the first boards.
- **Placement:** DI1, DI3 and DI4 are vertical, and some labels sit up to 1.2 mm off their pin's axis. The nearest-pin check confirms each one still points at the right pin.
- **The MAINS warning wording and symbols are an engineering proposal, not a certified marking.**
  - Product marking for a fixed-installation device (rating label, symbols such as IEC 60417-6042, terminal markings for L/N and protective measures) belongs on the enclosure and the label artwork, and must follow the applicable standard (IEC 60730-1 / TIS).
  - The PCB silkscreen texts are a service aid only.
- **The PCB `REV` text must be updated at every board revision.**
