# A16-08 — PCB A power distribution plan (before hand routing)

Pad positions are from the current placement (board 100.5…199.5 × 100…181.5 mm).

## 1. Where the power nets are
| Net | Pads (x, y mm) | Comment |
|---|---|---|
| 24V_IN | J1.1 THT (171.8, 110.1) → F1.1 (192.5, 134.1) | ~31 mm path, top-right quadrant |
| 24V_F | F1.2 (195.3, 134.1), D1 (187.3, 125.8), Q1.5–8 (184.2, 124.3–128.1) | short, top-right |
| **24V_RAIL** | Q1.1/3 (179.2, 124.3/126.8), C1 (178.8, 105.9), D2 (177.1, 101.5), C2/TP6/F2 (176–179, 138–141), F5 (150.4, 133.3), F8/F9 (138.9/143.8, 137.1), **Q5.7/8 (113.7, 134.8–136.1), Q7.7/8 (121.4, 134.8–136.1)**, C59 (101.8, 141.0), **U48.1/2 (182.7–184.4, 160)**, R2/R23/R136 dividers | spans the **whole board width (~80 mm) and height (~60 mm)** |
| RAIL_S / RAIL_S_X | Q5.1/3, Q7.1/3 + C33/C37, R50/R56, D6/D7 | local to Q5/Q7 |
| 24V_OUT_SW(_X) | Q5.5/6 → U41.20–23 (114.2, 127.6–129.6); Q7.5/6 → U45.20–23 (122.3, …) + C34–C40, R43/R46/R54/R60, TP17 | local, ≤ 15 mm |
| OUT1–6 | U41/U45 pins → J2/J3 field terminals | per channel 2 A |

## 2. Proposal (needs reviewer disposition — it touches the "no PWR_MAIN on 0.5 oz inner layers" rule)
- **24V_RAIL as a pour on L3 (In2.Cu)**, shaped as a band ≥ 15 mm wide from Q1 (right) to Q5/Q7 (left), with a branch down to U48.
  - IPC-2221B inner 0.5 oz needs ≥ 9.45 mm for 5 A at ΔT 20 K, so a 15 mm band has margin.
  - Each pad connects through ≥ 2 vias of 0.3 mm (≥ 4 at Q1, Q5, Q7 and U48).
  - Why: on L1/L4 the rail would have to weave between dense SMD placement for 80 mm at 1.85 mm width. That is long, and it would cross the safety-logic area, which conflicts with the SAFETY clearance rule.
  - The spec forbade **traces** of PWR_MAIN on the inner layers. This is a wide plane instead; reviewer to accept or reject.
- **Short PWR_MAIN segments** on L1, as pours or ≥ 1.85 mm traces:
  - 24V_IN (J1 → F1), 24V_F (F1 → D1 → Q1);
  - RAIL_S and 24V_OUT_SW(_X) between Q5/Q7 and U41/U45.
- **L2 stays solid GND.** The 3V3 rail is routed as traces/pours on L3 outside the 24V band, and on L4.
- **Separation:**
  - The 24V_RAIL band on L3 keeps ≥ 0.6 mm (class) from SAFETY nets on L3 and does not pass under the buck switch loop.
  - SAFETY routing on L1/L4 stays above L2 GND, not above the 24V band where avoidable.
- **Checks after this milestone:**
  - native DRC;
  - fill + plane audit (islands, neck-downs at via fields);
  - drop estimate J1 → Q5/Q7 against the RD-A16.1 budget (≤ 0.3 V shared);
  - via count per transition (≥ 1 A per 0.3 mm via, VERIFY at the fab).

## 3. Placement finding before routing — FIND-RT-3 (blocks routing of the output stage)
- U41 sits at (111.35, 128.6) and U45 at (119.4, 128.6): both HTSSOP-28, 8.05 mm apart.
- U41's right pad column (VS 20–23, OUT1…OUT4) ends at x = 114.95. U45's left pad column starts at x = 115.80. The corridor between them is **0.85 mm**.
- On U41 the VS pins (24V_OUT_SW, 127.6–129.6) and all four OUT pins (124.4–132.8) face that corridor.
- Fanout needed under the A16-06 rules: VS 1.85 mm (PWR_MAIN) + 4 × OUT 0.55 mm, each with 0.6 mm clearance → **≈ 7 mm**, or the OUTs must go through vias. Vias do not fit in a 0.85 mm corridor either.
- Q5's 24V_OUT_SW pads (113.7, 137.4–138.7) can reach the VS pins only through the same column, which also holds the OUT3/OUT4 pins (y 130.9–132.8).
- **Conclusion:** the output stage (U41/U45/Q5/Q7) cannot be routed to the spec as placed. Placement refinement is needed before routing that area, e.g. U45 (+ Q7 and its passives) moved right by ≥ 7 mm, or U41/U45 rotated so the OUT/VS side faces the J2/J3 terminals. Also check the thermal spreading of both EPs.
- This is an engineering placement change. It will be done as a separate commit with native DRC/parity and reviewed before routing this area. Other areas, e.g. J1 → F1 → Q1, can proceed.
