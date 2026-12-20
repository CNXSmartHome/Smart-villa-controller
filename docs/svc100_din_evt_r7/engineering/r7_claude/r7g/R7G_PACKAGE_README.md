# SVC-100 DIN EVT-R7G — Manufacturing package

> ## STATUS: ENGINEERING REVIEW — NOT FOR FABRICATION
> Do not order PCBs, assemblies or enclosures from these files. Do not energise any unit with 230 VAC. The independent safety review (RD-189) is open. Keep all files local. Do not upload them to a fabricator, distributor or cloud service.

Branch `hardware/svc100-din-evt-r7g-claude`. Main board sha256 `117a97489e53f508…` (R7G, RV1 drill 1.1 mm).

## Contents
| Folder / file | Content |
|---|---|
| `main/gerber/` | main board 6 L: Gerber X2 (F/In1–In4/B Cu, mask, paste, silk, edge), job file, PTH/NPTH Excellon, drill maps (PDF) |
| `main/main_bom.csv` | full BOM: refs, qty, value, footprint, manufacturer, MPN, DNP (DNP = BT1, U5, C25, D39) |
| `main/main_bom_wifi.csv`, `main/main_bom_lan.csv` | variant BOMs (Wi-Fi: LAN group DNP per RD-166) |
| `main/main_cpl_all.csv` | placement file (mm, DNP excluded, KiCad bottom convention) |
| `main/main_assembly_drawing.pdf` | F.Fab/B.Fab with pad outlines, DNP crossed out |
| `lan_adapter/…` | LAN adapter 2 L: Gerber, drill, BOM, CPL, assembly drawing |
| `hmi/…` | HMI 2 L: Gerber, drill, BOM, CPL (**J8 removed: DNP**), assembly drawing. J7 is a THT hand-placed part: follow the silk key |
| `mech/` | enclosure STEP/STL for both variants (T2 = LAN, T3 = Wi-Fi), assembly STEP, generator, evaluation JSON/logs |
| `jig/` | SELV test-fixture concept: probe plate, press plate, assembly STEP/STL, drill table |
| `R7G_FAB_NOTES.md` | fabrication and assembly notes |
| `R7G_RD185_checks.json` | offline consistency checks |
| `SHA256SUMS.txt` | SHA-256 of every file in this package |

Documents: `docs/svc100_din_evt_r7/engineering/r7_claude/r7g/` and `docs/SVC100-HARDWARE-INTERFACE.md`.
