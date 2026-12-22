# RD-A11-05 — mechanical width, tolerance stack, assembly plan

Evidence: `calc/mech_a11.py` → `.out`. Status: **OPEN — study only**. The 2 mm wall is kept, and no mains clearance changes.

## Board width
- The tolerance stack (PCB ±0.2, FDM cavity ±0.3, guide ribs ±0.15 per side) gives a **worst-case gap of −0.8 mm for a 100 mm board** (interference), +0.2 mm for 99 mm and +1.2 mm for 98 mm.
- Candidate width is **98.5–99 mm**. The CM outline tolerance and a printed sample are needed to fix the number.
- Impact on PCB A:
  - At 99 mm, 5 B.Cu parts on the left edge must move (C18, C41, C59, R132, R20).
  - At 98 mm, 10 parts must move (adds Q4, R25, F4, C50, C51). Mounting holes move with the edge.
- Impact on PCB B: only U1. Its courtyard extends past the edge in the antenna zone. Antenna-to-wall clearance must be rechecked [VERIFY].

## Mating (OPEN)
- KEFA plug/header and the B2B 2×36 mated height need PO drawings/STEP.
- Z stack: 14.2 mm of 20 mm inner height.

## TBU land pattern
- Pad 2 is NC. No routing or vias under or between the pads.
- Stencil aperture per the Bourns drawing [VERIFY].

## EVT hand-solder plan (Prototype-5, no CM contact yet)
1. JLC (or another CM) SMT for all SMD on both boards, **after PO approval of the BOM upload**.
2. Hand solder THT/consignment parts in this order:
   - KEFA headers, B2B 2×36, polymer C9 if THT, and any part JLC lacks: GDT 2036-15, TPS7B8633QDDA/TLS850 if the split is approved.
   - Use a temperature-controlled iron, 0.8 mm SAC305, no-clean flux, and IPA clean.
3. TBU-CA065 (3-pad SMD): reflow only, not iron. Pad 2 needs full solder for the mechanical rating → hot-air with a stencil if it is not in the SMT order.
4. Inspection: AOI/visual at 10×; X-ray for the TBU pad 2 is not available → do a cross-section on one sample board [PLAN].
5. Selective-solder keep-out for THT next to SMD (current courtyard-to-THT margin 1.15 mm, A10) → check with the CM when contact is approved. Until then, hand solder.

## Package for the secondary protector
- The TISP4070H3BJ is SMB only. The H3 surge rating (ITSP 300 A 8/20, 100 A 10/1000 — corrected A12) is tied to the package, so the choice is made by electrical performance.
