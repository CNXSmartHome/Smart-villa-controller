# R8 A16-03 — BOM / CPL integrity checks (item 3)

Added to `hardware/kicad/r8_claude/gen/test_variant_manifest.py` (run `--mutations`):

| Check | Rule |
|---|---|
| V9 duplicates | no duplicate (board, ref) in the manifest or any BOM; no duplicate designator in any CPL |
| V10 identity | every FIT line has MPN, Manufacturer and LCSC, unless declared in `OPEN_ID` with a reason (R14–R25 termination/bias values, C9, F3/F4/F6/F7 V-7) |
| V11 field equality | Value, Footprint, MPN, Manufacturer, LCSC, price in each variant BOM equal the manifest |
| V12 placement | X/Y numeric and inside the Edge.Cuts outline of the board, Layer top/bottom, Rotation in [0, 360), position/rotation/layer equal to the committed PCB footprint |
| V13 NOT PLACED | allowed only for `NOT_PLACED_OK` = ECO-VAR-1 R30/R31 |

Results: manifest 401 lines × 3 variants **0 failures**; data mutations **15/15**, file mutations **9/9** caught (duplicate BOM ref, missing LCSC, manufacturer drift, outside outline, rotation 360, rotation ≠ PCB, undeclared NOT PLACED, duplicate CPL designator, invalid layer).

Real finding fixed: KiCad stores C74/C76 (pwr) at −90°; the A15 CPL wrote "-90". `gen/a15_variants.py` now writes rotation mod 360 (270). CPLs regenerated.

Limits: the CPL uses KiCad footprint orientation. Assembler-specific rotation offsets (per package, JLC convention) are **not** applied — these files are review copies, not upload files. Open identity items (V10 list) block an assembly release until resolved.
