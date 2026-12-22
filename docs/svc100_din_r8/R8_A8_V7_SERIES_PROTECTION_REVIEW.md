# R8 A8 — V-7 RS-485 port protection: focused investigation, rev 2

Status: **OPEN. Neither option is qualified.**

| | |
|---|---|
| Disposition | Reviewer on d72a7be: Option B is the primary investigation and Option A the fallback |
| Calculation | `calc/v7_fault_matrix_a8.py` → `calc/v7_fault_matrix_a8.out`. Steady state, rated values, no bench data |
| Scope | One port. RB, FA and FB are identical. **RB currently has no series element** |
| Changes in this round | None to schematic, PCB, R7I or firmware |

## 1. Inputs and evidence

| Item | Value used | Source / status |
|---|---|---|
| Option B PTC | 60 V, Ihold 50 mA, Itrip 150 mA, R 1.6–15 Ω (R1max up to 50 Ω), 1206 (fits the existing F3/F4 Fuse_1206 pads) | JLC DB: C20797 SMD1206P005TF (146,236 in stock), C181348 FSMD005-1206-R, C194141 0ZCJ0005FF2E. Time-to-trip curve **[VERIFY]** |
| Option B PTC, 100 mA class | 60 V, Ihold 100 mA, Itrip 300 mA | Part not yet identified **[OPEN]** |
| PTCs already in A8 | 1206L010/48NRT, 1206L020/48NR are **48 V parts** | Cannot be reused for 57 V faults |
| Option A TBU | TBU-CA065-200: Itrigger 200 / 300 / 400 mA (min/typ/max), Vreset 12–20 V, blocking in about 1 µs | Bourns datasheet. Rdevice for the -200 grade **[VERIFY]**. LCSC C913221 / C720642, **not in the JLC assembly DB** (consigned only) |
| TVS | SMAJ30CA: VRWM 30 V, VBR max 36.8 V, VC 48.4 V @ 8.3 A, 400 W 10/1000 µs | JLC C110043 |
| THVD2410 | bus pins ±70 V abs max; receivers fail-safe | TI SLLSF20B |
| DIP | DSIC04TSGET: 24 V / 25 mA. DSIC-4P-TP: 50 V / 100 mA | Listings |

## 2. Results (all 16 DIP states × 7 miswire sources × 4 series options)

| Source | No series element (RB today) | PTC 50 mA | PTC 100 mA | TBU 200 mA |
|---|---|---|---|---|
| 24 V A-GND | 11/16 states overload an 0805 | 11/16 | 11/16 | 11/16 |
| 24 V A-B | 14/16 | 6/16 | 12/16 | 14/16 |
| 48 V PoE A-GND or A-B | 11–14/16 | 0/16 | 0/16 | 0/16 |
| Reverse 24 V (A or B = −24 V) | 11/16 | 11/16 | 11/16 | 11/16 |

"x/16" counts the DIP states in which a bias or termination 0805 resistor exceeds 0.125 W **while the series element does not trip**. Every such state is a sub-trip fault. In the 48 V rows the TVS conducts, so the series element is assumed to trip, but see §2.2.

### 2.1 Sub-trip faults are the main finding
- Bias A ON at 24 V gives 46 mA. Bias B ON gives 51 mA. TERM120 at 24 V A-B gives 240 mA.
- At 24 V all of these sit **below or inside** the trip window of every candidate: PTC 50 mA (150 mA trip), PTC 100 mA, and TBU 200 mA (400 mA max).
- **No series element alone can protect the DIP-selected networks.**
- A PTC with a hold current low enough to protect them (about 15 mA, the 0805 limit for 560R) would trip on normal bus traffic. A transmitting node drives 28–61 mA into 54 Ω.

### 2.2 TVS coordination at 57 V
- Before a PTC trips, the TVS carries (57 − 36.8 V)/R_PTC. That is about 5.6 A with the 50 mA PTC and about 13 A with the 100 mA PTC. Over a time-to-trip of about 10–20 ms **[VERIFY]**, this is 2–10 J. The SMAJ30CA rating is about 0.4 J at 1 ms.
- **The PTC option overloads the TVS unless the source impedance limits the current.**
- The TBU blocks in about 1 µs, so the TVS energy is negligible.

### 2.3 DIP contact rating
- DSIC04TSGET is exceeded in every miswire case.
- DSIC-4P-TP (50 V / 100 mA) is exceeded at 24 V A-B (240 mA) and in both 57 V cases.
- **A 50 V DIP switch does not cover 57 V faults.**

### 2.4 Signal integrity and recovery
- Received |Vod| with the minimum driver (1.5 V into 54 Ω) and two nodes:
  - PTC cold: about 1.18 V.
  - PTC after a trip at R1max 50 Ω: about 0.32 V. This is marginal against the ±0.2 V threshold, and it can last up to about 1 h after a fault.
  - TBU: about 0.79 V.
- Recovery:
  - A PTC resets after the fault is removed and the part cools, but its resistance drifts upward.
  - A TBU stays blocked while the line voltage is above Vreset, then auto-resets with no drift.
- Pulse power of the 0805 resistors in surge (IEC 61000-4-5 via the TVS) needs the vendor pulse-load curve **[OPEN]**.

## 3. Directions for the next focused review (none selected, none qualified)
1. **Make the networks fault-tolerant by themselves.** Neither series option can do it (§2.1). Candidates:
   - (a) AC termination: 120R + series C, so a DC miswire draws no DC current through the termination.
   - (b) Bias by default DNP or OFF. THVD2410 is fail-safe, so bias may be unnecessary. This is a PO/system decision; Codex owns the firmware idle state.
   - (c) If bias stays, each bias leg gets its own limiter, or resistors rated for the full fault power, or a fusible flame-proof part whose failure mode is open.
2. **Series element on all three buses, RB included** (ECO).
   - Option B needs a TVS rated for the PTC let-through, or a source-impedance argument.
   - Option A solves TVS coordination but must be consigned (not in the JLC DB). Its ~5–12 Ω adds to the bus.
3. **DIP switch** rated ≥ 60 V and ≥ the worst closed-contact current after item 1. Otherwise the switch must not carry the fault path.
4. **Bench evidence:** B-9 (miswire matrix: 28.8 V, 57 V, reverse), B-10 (surge), recovery and SI after a trip. These run only after energizing is approved, which is still NO-GO.

## 4. BOM effect
- F3/F4/F6/F7 stay **TBD**.
- The cpu R14–R25 network stays **UNASSIGNED**.
- Unresolved FIT refs: SVC-100 = 11, SVC-200 = 17. These are listed in `test_bom_integrity.py` OPEN_REFS.
- The cost range is unchanged ($0.3–$6.6 per unit) and excludes the network changes from item 1.
