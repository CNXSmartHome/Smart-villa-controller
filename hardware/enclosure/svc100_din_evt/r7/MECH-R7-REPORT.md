# EVT-R7 3D mechanical assembly rebuild (closure item 6)

**Script:** `gen_case_evt_r7.py`, which is the R6 script with three changes:
- part positions come from `positions_r7.json`, read from the EVT-R7 board (`2875c27`);
- PS1 and K1–K4 are added to the list of MAINS-side bodies;
- coax/SMA-to-MAINS gaps are added to the report.

**Tool:** CadQuery, using the KiCad STEP models for the parts. Outputs: `svc100_din_assembly_r7.step` and the part STEP files, `interference_r7.json`, `run_r7.log`, `placement_r7.json`.

## Board-to-model delta
- Only 6 footprints moved since the R6 model: R122, C21, C4, TP18, TP19, R56. All are small SMD/test parts and none is modelled as a separate solid.
- The modelled bodies (connectors, relays, PS1, fuses, MOVs, ESP32, LAN module, HMI, coax, SMA, screws) are at the same positions as in R6.
- The silkscreen additions have no mechanical effect.

## Results
- **Solid-to-solid interference: none.**
- Base, cover, foot and button solids are valid. Envelope: base 105 × 90 × 14.2 mm, cover 105 × 90 × 52.9 mm.

**Antenna coax / SMA bulkhead to MAINS-side bodies** (surface to surface):

| Item | Gap |
|---|---|
| coax 1.37 → **PS1** | **2.00 mm** |
| SMA bulkhead → **PS1** | **4.25 mm** |
| coax → K4 / K3 relay body | 4.85 / 6.47 mm |
| coax → K2 / K1 | 14.8 / 24.3 mm |
| coax → F2 | 33.0 mm |
| coax → cover | 7.75 mm |
| coax → HMI harness | 4.82 mm |

**Other SELV / metal accessories to MAINS-side bodies:**

| Item | Gap |
|---|---|
| LAN adapter → K4 | 1.04 mm |
| HMI harness → K4 | 1.64 mm |
| J6 → K4 | 1.65 mm |
| BT1 → PS1 | 1.70 mm |
| screw2 → PS1 | 5.75 mm |

## Assessment
1. **The coax/SMA route does NOT meet the project's 8.5 mm reinforced-insulation target to PS1 if that target is applied to body surfaces.**
   - The SMA bulkhead is accessible metal on the outside of the case, bonded to SELV/GND through the coax shield.
   - PS1 (MeanWell IRM-10, encapsulated) and the relay bodies are insulating housings around live parts. The true insulation distance is from the live parts inside to the SMA, and it is larger than the body-surface gap. It cannot be proven from this model.
   - **Status: OPEN for the independent insulation review.**
   - Mitigation options:
     - (a) an insulating/plastic panel feed-through or an antenna with a non-conductive mount, so no SELV metal is accessible;
     - (b) re-route the coax with clips on the cover side to ≥ 8.5 mm from PS1 and the relays. The SMA position would still be limited, because the bottom-left corner is occupied by PS1;
     - (c) use PS1/relay insulation certificates (reinforced between live parts and the enclosure surface) as evidence.
   - **I recommend (a). It needs an owner decision.**
2. **The same principle applies** to the LAN adapter, HMI harness and J6 near the K4 relay body (1.0–1.7 mm) and to BT1 near PS1 (1.7 mm). All of them are SELV parts next to MAINS component housings. The relay datasheet insulation (coil–contact and contact–body) and PS1's housing rating must be confirmed in the independent review.
3. **Tight assembly gaps (< 1 mm), to check against enclosure tolerances:**

   | Item | Gap |
   |---|---|
   | J1 → cover | 0.70 mm |
   | LAN RJ45 → cover side wall | 0.63 mm |
   | RJ45 plug → cover | 0.80 mm |

   USB plug to base/cover (R2 value 0.75/0.77 mm) is not re-reported by the R6/R7 script.

   With typical FDM/SLA tolerances (±0.2–0.3 mm) plus PCB placement in the case (±0.2 mm), these can close. A first-article fit check on printed parts is required. **Mechanical verification stays OPEN until a physical sample is checked.**
4. **DIN / consumer unit compatibility:** the outer envelope is unchanged (105 × 90 mm, 6-module DIN 43880-style profile, 45 mm nose). The antenna placement in a metal consumer unit is covered under item 7.

Not claimed: physical fit, insulation compliance or certification. Fabrication and 230 VAC energisation remain NO-GO.
