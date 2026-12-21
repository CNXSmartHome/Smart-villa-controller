# R8 A5 — Vendor-based DIN 6M mechanical study (first pass)

**Reviewer constraints:**
- Keep 6M as the target.
- Prioritize a dual-level terminal housing and staggered placement.
- Do not reduce pitch without exact ratings.
- Twin-ferrule remains conditional.
- Do not claim fit from envelope boxes.

This document follows those constraints. **No fit is claimed.**

## 1. Housing family data (Phoenix Contact BC, vendor pages and data sheet 102981, retrieved 2026-12-21)

| Item | Value | Source |
|---|---|---|
| BC 107,6 outline | Width 107.6, height 89.7 mm; lower part depth 48.9 mm; upper part depth 54.85 mm | Product pages 2896270, 2896076 |
| Upper part U11 | Connection depth 11.1 mm; 1 connection level (both sides); max 64 @ 2.5 / 48 @ 3.5 / 40 @ 5.0 / 24 @ 7.5 mm positions; 12 PCB holders; PCB 1.8 mm, parallel to the DIN rail | 2896076 data sheet |
| Upper part U22 | Connection depth 22.35 mm; allows "double-level connection terminal blocks or RJ45" | 2203763 page; data sheet 102981 §1 |
| U22 compatible plug families (from vendor accessory list) | PTDA 1,5/…-PH-3,5, PTDA 2,5/…-PH-5,0 and others | 2203763 accessories |
| Horizontal PCB positions | 9 heights listed (3.55 … 30.45 mm); PCB 9 only without cover; per-PCB mapping not read reliably | 102981 Fig. 16, p. 16 (**to verify**) |
| PCB 1 outline for 107,6 | Dimensions in 102981 Fig. 21/22 (values extracted, not yet mapped) | **to verify with STEP** |

## 2. Terminal plan T6 — U22 with double-connection push-in plugs (`a5/terminal_plan_a5_out.txt`)

Each PTDA position has two push-in connections (vendor: 6 positions = 12 connections, 8 positions = 16 connections). The second connection provides the daisy-chain and loop-through, so neither twin-ferrule nor duplicated terminal blocks are needed.

Ratings are kept or raised:

| Plug | Current | Voltage | Conductor |
|---|---|---|---|
| PTDA 2,5 @ 5.0 mm | 13.5 A | 400 V | 2.5 mm² |
| PTDA 1,5 @ 3.5 mm | 8 A | 240 V | 1.5 mm² |

The A4 parts were 5.08 MSTBA/MKDS and 3.81 MC (about 8 A, 160 V IEC). The 3.5 mm PTDA is a pitch change, but its published rating equals or exceeds the 3.81 part it replaces. A per-signal rating check is in the table below.

| Variant | Positions | Connections | Vendor capacity use |
|---|---|---|---|
| SVC-100 | 27 | 54 | 63 % |
| SVC-200 | 40 | 80 | **92 %** (A4: 55 single-connection positions, did not fit) |

Per-signal rating check, 3.5 mm block (worst current):

| Signal | Current |
|---|---|
| RoomBus +24 V | 1.2 A (eFuse limit) |
| Field AUX | 0.2 A (PTC) |
| IR head | 0.1 A |
| Bus lines | mA |

All are ≤ 8 A. The 5.0 mm block carries PWR (≤ 4.5 A F1) and coils (≤ 0.5 A each), all ≤ 13.5 A.

**T6 is a proposal, not drawn in the A5 schematic.** It changes terminal MPNs, which is a PO decision; the schematic still has the A4 terminals. Not yet proven:
- block end allowances and locked zones;
- PCB edge offsets;
- 45° wire entry versus the cover;
- push-in release tool access;
- label space;
- PST pin-strip footprints.

These need the vendor STEP files (BC 107,6 UT/OT U22, PTDA, PST). They are login-gated on phoenixcontact.com, so a download needs the PO's account or approval.

## 3. Other mechanical changes in A5

- **LC-1 done.** Termination/bias DIP switches moved to PCB B, which can be reached from the front. They must be placed under the front window.
- **PCB B is 58 mm deep** (from the A4 mock-up).
- **B2B is now 2×34, 2.54 mm** (86.4 mm long) because of guard pins. It fits the 107.3 mm board width. Placement area use (`a5/area_a5_out.txt`):

  | Board | SVC-100 | SVC-200 |
  |---|---|---|
  | PCB A | 60 % | 72 % |
  | PCB B | 50 % | 55 % |

  PCB B rose because of the DIPs and the B2B.
- **Wiring access:** with T6, both connections of a position are reached from the same face. A staggered double-level layout keeps the upper level away from the lower level's release slots. To be checked in CAD.

## 4. Requests

1. PO: approve T6 (U22 + PTDA) as the A6 terminal baseline, or choose another option.
2. PO: allow downloading the vendor STEP files (Phoenix account), or provide them.
3. 7M/8M stays deferred, as the reviewer asked.
