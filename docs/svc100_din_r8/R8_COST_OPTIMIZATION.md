# R8 A8 — Cost optimisation study (RD-A8-BOM-REVIEW §5)

Date: 2026-12-22.

Sources:

- Tables: `calc/cost_opt_a8.py` → `calc/cost_opt_a8.out`.
- Parts: the attribute-matched BOM from this round (`R8_SCH_A8_BOM.csv`).

Every line other than parts is **[ESTIMATE]**, for two reasons:

- No JLC, Thai print-shop or forwarder quote was requested, because a BOM upload needs PO approval.
- About 40 % of part prices are estimates (`Src = E`).

**This is not a quote.** No function, rating or safety feature was removed to reach any number below.

## 1. Cost table @100 (full table for 5 / 100 / 500 / 1000 is in the `.out` file)

| Line | SVC-100 (4 CH) | SVC-200 (6 CH) |
|---|---|---|
| SMT parts | 20.05 | 25.95 |
| THT parts (KEFA headers, B2B) | 3.49 | 4.28 |
| PCB A + B (4L ENIG) + M3 stack | 3.38 | 3.38 |
| SMT assembly | 3.60 | 3.60 |
| THT assembly | 0.90 | 0.90 |
| Extended-part loading fee (57 / 60 unique × $3 / 100) | 1.71 | 1.80 |
| **PCBA** | **33.13** | **39.91** |
| Mating plugs KF2EDGKC | 1.24 | 1.84 |
| Enclosure: CNX DIN 6M, 3D-printed in Thailand | 6.00 | 6.00 |
| Shipping CN → TH (per order / qty) | 1.20 | 1.20 |
| **Controller delivered** | **41.57** | **48.95** |
| Not included: V-7 series protection (PTC … TBU) | +0.30 … 4.40 | +0.50 … 6.60 |
| Separate: external 24 V PSU / relays × channels | 13.00 / 28.00 | 13.00 / 42.00 |

Not costed: 9 placed references on SVC-100 and 13 on SVC-200 are still UNASSIGNED. These are the RS-485 network (ECO-9R), C9, and the F3/F4/F6/F7 V-7 elements.

### Enclosure (Phoenix BC → CNX Thai 3D print)

| | EVT (5–10 pcs) | 100 | 500 | 1000 |
|---|---|---|---|---|
| Process | FDM, PETG/ASA, 2 parts + 4 M3 heat-set inserts | FDM farm or SLS/MJF | SLS/MJF | SLS, or decide on an injection mould |
| Per unit [ESTIMATE] | 9.0 | 6.0 (4.5 with FDM farm, L6) | 4.5 | 3.8 |

The flammability rating (V-0, or a recorded justification) must be settled before the material is chosen (CNX-RSC-001 §8). The previous Phoenix estimate was $8.5 @100.

## 2. Levers (no reduction of function, rating or safety)

| Lever | SVC-100 | SVC-200 | Status |
|---|---|---|---|
| L1: non-critical passives → JLC Basic codes with the same or better rating | −0.45 | −0.45 | Candidate (must pass `test_bom_integrity.py`) |
| L3: TPS4H160B through a Thai distributor (DigiKey TH ฿63.31 @100 ≈ $1.84) | −0.76 | −1.52 | Candidate (same MPN; consignment fee to be quoted) |
| L6: FDM farm enclosure at 100 pcs | −1.50 (controller) | −1.50 | Candidate (flammability) |
| L5: THVD2410 → THVD2450 | ? | ? | Not Verified (restricted part, needs focused review) |
| L4: smaller PCB B | — | — | Rejected (architecture R8-A8 frozen) |
| Removing the USB service port, dropping the bias/termination DIP, or cheaper protection | — | — | **Rejected**: reduces function or safety |

## 3. Result against the study targets (PCBA @100)

| | Now | With L1 + L3 | Including V-7 (PTC … TBU) | Target | Verdict |
|---|---|---|---|---|---|
| SVC-100 | 33.13 | 31.92 | 32.22 … 36.32 | 27–30 | **Not reached @100** |
| SVC-200 | 39.91 | 37.94 | 38.44 … 44.54 | 33–36 | **Not reached @100** |

At 500 pcs the PCBA is 25.74 (SVC-100) and 31.52 (SVC-200) before V-7. Both are within target with V-7 Option B (PTC) and above target with Option A (TBU).

The gap at 100 comes mainly from three things:

- The safety-restricted ICs, which cannot be swapped without a focused review.
- The ESP32-S3 module.
- Fixed SMT setup and extended-part fees.

Recommendation for PO: use 500 pcs as the cost basis for the targets. Alternatively, accept the @100 figures for EVT/pilot.

## 4. What would make these numbers real
1. PO approval to upload the BOM to the JLC BOM tool, to get a quote and a list of Basic and Extended parts.
2. Quotes from Thai 3D-print shops (FDM/SLS) for the DIN 6M enclosure STEP.
3. A forwarder quote CN → Chiang Mai.
4. Decisions on V-7 and C9/C7, which change about 4 lines.
