# RD-A11-02 — V-7 protection convergence (candidate rev 3)

Baseline 031c134. Status: **OPEN — candidate only**, separate from baseline. No PASS. Evidence: `calc/v7_dynamic_a11.py` → `.out` (time-step model; datasheet/listing limits; not SPICE, not bench).

## 1. Reviewer-proposed parts checked in the JLC parts DB (Mac, 2026-12-22)

| Part | Code given | JLC DB result | Status |
|---|---|---|---|
| TBU-CA065-200-WH (Bourns) | C913221 | Bourns, 2,089 pcs | reference (kept) |
| TBU-CA065-100-WH (Bourns) | C840527 | Bourns, 100–200 mA, 13.2 Ω, Vreset 20 V, 490 pcs | candidate |
| TISP4070H3BJ (Bourns) | C2650097 | **code not in DB**. In DB: **C911387 TISP4070H3BJR-S**, Bourns, SMB, ITSP 300 A 8/20 + 100 A 10/1000 (corrected A12; A11 text said "100 A"), IH 150 mA, VT 3 V, V(BO) 70 V, **91 pcs**; also C2650078 TISP4070M3BJR-S (50 A), 160 pcs | **candidate secondary** |
| P0640SALRP (Littelfuse) | C126821 | not in DB. In DB: C223948 P0640SCLRP Littelfuse (VS 77 V, 103 pcs); C2901312 "P0640SC" = **TECH PUBLIC** (clone, 7,619 pcs) | VS 77 V > 70 V; the clone is rejected (IR-AVL-01) |
| TVS5800VEBR (TI) | C53354305 | not in DB | not evaluated further (reviewer: unidirectional, guaranteed clamp not enough, stock 0) |
| MAX13442EASA+ (±80 V transceiver) | C1544035 | ADI/Maxim, 250 kbps, 4.75–5.25 V, 70 pcs | fallback only (5 V supply, level interface, re-review) |
| GDT 2036-09-SM-RPLF (Bourns) | C720652 | Bourns, 90 V ±20 %, 9,521 pcs | DC sparkover 72–108 V; **holdover vs a 57 V miswire source not shown** → not preferred |
| GDT 2036-15-SM-RPLF | — | not in DB | preferred by the reviewer (150 V; holdover tested at 80 V) → sourcing OPEN |
| SMAJ58CA (Diodes / Changjing) | C134998 / C1509542 | — | rejected (VC 93.6 V) |

## 2. Dynamic model results (one leg)

| Case | TBU-200 + SMAJ30CA | TBU-200 + TISP4070 | TBU-200, no secondary |
|---|---|---|---|
| 28.8 V DC, Rs 0.5–1000 Ω | node ≤ 28.8 V, no steady stress (low-Rs onset may trip the TBU via the AC-term pulse → blocked, safe) | same | same |
| 57 V DC, Rs ≤ 20 Ω | trips, blocked | trips, blocked | trips, blocked |
| 57 V DC, Rs 50–1000 Ω | **TVS 0.75–12.8 W steady** (sub-trip) | **no stress**: TISP stays off (VDRM 58 V), node ≤ 57 V, THVD sees ≤ 57 V | node ≤ 57 V, no stress |
| Surge 0.5 kV, 2 Ω | node **83 V** (> 70 V) | node limited to V(BO): **70 V DC / ≈ 78 V impulse** (> 70 V for < ~1 µs), then the TBU blocks and the TISP resets | node **455 V** |

TBU-100 gives the same picture with a lower trip window (100–200 mA). That narrows the sub-trip band but raises the risk of nuisance trips under bus contention (THVD2410 short-circuit current up to the hundreds of mA). Not preferred for RB.

**Finding:** the thyristor (TISP4070) solves the DC sub-trip problem that every TVS option had. It does not conduct at 57 V, and once it fires, its ~3 V on-state forces the TBU to trip. The two open points are:

1. **Impulse V(BO) ≈ 78 V vs the THVD2410 ±70 V abs max**, for under about 1 µs. That needs TI guidance on short transients, or a bench surge test after energizing approval. The no-margin fallback is MAX13442E (±80 V), which needs a 5 V supply and a logic interface.
2. **VDRM 58 V vs the 57 V miswire = 1 V margin at 25 °C.** VDRM falls at low temperature [VERIFY Bourns temperature coefficient]. If the TISP fires on a 57 V source of 150–400 mA (Rs ≈ 130–360 Ω), it can latch with the TBU un-tripped: about 0.8–1.2 W in the TISP plus about 0.7–1.6 W in the TBU. That is not a burn-out, but it is a sustained stress → OPEN.

## 3. GDT primary (CM ±1 kV target)
- One 3-pole GDT per bus at the terminal (A, B, GND); DNP in the candidate until sourced.
- 2036-15 (150 V) is preferred: holdover at 80 V means it extinguishes against the 57 V miswire after a surge.
- Coordination chain: GDT (fires at ~hundreds of V on fast edges) → TBU (Vimp 650 V) → TISP (≤ 78 V). The GDT impulse sparkover vs the 650 V TBU Vimp must be read from the Bourns curve [VERIFY]. A footprint has to be created.

## 4. Candidate rev 3 (`candidates/a11_v7/`)
Per bus: GDT (DNP) → per leg TBU-CA065-200-WH (C913221, 3-pin symbol, pad 2 NC) → TISP4070H3BJR-S (C911387) to GND → B2B → AC termination + bias DNP (unchanged from rev 2).

Not merged into the baseline (reviewer: do not merge an unresolved protection candidate).

## 5. Open for the reviewer
1. Accept TISP4070 as the secondary direction, with the ≈ 78 V / < 1 µs impulse question routed to TI or a bench test?
2. VDRM 1 V margin: accept with a temperature check, or require a 64 V-class thyristor? A higher VDRM raises V(BO) above 70 V and needs MAX13442E.
3. GDT 2036-15 sourcing (not in JLC DB): consignment or another 3-pole GDT with ≥ 80 V holdover.

## 6. ERC (KiCad 10, Mac, 2026-12-22)
Candidate rev 3: **0 errors, 3 warnings**. All three warnings are footprint library 'CNX' on the three GDT symbols (E1–E3, DNP). Their footprint `CNX:GDT_Bourns_2036-SM` does not exist yet, so the warning is correct. It stays visible until the footprint is drawn from the Bourns drawing; it is not suppressed.
