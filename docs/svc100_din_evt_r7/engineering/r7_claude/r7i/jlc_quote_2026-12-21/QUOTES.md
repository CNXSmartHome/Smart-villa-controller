# R7I EVT quotes — 2026-12-21 (NOT ordered, NOT paid, nothing in the JLC cart)

## JLCPCB, main board, 5 pcs (final configuration)
- PCB: 6 layers, FR4 TG155, ENIG, epoxy filled & capped vias, min via 0.2 mm (the gerber has 0.2 mm PTH holes, so 0.25 mm is NOT valid), confirm production file.
- PCB $89.18 + PCBA $256.56 = **$345.74** (shipping ~$23 extra).
- Main PCBA cost items:
  - setup $51.50, stencil $16.54, fixture $16.54, feeders $65.10;
  - components $95.07.
- BOM: `JLC_MAIN_BOM_R7I_wifi_LCSC_v3.csv` (R7I MPNs with exactly 2 BOM-only changes + U1 removed).
  - J5 USB4105-GF-A → **USB4105-GF-A-060** (C3025063). Same footprint per GCT PCN; shell stake 0.6 mm.
  - L1 XAL4030-472MEC → **cjiang FTC404030S4R7MGCA** (C39676083).
    - Datasheet: 4.7 µH, DCR 41/46 mΩ, Irms 4.3/4.0 A, Isat 7.0/6.0 A. AP63203 peak current limit is 3.1 A max.
    - Recommended land 1.4 × 4.1 mm. The existing XAL pads are 0.98 × 3.4 mm, about 70 % of that. Accepted for EVT; inspect the L1 joint.
  - U1 AP63203WU-7: out of stock at JLC → not placed, CNX hand-solders it.
  - U3 CH340C must be selected as **C84681** in the JLC UI (JLC auto-picks C7464026, which has no stock).
- CPL: `JLC_MAIN_CPL_R7I_wifi_LCSC_v2.csv`. U3 and U4 rotation set to 270, because the JLC model was 90° off the pads at KiCad 0. Pin 1 was checked in the JLC viewer.
- Tried and reverted:
  - passives swapped to JLC Basic: the feeder fee was unchanged and the saving was ~$1, so they were reverted to keep the R7I BOM;
  - LeadFree HASL: not available for 6-layer POFV.

## JLCPCB, 100 pcs (estimate)
- PCB $280.74 (+~$8 for the 0.2 mm via option) + PCBA $1490.41 ≈ **$1,779 → ~$17.8 per board** (without U1 and CNX hand-fit parts).

## NextPCB, main board, 5 pcs
- PCB $199.72 + BOM $119.61 + SMT $211.74 (after a $200 promo) = **$531.07**, 15–27 working days. Excludes parts that need manual quoting.
