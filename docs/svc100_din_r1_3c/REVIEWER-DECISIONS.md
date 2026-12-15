# SVC-100 DIN R1.3c - REVIEWER-DECISIONS (RD-14 to RD-20)

Classes: D datasheet table, G graph (typical), A assumption, C calculation, S simulation, M measured (none yet), P sourcing.

| RD | Action in R1.3c | Status |
|---|---|---|
| RD-14 U16 | Nexperia 74LVC1G123DP,125 on TSSOP-8 kept; RD-08 closed; procurement checked from listings (P): element14 UK 2825 + 24,000 incoming, Future DE 30,000 (MOQ 3000), DigiKey out of stock in several regions, LCSC variable. **Not confirmed by an order** | CLOSED (footprint); procurement OPEN (V-2) |
| RD-15 pull-up | Baseline A 47k/100nF kept in the schematic. A/B/C analysed in input_stage_r13c.txt and listed in BOM-ALTERNATES. false_trigger() parameterized | Analysis done; decision by EVT-06g |
| RD-16 sim | 2.2k and cable/contact resistance varied, temperature added, every input labelled D/G/A/C/M | DONE |
| RD-17 EVT | 10k sense removed (SMU, record VR); UPR criterion shared by EVT-06/06d with IC absolute minimums; tW mandatory 40-250 ms vs target 80-140 ms vs production 70-140 ms; EVT-06g added | DONE (plan); E-2 open |
| RD-18 opto footprint | Accepted as proposed correction; EVT-01c (fillets, X-ray) added; assembler confirmation requested in BLOCKERS L-1 | OPEN (L-1) |
| RD-19 gates | Six-stage structure in RELEASE_GATES.md; stage 1 (prototype schematic release) has no EVT dependency | DONE |
| RD-20 vendors | Requests and e-mail texts ready; **not sent** - no access to the company mailbox from this tool | OPEN (V-1) |

## RD-15 result summary (input_stage_r13c.txt, C/S on D/G/A inputs)
Margins at 85 C (worst temperature for OFF), and at -10 C where ON is worst for option A:

| Option | ON, no ageing | ON, ageing x0.5 (A) | OFF, leak typ + ICEO typ (G) | OFF, ICEO max-est (A) | OFF, clamp leak max-est (A) | Fall time, 85 C, ageing |
|---|---|---|---|---|---|---|
| A 47k/100nF | 1.75 (1.62 at -10 C) | **0.88 FAIL** (0.81 at -10 C) | 38.6 | **0.51 FAIL** | 1.22 | no detection |
| B 68k/68nF | 2.53 | 1.27 | 26.6 | **0.35 FAIL** | **0.85 FAIL** | 7.6 ms |
| C 100k/47nF | 3.72 | 1.86 | 18.1 | **0.24 FAIL** | **0.57 FAIL** | 3.9 ms |

Interpretation:
- The reviewer's statement holds: a higher pull-up gains ON margin and loses OFF margin.
- **No option passes every pessimistic case at 85 C.** The deciding quantities are unknown: CTR at about 0.6 mA after ageing, ICEO at 85 C and VCE 3.3 V, and the maximum hot clamp leakage.
- The "max-est" values are deliberately pessimistic assumptions. One example is 100 nA x the Fig. 9 slope, which gives 33 uA ICEO at 85 C.
- With typical-graph values, all three options pass OFF with large margin and A has ON margin 1.6-2.0 without ageing.
- Recommendation: keep A as EVT baseline (as instructed), fit B and C on other channels (EVT-06g), and measure ICEO, CTR and clamp leakage (EVT-06c/06f). Choose the production option from measured data. Option B is the balanced candidate if A fails the ageing-adjusted ON check.
