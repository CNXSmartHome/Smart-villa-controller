# SVC-100 DIN EVT-R6 - status against RD-55..RD-58

Branch `hardware/svc100-din-evt-r6` from 9b4381e. No tag. PCB fabrication and 230 VAC: **NO-GO**. Classes: D datasheet, R reviewer-read drawing, G native KiCad / CAD, C calculation, A assumption, M sample measurement required.

| RD | Result | Class |
|---|---|---|
| RD-55 B2 | **Main PCB:** H3 moved (145.5, 84.5) -> (146.0, 121.0); J9 moved 2.5 mm up (pin 1 141.0, 93.0). Native DRC 0 errors. MAINS copper unchanged. New H3 is 60 mm from mains bodies. | G |
| | **HMI PCB:** right edge 143.5 -> 136.6 (-6.9 mm; 6.2 interference + tolerance). H2/H4 moved to x 132.5. SW2 moved 1.0 mm left and its 2 tracks re-routed. All 6 LEDs and the button kept. DRC 0 errors, 0 missing links. | G |
| | **Enclosure (gen_case_evt_r6.py, positions from the R6 board):** cover screw post follows H3; HMI bosses at x 29; button hole x 30; old bottom RJ45 window and its WiFi plug removed; front RJ45 opening; nose LAN stack; bracket; blanking insert; HMI harness re-routed outside the LAN stack (y < -17.6). | G |
| | **Interference against every modelled body: none.** Key gaps: RJ45-side wall 1.0, module-HMI 1.19, adapter-HMI 1.20, adapter-F2 (mains) 13.4, ribbon-harness 3.3, H3 screw-J9 3.6 mm. LAN ribbon length 65.6 mm (<= 100). | G |
| | **Tolerance stack (TOLERANCE-STACK-R6.txt):** G4-G7 pass worst case. G1 (RJ45-wall), G2 (module-HMI) and G3 (RJ45-opening) pass RSS only and fail worst case by 0.4-0.9 mm. Recommended fix: locate the RJ45 directly in the cover opening (hood/index on the bracket), which shortens those chains. Final B2 validation remains OPEN. | C/A |
| RD-56 USB | U3 kept. Pair geometry computed with a 2-D field solver: W 0.30 / S 0.15 mm on F.Cu over In1 gives 90.7-92.4 ohm (no solder mask) (C). The JLCPCB online calculator returned no result in the browser, so fab confirmation is M. **Not routed** (see RD-58). | C |
| RD-57 | Adapter orientation matches the WIZnet pinmap: J2 (module J1) left, J3 (module J2) right, pin 1 at the RJ45 end, no mirroring. **Keying bar** on the bracket 4.55-7.75 mm beyond pin 6: correct module clears by 1.4 mm; module rotated 180 degrees collides (CAD 71.8 mm3), so it cannot seat. Depends on the module PCB ending 3.95 mm beyond pin 6 (A), which must be confirmed on a sample (M). | G/A |
| | **Adapter PCB 32 x 27.8 mm:** J1 moved to the B side, which shortens the adapter and clears the J6 plug. Routed (Freerouting on this 12-connection board, then checked). DRC 0 errors, 0 missing links, chain check 12/12. | G |
| RD-58 | Baseline 0b3f6bc verified. **Blocker:** no interactive push-and-shove router is available through these tools, so manual routing of the main PCB cannot credibly be done here. Clean handoff package prepared (ROUTING-HANDOFF-R6.md + ROUTING-MILESTONES-R6.csv, 100 nets in 8 milestones with pads and constraints). **Main PCB routing completion is not claimed.** | - |

Still OPEN: SD-1, SD-2A, SD-2B, SD-6, contactor suppression, physical module verification, final B2 mechanical validation, main PCB routing, fab stack-up confirmation.
