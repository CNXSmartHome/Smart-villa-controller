# RD-A13-03 — ECO-PKG-1 applied (safety latches DCU → DCT)

Reviewer disposition RD-A12: ACCEPT WITH CHECKS. This ECO is now **Approved** in `gen/eco_register.csv`.

## Change
- U5, U15, U19, U22 and U25 change from 74LVC1G74DCUR (VSSOP-8, 0.5 mm) to **SN74LVC1G74DCTR**. LCSC C840104, maker per JLC `get_jlcpcb_part` is Texas Instruments, package DCT SSOP-8 0.65 mm, 1,148 pcs.
- **Schematic:** only Value, Footprint, MPN and LCSC changed. UUIDs and all nets are unchanged.
  - KiCad 10 ERC on the Mac: 0/0.
  - Fresh native netlist `reports/a13/a13_svc_pwr_net.xml`: check_netlist 380 / 233, 0/0.
- **Pin mapping:** TI uses one pin-function table for DCT and DCU: 1 CLK, 2 D, 3 /Q, 4 GND, 5 Q, 6 /CLR, 7 /PRE, 8 VCC. Pad nets were copied by pad number. Pad-net parity vs the new netlist: 0 / 1,152.
- **PCB** (`gen/a13_pkg1_swap.py`): the footprint was swapped in place with KiCad's `Package_SO:SSOP-8_2.95x2.8mm_P0.65mm`.
  - That is the footprint already used on this board for the 74LVC1G123/2G08 DCT parts. Pads are 0.3 mm wide, so the copper gap is 0.35 mm.
  - TI's example land pattern uses 0.4 mm pads (0.25 mm gap) [VERIFY against DCT0008A before fab].
  - Original UUID, position, properties and path are kept; new pad UUIDs were generated.
- **Placement:** the larger courtyard collided with neighbours: 3 shorts, 8 courtyard overlaps, 3 mask bridges. `gen/a13_pkg1_place.py` moved each latch to the nearest free spot (0.25 mm margin, same side, rotation kept):
  - U5 moved 7.5 mm
  - U19 moved 5.5 mm
  - U22 moved 1.25 mm
  - U25 moved 0.5 mm
  - U15 did not move
- **DRC (KiCad 10, rules unchanged): 0 errors**, down from 25 before the ECO. The 407 warnings are all silkscreen.
- **AVL:** the 5 rows now cite `ECO=ECO-PKG-1`. The Approved-ECO hash constant was updated in the same reviewed commit. Integrity: 0 failures; mutations 48/48.
- **Timing / function:** same die and same datasheet AC table; the package changes nothing logical. Power-up preset/clear behaviour is unchanged [VERIFY on bench after energizing approval].

## Follow-up
- The decoupling caps of U19 (C69) and U22/U25 now sit farther from the moved latches. They are re-checked in A13-04.
- The TI 0.4 mm land pattern question stays [VERIFY].
