# SVC-100 DIN EVT-R2 - safety design basis and blockers (RD-31)

Nothing here is an approval. SD-2A, SD-2B, SD-1 and SD-6 remain **OPEN**.

## Design basis recorded (reviewer decision RD-31)
- Primary candidate standard for the independent safety assessment: **IEC 60730-1:2024** (automatic electrical controls).
- To be evaluated: applicability of **IEC 60669-2-1** (electronic switches / HBES-BACS switches for fixed installations) and Thai national requirements (TIS) - not researched in this revision.
- Retained pending approval: K1-K4 **Omron G5NB-1A4-EL-HA**, PS1 **MEAN WELL IRM-10-5**. The reviewer notes manufacturer documents indicating reinforced insulation for the relevant sealed G5NB models and OVC III support for IRM-10 under IEC 61558 conditions; these documents were not re-read in this revision (class: reviewer statement, not D in this package). Component ratings do not constitute end-product compliance.

## Outer-layer MAINS evaluation (RD-31)
`route_mains_final.py` was run with `LAYERS=FB` (F.Cu + B.Cu only) and several net orders and per-layer cost preferences (buses on B.Cu, OUT verticals on F.Cu). Result (C): **not routable** with the current MOV row - OUT2 and OUT3 must pass between AC_N pads of RV2-RV5, which needs about 7.6 mm per gap (3.2 mm F2 spacing + margin on both sides + 1.0 mm track); the available gaps are 5.5-6.5 mm. A trial with RV3/RV4 re-spaced (+2.0/+1.1 mm) still failed.
Current routing (4-layer allowed at 4x cost): all nine MAINS nets routed; inner-layer MAINS copper: **AC_N one chain on In1.Cu, COM one chain on In2.Cu** (MAINS-to-MAINS functional insulation through the stack; no SELV copper above/below inside MAINS_ISO).
Options for the reviewer: (a) approve the inner-layer functional insulation (prepreg 0.21 mm / core 1.065 mm, FR-4) under the chosen standard, or (b) re-design the MOV row (e.g. MOVs rotated or moved below the relays) to allow outer-only routing - a placement change, no schematic change.

## Changes that affect insulation in this revision
- Mounting-hole rule 6.4 -> **8.5 mm** (screw shank = accessible metal); F2 moved to meet it (9.01 mm copper, 9.78 mm body).
- Floating conductors (J1.6/J1.8, NPTH, no-connect pins) now covered by item-level 8.5 mm clearance; no-net copper audit PASS.
- Relay row moved 2.75 mm; closest netted SELV pad to MAINS 8.70 mm.

## Still open
SD-2A standard decision and design requirements; abnormal-heating and barrier material assessment for RV1 (RD-29); SD-1 coordination evidence; SD-6 coil data (CHINT request draft not sent); SD-2B physical compliance.
