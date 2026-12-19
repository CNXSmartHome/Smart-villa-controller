# SVC-100 EVT-R6 six-layer — RD-126..132 (Claude). Status: routing closure NOT achieved

No PASS claimed. Fabrication and 230 VAC: NO-GO. Canonical branch, C3b, W6, SVC-200 and RoomBus are untouched. Every candidate below keeps MAINS 103/103, buck SW/BST 9/9 and pad nets; footprints moved 0.

## RD-126 U18 relocation: no legal position found
`u18search.py` searched U18 positions with the existing placement held fixed:
- rotations 0/90/180/270;
- offsets ±14 mm at 1 mm steps, and ±5 mm at 0.5 mm steps;
- legality = courtyard overlap, pad clearance to every pad and every hard-net copper object, MAINS_ISO, 5 mm from the edge.

Result: the only legal positions are the current one, +0.5 mm in y, and the current position rotated 180°. The F.Cu courtyards around it (C63, R111/R112, D55, R122–R127, R132, C11, R5) leave no free TSSOP-14 site within 14 mm. So relocating U18 alone cannot help.

The real blocker sits west of U18. Pins 2/3/5/6 escape through a cluster of fixed objects: +5V via (129.02, 107.4, 0.8 mm), U18 GND fan-out vias, the +5V_PSU/PSU_OK vias, and P0 power on B.Cu. The U9 cluster was not moved: it carries the accepted P0 nets +5V_PSU and PSU_OK.

## RD-127 Routing closure (best effort)
- **All nine W6 links were closed** (V12: ETH_SCLK, ETH_MOSI, ETH_MISO, LAN_SCLK_B, LAN_MOSI_B, ETH_RST, CC2, RTS ×2).
  - Each closed net was frozen before the next one.
  - CC2 needed VBUS to be released and re-routed. VBUS was re-closed at 0.4 mm. **This modifies previously completed power routing, so the reviewer must confirm it.**
- Closing them displaced other nets. **V12 still has 10 open links** (USB excluded; USB was deliberately ripped for RD-128): ARM_RC, DI2, DI2_A, ETH_INT, ILIM (0.00 mm, probably pour-connected), LAN_3V3 ×4, PULSE.
- A further close-then-Freerouting cycle (K1) got worse: 17. The process oscillates and does not converge.
- **Conclusion:** with the current placement, the automated tools (my A*/negotiation router and Freerouting 1.9.0) do not converge to zero on three signal layers. The saturated core is the ESP32 U2 east/south escape plus the U18/LAN/J5 pocket.

## RD-128 USB: not finished
- A neck-down mode was added (`NEG_NECK`: 0.25 mm within 1.0 mm of pads, for J5 at 0.5 mm pitch), plus pair hugging (`NEG_HUG`).
- Trial DP route at W 0.36: it connected, but with **7 vias and a 130-segment detour, ripping 12 nets**. **Rejected.** Not suitable as a 90 Ω pair.
- Impedance:
  - JLC06161H-7628 L1/L2: W 0.36 / S 0.20 → 90.1 Ω, no solder mask modelled.
  - Solder mask, via transitions and skew are **not verified**, because no acceptable pair exists to measure.
- New finding: on the **standard** stack-up JLC06161H-3313 (L1–L2 = 3313 prepreg 0.0994 mm, Er 4.1) the FD solver gives:
  - W 0.15 / S 0.15 → 100.8 Ω;
  - W 0.18 / S 0.20 → 95.3 Ω;
  - so about W 0.20 / S 0.20 for ≈ 90 Ω (not computed directly).
  - That is a much narrower pair and much easier to route through the core.

## RD-129 Power integrity
Not changed in this round. The In2 +5V (0.8 mm, 0.5 oz) margin remains as reported earlier: 0.56 A capacity at ΔT 10 °C against a TPS2553 limit of about 0.4–0.5 A. It has not been widened yet, because the routing is not closed.

## RD-130 DRC cleanup
Not done on a final board. It is pointless while the routing is still changing. The W6 items (3 starved thermal, 5 stubs) still apply to W6.

## RD-131 Verification done this round
- `verify.py` V12 vs W6: MAINS 103/103, buck 9/9, footprints moved 0, pad nets 0, zones identical.
- Clearance screen 0; NPTH 0.
- Native KiCad was not run on V12. V12 is not a candidate.

## RD-132 Quotations (JLCPCB online, 100 × 85 mm, ENIG, impedance ±10 %, bare PCB, USD)
| Qty | 4L JLC04161H-7628 | 6L **standard** JLC06161H-3313 | 6L **special** JLC06161H-7628 |
|---|---|---|---|
| 5 | 59.73 | 83.73 | 116.81 |
| 50 | 138.03 | 148.43 | 181.51 |
| 100 | 190.63 | 229.43 | 262.51 |
| 500 | 637.43 | 729.93 | 763.01 |
| 1000 | 1196.03 | 1355.63 | 1388.71 |

- Special minus standard = exactly the $33.08 stack-up fee at every quantity.
- JLCPCB marks the special stack-up as not available for economic PCBA.
- Actual thickness: standard 1.5384 mm, special 1.5544 mm.
- **Full PCBA cost: NOT obtained.** The JLCPCB PCBA quote needs the Gerber, BOM and CPL uploaded with a JLCPCB login. That is an upload of the user's design files to a third-party site, which needs the owner's explicit approval.

## Recommendation (owner / reviewer decision)
1. **Final closure by interactive routing in KiCad** (push-and-shove router and diff-pair router), starting from W6 (9 links). The remaining work is local and well defined, and better suited to interactive routing than to the automated tools.
2. **Or switch to the standard JLC06161H-3313 stack-up.**
   - It is $33 cheaper per order and supports economic PCBA.
   - USB becomes about W 0.20 / S 0.20.
   - The 0.8 mm power and the isolation rules stay the same.
3. **Or a wider SELV re-floorplan beyond U18/U9.** Move the LAN/J5/U18 pocket parts (R122–R127, R132, C63, R56) into the low-occupancy east columns (x 134–146).
