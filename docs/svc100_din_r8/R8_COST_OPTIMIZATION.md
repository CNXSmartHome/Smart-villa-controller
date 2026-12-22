# R8 A8 — Cost study, rev 2 (design-to-cost basis: 500 units)

| | |
|---|---|
| Date | 2026-12-22 |
| Disposition | Reviewer: 500 units is the design-to-cost **target**, not a production commitment. Keep separate estimate and quote tables |
| Sources | `calc/cost_opt_a8.py` → `.out` (estimate); `calc/quote_bom_a8.py` → `R8_QUOTE_BOM_SVC-*.csv` (quote-only exports, **not uploaded**) |

Nothing here is a quote. No function, rating or safety feature was reduced to reach any number.

## 1. Estimate table — PCBA (USD per unit)

| Qty | SVC-100 parts SMT+THT | SVC-100 PCBA | SVC-200 parts SMT+THT | SVC-200 PCBA |
|---|---|---|---|---|
| 5 | 30.78 | 106.78 | 38.99 | 116.79 |
| 100 | 23.10 | 32.67 | 29.39 | 39.04 |
| **500 (target basis)** | **19.82** | **25.40** | **25.29** | **30.88** |
| 1000 | 18.44 | 23.20 | 23.51 | 28.29 |

What each PCBA figure contains:

- Included:
  - PCB A + B (4-layer ENIG) and the M3 stack;
  - SMT and THT assembly;
  - JLC loading fee of $3 per unique extended part per order (56 unique parts on SVC-100, 59 on SVC-200).
- Not included: the unresolved references (SVC-100 = 11, SVC-200 = 17).
- Separate lines per unit, in the `.out` file: plugs, Thai 3D-printed enclosure, shipping CN → TH, external PSU and relays.
- V-7 protection is extra: +$0.30 … 4.40 on SVC-100 and +$0.50 … 6.60 on SVC-200, and it excludes the network rework from the V-7 rev 2 review.

Change from rev 1: parts moved into the JLC assembly DB (C95841, C90540, C137796, C131054). The unresolved TBD lines are no longer costed.

## 2. Quote table — empty until PO authorises RFQs

| Qty | SVC-100 PCBA quote | SVC-200 PCBA quote | Enclosure quote (TH) | Forwarder quote | DMPH6050SSDQ-13 quote | Quote date |
|---|---|---|---|---|---|---|
| 5 | OPEN | OPEN | OPEN | OPEN | OPEN | OPEN |
| 100 | OPEN | OPEN | OPEN | OPEN | OPEN | OPEN |
| 500 | OPEN | OPEN | OPEN | OPEN | OPEN | OPEN |
| 1000 | OPEN | OPEN | OPEN | OPEN | OPEN | OPEN |

## 3. Against the study targets (500-unit basis)

| | PCBA @500 | + V-7 (PTC … TBU) | Target | Verdict |
|---|---|---|---|---|
| SVC-100 | 25.40 | 25.70 … 29.80 | 27–30 | Inside the target band at the top end. Unknown: the V-7 network rework and the C9/C7 change |
| SVC-200 | 30.88 | 31.38 … 37.48 | 33–36 | Below the band with PTC, above it with TBU |

At 100 units both variants stay above target (SVC-100 32.67, SVC-200 39.04).

## 4. Levers (unchanged, no safety or function reduction)

| Lever | Estimated saving |
|---|---|
| L1: JLC Basic consolidation | about −$0.45 |
| L3: TPS4H160B through a Thai distributor | −$0.76 / −$1.52 |
| L6: FDM-farm enclosure | −$1.50 |

Rejected: removing the USB port, the DIP options or any protection, and making PCB B smaller (architecture is frozen).
