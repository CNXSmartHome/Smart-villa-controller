# RD-A10-02 — V-7 protection rev 4: TBU primary (EVT), PTC future cost-down

Baseline 1728d87. Status: **OPEN — candidate only**. Nothing qualified, no PASS. Evidence: `calc/v7_tbu_a10.py` → `.out`; candidate schematic `hardware/kicad/r8_claude/candidates/a10_v7/svc_v7_candidate.kicad_sch` (separate from baseline). The A9 candidate is kept for comparison.

## Exact part
**TBU-CA065-200-WH, Bourns**
- JLC **C913221**: Extended, stock 2,089, in the JLC assembly DB. This corrects the A8/A9 note "consign only".
- Itrigger min/typ/max **200 / 300 / 400 mA**; Rdevice ≤ 9.8 Ω; blocking ≤ 1 µs; Vimp 650 V; Vrms 300 V; Vreset 16 V typ.
- DFN 6.5 × 4 mm. KiCad stock footprint `Fuse:Fuse_Bourns_TBU-CA` (courtyard 7 × 4.5 mm, 3 pads; the centre pad is not connected in the candidate) [VERIFY against the Bourns land pattern].

## Key findings
1. **The TVS must change when the TBU is primary.** The TBU is guaranteed to trip only at ≥ 400 mA (max trigger), not 200 mA (A9 assumed min).
   - With SMAJ30CA, a 57 V source above about 40 Ω drives the TVS below the guaranteed trip. The TVS then carries up to about 12 W steady → overload.
   - A TVS with VBR min > 57 V removes the case: **SMAJ54CA** (VBR 60.0–66.3 V) does not conduct at 57 V DC and clamps at about 68 V at 0.4 A. That leaves a **1.9 V** margin to the THVD2410 ±70 V abs max — thin, and it needs the Bourns overshoot data [VERIFY].
   - SMAJ51CA straddles 57 V and SMAJ58CA can exceed 70 V; both are rejected.
2. **AC termination pulse at fault onset** (two TBUs in path):
   - 28.8 V: 206 mA (may trip).
   - 57 V: 408 mA (trips).
   - Pre-charged capacitor, step to 114 V: 817 mA, trips.
   - Energy in the 120R is ≤ 0.56 mJ, but peak power is up to 80 W for about 14 µs. The candidate therefore uses an **anti-surge (pulse-proof) resistor** class [VERIFY part + pulse curve]. The capacitor sees ≤ 57 V DC (100 V X7R).
3. **Reset behaviour:** a tripped TBU stays blocked while the line is above Vreset (16 V typ). A persistent 24 V/48 V miswire leaves that bus port offline but safe; removing the fault resets it. Normal bus levels stay below Vreset, so there are no nuisance trips (driver 28–61 mA ≪ 200 mA).
4. **SI:** 4 × 9.8 Ω in the loop gives |Vod| about 0.87 V vs a 200 mV threshold.
5. **Powered / unpowered:**
   - THVD2410 is ±70 V in all modes.
   - Bias DNP gives no back-feed.
   - The TBU and TVS are passive and work unpowered.
6. **Common mode / differential:**
   - CM (both legs to the same source) = two independent per-leg cases above.
   - DM with B grounded = the A-leg case.
   - Each TBU limits its own leg.
7. **Repeated faults:** the TBU has no PTC-style R drift. TVS repeated-pulse and thermal-cycle ratings need the maker sheet [VERIFY].

## RoomBus policy (reviewer decision, recorded)
- Bias DNP by default. **Every CNX RoomBus node must have an RS-485 receiver with open/short/idle failsafe** (THVD2410 class). This is a system requirement for the RoomBus spec/Codex; firmware is not changed here.
- External Modbus devices that need bias get a separately protected bias circuit, not on this board.
- AC termination value (100 nF) must be checked on real cable at 9,600–115,200 baud before it is fixed [OPEN].

## Surge (reviewer engineering targets, no compliance claim)
- Room buses: ±0.5 kV DM / ±1 kV CM. DM is inside the TBU's 650 V Vimp. **CM 1 kV exceeds 650 V** → a line-side primary protector (GDT or high-energy TVS/MOV to GND/shield) is required. Selection, coordination and the lab test are OPEN.
- Building bus ±1/±2 kV: isolated gateway + upstream SPD, not on this PCB.

## Cost
TBU at about €0.9–1/pc (octopart range) × 4 legs (SVC-100) / 6 legs (SVC-200), plus the TVS change. Accepted for EVT by the reviewer; PTC stays the future cost-down path.

## Open for EVT
- TVS final choice (SMAJ54CA margin)
- Anti-surge resistor part
- DIP peak rating
- Primary CM protector
- Footprint check vs the Bourns drawing
- Bench verification after energizing approval
