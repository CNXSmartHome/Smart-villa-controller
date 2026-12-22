# R8 A8 — V-7 RS-485 series protection: focused engineering review (RD-A8-BOM-REVIEW)

Status: **OPEN — proposal for review. V-7 is not closed by this document.**
Baseline: 688dd6d (A8 netlists, KiCad 10). Date: 2026-12-22. Author: Claude (hardware). Reviewer: Independent Reviewer.
No schematic, PCB, R7I or firmware file is changed by this review.
This review uses arithmetic on rated values and vendor listings only. It has no bench data, and an AI or CAD check is not an independent safety approval.

## 1. What the A8 netlist contains

The topology was taken from `reports/a8/a8_svc_pwr_net.xml`.

| Bus | Terminal | Series element (PCB A) | Clamp (PCB A) | Variant |
|---|---|---|---|---|
| RB (RoomBus) | J5 | **none** | D28/D29 SMAJ30CA | both |
| FA (Field A) | J6 | F3/F4 "TBD (V-7)" on Fuse_1206 | D30/D31 SMAJ30CA | both |
| FB (Field B) | J7 | F6/F7 "TBD (V-7)" on Fuse_1206 | D33/D34 SMAJ30CA | SVC-200 only |

On PCB B, each bus also has a DIP4 switch (TERM120 / TERM600 / BIAS_A / BIAS_B), 120R, 604R and 2× 560R (0805), and a THVD2410 transceiver.

**New finding:** RB has no series element at all. A V-7 solution must cover RB, FA and FB.

## 2. Sustained miswire screening (`calc/rs485_miswire_a8.py` → `.out`)

Two miswire cases were screened, with the series element treated as a short:

- 24 V SELV, up to 28.8 V;
- 48 V passive PoE, up to 57 V.

Results:

- **Any DIP position ON at 24 V:** the 0805 resistors run 9× to 55× over their 0.125 W rating. The DIP switch exceeds its rating (DSIC04TSGET class, 24 V / 25 mA).
- **BIAS_A ON:** about 46 mA flows into +3V3. The LDO cannot sink it, so +3V3 rises and the A8 OVP latch and crowbar trip. The end state is safe, but the controller drops off.
- **All DIP positions OFF at 24 V:**
  - THVD2410 is inside its ±70 V bus abs max (TI SLLSF20B).
  - The SMAJ30CA stays below its 33.3 V VBR minimum.
  - Nothing is stressed.
- **All DIP positions OFF at 48 V:**
  - The SMAJ30CA conducts.
  - Current is limited only by the series element.
  - On RB there is no series element, so the TVS is the only load on the miswire source.

THVD2410 receivers are fail-safe for open, short and idle bus (TI SLLSF20B §8.3.5). Bias is therefore optional for the transceiver itself. Whether it can be dropped also depends on the other devices on the bus, so this is a system decision.

## 3. Options (all Candidate — none selected)

| Option | Per leg | Stock / price evidence (2026-12-22) | Covers 24 V DIP-ON | Covers 48 V | Cost per unit (@100): SVC-100 = 4 legs (RB+FA), SVC-200 = 6 legs |
|---|---|---|---|---|---|
| **A. TBU + inner SMAJ30CA** | Bourns TBU-CA065-200-WH | LCSC C913221, about 5.2k in stock. TBU-CA085-300-WH C720642: 3,360 in stock, $1.26 @10 | Yes (blocks above trip) **[VERIFY trip min/max vs bus current]** | Yes **[VERIFY Vimp, V_reset]** | ≈ $4.4 / $6.6 **[ESTIMATE]** |
| **B. ≥ 60 V-rated PTC + DIP rated ≥ 50 V + bias default OFF** | e.g. 1206 PTC, hold ≈ 50 mA, Vmax ≥ 60 V **[VERIFY part exists at 60 V]** | Not yet sourced | Partly. A PTC trips in seconds, so resistor and DIP survival needs time–current data | Yes, if Vmax ≥ 57 V | ≈ $0.3 / $0.5 **[ESTIMATE]** |
| **C. Rating upsizing only** (TERM/BIAS resistors → 2512 1 W, DIP 50 V) | — | DIP alternative: BXCONN DSIC-4P-TP, 50 V / 100 mA, C54582439 | No. 120R at 24 V needs 6.9 W | No | low |

Recommendation for review: **Option B as the primary candidate, with Option A as the fallback** if a ≥ 60 V PTC with usable time–current data cannot be verified.

Both options need:

1. A series element on **RB** as well as on FA/FB. This is an ECO on the PCB A schematic.
2. BIAS default OFF on every bus. This is a PO/system decision; firmware idle handling goes to Codex.
3. A DIP switch rated ≥ 50 V on all three buses.
4. Bench tests B-9 and B-10 after energizing is approved. They are not authorised today.

## 4. Effect on the BOM

- The 120R, 604R and 560R networks stay **UNASSIGNED** in `R8_SCH_A8_BOM.csv`. `test_bom_integrity.py` fails if they are assigned.
- F3/F4/F6/F7 stay "TBD (V-7)".
- No cost is booked for V-7 in the A8 cost table. Its range ($0.3–$6.6 per unit) appears as a separate line in `R8_COST_OPTIMIZATION.md`.

## 5. Gates
V-7 stays OPEN. Schematic Freeze, PCB fabrication, energizing and 230 VAC all remain **NO-GO**.
