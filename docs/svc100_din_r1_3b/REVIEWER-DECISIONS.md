# SVC-100 DIN R1.3b - REVIEWER-DECISIONS (RD-08 to RD-13)

Branch `hardware/svc100-din-r1.3b` (from R1.3a `1efbe09`). Commit 1 `8e6fed1` = reviewer text verbatim. Commit 2 = this revision. No release tag. No new features.
Evidence classes: **D** datasheet table/drawing, **G** datasheet graph (typical), **N** netlist, **C** calculation, **S** simulation, **T** physical test, **P** sourcing, **A** assumption.

## Checks (N)
ERC 0/0. `check_netlist.py` 168/168 PASS. `pinout_audit.py` 42 parts, 295 pads, 0 mismatches, **no part left at level C**. `netlist_diff_R1.3a_R1.3b.md`: only U11-U15 footprint changed; no value, pin, net or GPIO change.

| RD | Result | Status |
|---|---|---|
| RD-08 U16 | VSSOP-8 common footprint evaluated; true assembly-time compatibility **not established** -> Nexperia 74LVC1G123DP on TSSOP-8 retained (no change) | CLOSED as decision, pending reviewer acceptance |
| RD-09 inputs | 330R / 4.7k / PMEG6010CEJ kept as EVT candidates. Verification done; **new finding on CTR margin** (below); decision needed on pull-ups | OPEN (reviewer decision + EVT-06/06c/06d) |
| RD-10 CHINT | NCH8-25/20 retained; data request prepared | SD-6 OPEN |
| RD-11 Mersen | FR10GG50V2 prioritized; PSU inrush 0.4 A2s = about 9 % of 4.4 A2s pre-arcing; contactor coil inrush still missing; not proof of coordination | SD-1, SD-2 OPEN |
| RD-12 EVT | EVT-04c, 06, 06c, 06d, 14, 15 corrected; EVT-13a added | DONE (plan) |
| RD-13 docs | Level-C pinouts and footprints checked; **U11-U15 footprint corrected** | DONE |

## RD-08 detail
| Item | TI SN74LVC1G123DCUR | Nexperia 74LVC1G123DC,125 | Same? |
|---|---|---|---|
| Pin assignment (D) | 1 A, 2 B, 3 CLR, 4 GND, 5 Q, 6 Cext, 7 Rext/Cext, 8 VCC | identical | Yes |
| Pitch / lead width (D) | 0.5 / 0.17-0.25 | 0.5 / 0.17-0.27 | Yes |
| Overall span / body (D) | 3.0-3.2 / 2.2-2.4 x 1.9-2.1 (values read, labels not unambiguous) | HE 3.0-3.2, body 2.2-2.4 x 1.9-2.1 | Probably |
| Lead length (D) | not unambiguously read | Lp 0.15-0.4 | **Not verified** |
| Land pattern (D) | example 0.3 x 0.85, overall (3.1): reference edge/centre not confirmed | no Nexperia land pattern read; KiCad VSSOP-8 uses 0.35 x 1.25 at +/-1.4 | **Not verified** |
| Timing (D/G) | check point 10k/0.01 uF typ 100, max 110 us; K about 0.9-1.3 at large Cext (plot) | K = 1 for Cext > 10 nF; max 1.05 x typ; no minimum | **Different spread**: TI could give about 144 ms > 140 ms EVT-04c limit |
| Start-up (D) | "Glitch-free power-up reset on outputs", Ioff | "Power-on reset on outputs", IOFF | Equivalent |
| Sourcing (P) | Active, 3000/reel | DigiKey out of stock in several regions; Avnet 15,000, Future 24,000 | Both obtainable, neither confirmed for this build |

Decision under the RD-08 rule: retain **Nexperia 74LVC1G123DP,125 on TSSOP-8**. TI remains a documented alternate that needs a board revision. No universal footprint is created.

## RD-09 detail (input_margin_r13b.txt)
- **Resistor tolerance (S):** LED current 0.73-1.08 mA; contact wetting current 0.94-1.29 mA (+5V 4.18-5.125 V, all resistors +/-1 %).
- **Wetting vs LED current:** about 0.2 mA of the contact current flows in the 4.7k shunt, not the LED. About 1 mA wetting suits gold, reed and open-collector outputs; silver contacts may need more (to be stated in the installation guide).
- **Hot leakage (G):** PMEG6010CEJ Fig. 2 re-read independently: about 60-70 uA at 85 C and 600-700 uA at 125 C (typical), consistent with the reviewer. Threshold 181 uA -> 2.6x on typical at 85 C; **inputs are not valid at 125 C**. EVT-06c target < 90 uA at 85 C kept.
- **CTR at actual current (G) - new finding:** LTV-8X7 Rev.U Fig. 5 gives normalized CTR about 0.21 at 0.73 mA (R1.3 design_calc used 0.5, which was optimistic). Fig. 7: 0.65 at 85 C. With rank-B minimum 130 %:
  - 85 C, no ageing: 2.4x margin with the 47k pull-up.
  - 85 C with the assumed 50 % end-of-life CTR (A): **1.19x** with 47k; 2.5x with 100k.
  - **Reviewer decision requested:** (a) keep 47k and rely on EVT-06f plus Lite-On ageing data, or (b) change R71/R81/R91/R101/R110 47k -> 100k and C31-C34/C35 100 nF -> 47 nF (same 4.7 ms filter). Option (b) is a value-only change; it is **not implemented** in R1.3b.
- **330R 0603 fault dissipation (S/C):** -28 V powered 35 mW; clamp failed open 46 mW; +28 V about 0; closed contact 0.55 mW. Rating 100 mW at 70 C, about 82 mW at 85 C -> worst case 56 % at 85 C.
- **Unpowered faults (S/C):** all five at -28 V: +5V -0.19 V (open) to -0.11 V (100k load). +28 V: no forward path into the rails. EVT-06d now fails any partial powering.

## RD-13 detail
See PINOUT-AUDIT.md (R1.3b footprint section). U5, U11-U15, J5, Q5, Q6, Q8 raised to level B from manufacturer documents. **The KiCad SMDIP-4_W7.62mm pads did not reach the LTV-817S lead toes (10.16 mm span); changed to SMDIP-4_W9.53mm.** This is the only design file change in R1.3b.

## Independent input still required
VENDOR-DATA-REQUESTS.md lists the questions for CHINT, Mersen, Nexperia and Lite-On and the laboratory quotation (SD-2, EVT-10 to EVT-15). These close the remaining decisions; no further circuit change is proposed except the RD-09 pull-up option.

## Release status (RELEASE_GATES.md)
Architecture GO; Preliminary placement GO (re-check U11-U15 width); Schematic freeze CONDITIONAL; Final PCB routing NO-GO; Production NO-GO; 230 VAC NO-GO.
