# PO decision — CNX Design for Sourcing (2026-12-22), and its effect on R8-A8

Source: Product Owner message, 2026-12-22 09:52 (Asia/Bangkok). Applies to SVC-100 and SVC-200.

## Rules (as given by the PO)
1. Enclosure material must be obtainable in Thailand or China.
2. Use standard-size screws, PCB standoffs, heat-set inserts and DIN-rail clips.
3. Do not design in model-specific mechanical parts whose spares are hard to get.
4. Critical components need at least 2 sources where possible.
5. Check LCSC, JLCPCB and distributors in Thailand.
6. Use standard footprints that accept substitutes, subject to electrical and mechanical review.
7. BOM with MPN, supplier, LCSC code, MOQ, lead time, price and second source.
8. Assess readiness for 5, 100, 500 and 1,000 units.
9. Do not lower electrical ratings, thermal ratings or safety requirements to save cost.
10. **A custom 3D-printed enclosure, designed and made in Thailand, is the main path.**

The R8-A8 architecture stays as it is: two boards, B2B-1, KEFA two-level terminals, safety chain. PCB placement continues now.

## What changes in A8
| Area | Before | After this decision |
|---|---|---|
| Enclosure | Phoenix BC 107,6 U22 (single-source, STEP awaited) | Own 3D-printed DIN-rail enclosure. Phoenix BC is kept only as a reference. |
| PCB width along the rail | 107.3 mm (BC PCB) | **100.0 mm**: 6 modules × 17.5 mm = 105 mm outer [VERIFY DIN 43880 tolerance], minus 2 × 2.0 mm wall and 2 × 0.5 mm clearance |
| PCB A depth | 81.5 mm | 81.5 mm kept (inside the 90 mm DIN height, 2 × 2 mm wall + clearance) |
| PCB B | 107.3 × 35.7 mm | **100.0 × 35.7 mm** |
| Terminal edges | 73.9 mm / 79.4 mm used | still fit in 100 mm (26.1 mm / 20.6 mm spare) |
| Mechanical parts | BC snap features | M3 screws + M3 brass heat-set inserts, 11 mm M3 hex standoffs (PCB A ↔ PCB B), standard 35 mm DIN clip — all sold in Thailand and China |
| B2B, KEFA, all electrical parts | — | unchanged |

## Safety points the 3D-printed enclosure must not weaken (rule 9)
- **Flammability:** a general PLA/PETG print is not equivalent to a UL94 V-0 moulded housing. Use a flame-retardant filament (for example a V-0 rated PC or ASA grade) and keep the supplier's rating evidence. Final material choice goes to the safety review; the filament source in Thailand/China is **[VERIFY]**.
- **Heat:** the enclosure material must keep its shape at the maximum inside temperature (≈ 1.5–2 W inside, cabinet ambient up to the agreed limit). A heat-deflection temperature well above that is needed, so PLA is excluded.
- **No 230 VAC inside the enclosure.** This is an SELV 24 V device; the enclosure is not a mains barrier. Installation keeps it away from live parts in the cabinet as the installation spec says.
- Wall thickness ≥ 2.0 mm, fixing by screws or inserts, not by glue.

## Open items created
- OI-A8-28: 3D-printed enclosure design (DIN 43880 6M profile, terminal openings, label area, DIN clip, standoffs) — to be modelled after the KiCad placement is frozen.
- OI-A8-29: flame-retardant filament selection and evidence (Thai/China source).
- OI-A8-30: sourcing BOM v1 — second source for every critical part (rule 4), Thai distributor check (rule 5).
