# RD-152H — Silkscreen cleanup (EVT-R7, engineering only)

Checkpoint board SHA-256 `3d8b07c3…7a5f`. Native KiCad 10.0.4, zones refilled.

## Result
| Warning | G1 (after RD-152G) | H1 |
|---|---|---|
| silk_overlap | 135 | **0** |
| silk_over_copper | 125 | **0** |
| silk_edge_clearance | 3 | **0** |
| lib_footprint_mismatch | 126 | 129 (+3: J1, J2, J3 — see below) |
| errors / unconnected | 0 / 0 | 0 / 0 |

- No DRC rule, severity or constraint was changed. `.kicad_pro` and `.kicad_dru` are untouched.
- Copper, footprint positions, zones and locked nets are unchanged (`H1_lockdiff_vs_G1.txt`).
- Netlist parity PASS. iso_check PASS-SCREEN, minimum 8.500 mm.

## What changed
1. **Reference designators (124 of them)** were re-placed by `silkfix.py`. Details are in `H1_reference_changes.txt`.
   - Each one was moved to the nearest position that keeps clear of other silk, of exposed copper and mask openings, and of the board edge. Every new position is within 4 mm of the part's own body.
   - 59 were turned 90° to fit.
   - **5 were reduced from 1.0 mm to 0.8 mm text height: R113, R91, Q10, U16, R50.** 0.8 mm is the project minimum (`min_text_height`), but some assemblers recommend ≥ 1.0 mm. Legibility should be checked at assembly review.
   - **No reference was hidden.** Reference fields on the Fab layer are unchanged.
2. **Pin-1 triangles of J1, J2 and J3** (terminal blocks at the board edge) were clipped by the board edge. Each triangle was moved 0.8 mm inward, along the footprint axis toward pin 1.
   - Shape, size, direction and the pin each one marks are unchanged.
   - Because these are local footprint edits, J1–J3 now show lib_footprint_mismatch. That is expected, since "Update footprints from library" is not used.
3. **Kept unchanged:**
   - All other footprint graphics (2,115 of 2,118 items unchanged), including every other pin-1 and polarity mark.
   - All footprint properties other than Reference (731).
   - All fp_text (`H1_preserved_items.txt`).

## Finding — silkscreen items the request asks to preserve do not exist
The board has **no board-level silkscreen text at all**: 0 `gr_text`, and no visible silk property other than references. In particular there are:
- no terminal labels (L, N, COM, OUT1–4, DI, RS-485 A/B …);
- no MAINS / high-voltage warning;
- no channel numbers;
- no board name or revision.

So nothing could be removed or kept. **Adding them changes product markings, including a safety warning on the MAINS side. That needs the engineering owner's text and an engineering review**, so it was not done here. It is proposed as a separate item.
