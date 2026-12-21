# CNX manufacturer-specific footprint library — A5 build sheet (ECO-10, reviewer ACCEPT)

Target library: `hardware/kicad/r8_claude/footprints/CNX.pretty`.

**Rule.** A footprint is generated only when every field in its row is taken from the manufacturer drawing named in that row. KiCad stock footprints remain placeholders, marked in the schematic, until the CNX footprint exists. Nothing is generated from estimates.

**Fields required per footprint:** MPN, drawing + revision, pin map, pad size, pitch, row span, drill / finished hole, annular ring, exposed pad (EP) size and paste pattern, courtyard, body outline, tolerance.

| CNX footprint | MPN | Source drawing | Verified so far | Missing (blocks generation) | Status |
|---|---|---|---|---|---|
| CNX_HTSSOP-16_PWP0016A | TPS26600PWPR | TI PWP0016A land pattern (SLVSDG2G mech) | Pads 1.5 × 0.45, pitch 0.65, EP 3.3 × 3.3 | Row span (pad centre), EP paste windows and via pattern, courtyard | OPEN |
| CNX_HTSSOP-28_PWP0028V | TPS4H160BQPWPRQ1 | TI 4230409/A | Pads 1.5 × 0.45, EP 5.62 × 2.94 | Row span, paste windows, thermal vias | OPEN |
| CNX_DSIC04TSGET | DSIC04TSGET (Kingtek) | Kingtek drawing | Pads 2.2 × 1.44, inner span 6.60, outer span 11.00 | Pad pitch 2.54 (check), courtyard, body | OPEN |
| CNX_KF2EDGR-5.08-xP | KF2EDGR-5.08-2P/4P | Cixi Kefa drawing | Hole Ø1.60 | Pad Ø, row offset, body, locking ears | OPEN |
| CNX_DB128V-5.08-6P | DB128V-5.08-6P-GN-S (DORABO) | DORABO drawing | Hole Ø1.60, pin 0.8 × 1.0 | Pad, body, courtyard | OPEN |
| CNX_WJ15EDGRC-3.81-xP | WJ15EDGRC-3.81-03P/04P | Kangnex drawing | Hole Ø1.40 | Pad, body | OPEN |
| CNX_PST-1,3-5,0-xP / CNX_PST-1,0-3,5-xP | Phoenix PST pin strips for PTDA (option T6) | Phoenix product drawings | — | All fields; depends on the PO decision on T6 | NOT STARTED |
| CNX_B2B_2x34 | TBD (socket and header pair, stack height from mock-up) | — | — | MPN | NOT STARTED |
| CNX_SOT-353_74LVC1G02GW | 74LVC1G02GW,125 (C353856) | Nexperia SOT353-1 | — | All fields (use the Nexperia reflow land pattern) | NOT STARTED |

**Process for each row**
1. Download the manufacturer drawing and record its revision.
2. Enter the values in `footprints/cnx_fp_data.py`. That file is created when the first footprint is complete.
3. A generator writes the `.kicad_mod`.
4. Check the generated footprint against the drawing using an SVG overlay with KiCad `fp_info`.
5. Commit only footprints that pass step 4. Generator symbols are switched to `CNX:` footprints in the same commit.

**A5 status:** library structure and source list done; no footprint generated yet. This is honest status, not a PASS.
