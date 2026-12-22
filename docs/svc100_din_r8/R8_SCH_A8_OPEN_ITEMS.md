# R8-SCH-C6-A8 — open items

Gates unchanged: Schematic Freeze, production layout release, PCB fabrication, energizing, fault injection, 230 VAC and production tag are all **NO-GO**.
Owner: H = Claude hardware, PO = product owner, R = independent reviewer, FW = Codex.

| ID | Item | Status after A8 | Owner | What closes it |
|---|---|---|---|---|
| OI-A8-01 | Driver filter bench verification (B-16) | CAD analysis done, ≥ 3.1× at worst corner | H / PO bench | B-16 low-voltage bench run, when authorized |
| OI-A8-02 | TPS4H160 VIL 0.8 V and internal pull-down range taken from TPS2H160 table | [VERIFY] | H | read the TPS4H160 EC table |
| OI-A8-03 | 74LVC08A VCC/GND ±100 mA rating used for the 220 Ω choice | [VERIFY] | H | TI SCAS283 abs-max table |
| OI-A8-04 | Seen-latch common cause (Q and Q̄ from one 1G74); no SEEN read-back | residual stated | R | decide: TCA P14 read-back of ARM_SEEN_A, or accept for EVT |
| OI-A8-05 | eFuse post-fast-trip behaviour in CB mode; all timing typical-only | open | H | full TPS2660x §8 read; B-test with each R_MODE option |
| OI-A8-06 | Latch-off mode recovery needs a 24 V power cycle (RB_SHDN only a test point) | design consequence | R / PO | accept, or route SHDN to a firmware-controlled path (needs focused review) |
| OI-A8-07 | LDO budget ~500 mA peak vs 540 mA min current limit | marginal | H / B-test | measure ESP32 burst + logic current; consider TPS7B86 → higher-current LDO if margin < 20 % |
| OI-A8-08 | Buck at 5 V: L/COUT, FB 68k/13k tolerance | [VERIFY] | H | LMR51610 datasheet table for 5 V out |
| OI-A8-09 | Clamp pulse SOA (AO3401A, 1 Ω 1206) vs buck current limit | [VERIFY] | H | datasheet SOA + LMR51610 peak limit |
| OI-A8-10 | Charge-sharing rule with real C (X7R DC bias, polymer MPN) | [VERIFY] | H | choose MPNs; recompute |
| OI-A8-11 | +5V_LATCH zener short disables OV latch (clamp still works) | common cause stated | R | accept or add a second supply path |
| OI-A8-12 | **ECO-3R new finding:** field 24 V on DI/water/IR pushes ≈ 35 mA into +3V3; phantom power when unpowered, nuisance OV latch when powered with low load | open | R | choose option (a) local clamp / (b) 47 kΩ series / (c) minimum load, then focused review |
| OI-A8-13 | Bias-ON + 24 V miswire overstresses 560 Ω 0805 (ECO-9R) | open | R / H | power-rated bias parts or a protected bias path |
| OI-A8-14 | Series protection V-7 (TBU/PTC) still TBD; THVD2410 ±70 V figure | [VERIFY] | H | part selection + datasheet |
| OI-A8-15 | PT-07 external backfeed through TPS4H160 body diode; RAIL_OK reads backfed node | not isolated by PCB; installation rule needed | R / PO | production-phase measure; installation spec "one 24 V source per controller" |
| OI-A8-16 | ECO-7 repetitive slow-ramp SOA of DMPH6050 | [VERIFY / B-test] | H | repetitive SOA data or bench |
| OI-A8-17 | KEFA STEP / housing STEP not available → no mechanical fit claim | waiting | PO | PO downloads and supplies STEP files (no passwords requested) |
| OI-A8-18 | KEFA 3.81 rear-row offset 1.15 vs 1.20 in the drawing | [VERIFY] | H / PO | KEFA confirmation |
| OI-A8-19 | KEFA KF2EDGRH ↔ KF2EDGKC mating compatibility and current derating vs temperature; certificate copy | [VERIFY] | PO / H | KEFA certificate and derating curve |
| OI-A8-20 | KEFA 5.08 board-side stock 54–97 pcs; TPS7B8633QKVURQ1 stock 30 (JLC DB) | supply risk for >5 units | PO | quotes / alternates |
| OI-A8-21 | PCB B depth ≤ 35.7 mm (62 % of A7 area) — density risk | open | H | KiCad placement pass with real courtyards |
| OI-A8-27 | B2B-1: socket C49569848 + header C2883970, board gap 11.0 mm — mating length/seating from drawings, socket stock 17 pcs (second source), 11.0 mm standoffs, C1 10×10 moved out of the PCB B band | decided by PO; data [VERIFY] | H / PO | read both drawings; confirm second source; layout keeps the height rule |
| OI-A8-22 | KiCad .kicad_pcb preliminary placement | **done (preliminary)**: 355/59 parts placed, 0 courtyard overlaps, pad-net parity 0 (`a8/R8_A8_PCB_PLACEMENT.md`) | H | manual refinement before routing |
| OI-A8-23 | HTSSOP-28 / HTSSOP-16 exposed pad mismatch vs TI drawings | open | H | CNX footprints from full TI land patterns |
| OI-A8-24 | 9 BOM line items without MPN (precision dividers, 220 Ω, 13 k, 1 Ω, 2.2 µF, polymer 220 µF, V-7 series parts); B2B pair now assigned | open | H | assign MPN/LCSC |
| OI-A8-25 | Cost figures mostly [ESTIMATE]; @1000 = @500 × 0.93 | open | PO | live quotes (JLC BOM upload needs PO approval) |
| OI-A8-26 | Firmware proposals FW-A8-1..4 | handed over | FW / R | Codex review |
| OI-A8-28 | Own 3D-printed DIN 43880 6M enclosure (PO decision 2026-12-22): terminal openings, cover openings for buttons/DIP/USB/LEDs, standoffs, DIN clip | open | H | draw after placement refinement |
| OI-A8-29 | Flame-retardant, heat-resistant filament (no PLA) with rating evidence, Thai/China source | open | H / PO | material choice + safety review |
| OI-A8-30 | Sourcing BOM v1: second source for critical parts, Thai distributor check | in progress | H | `R8_A8_SOURCING_BOM.csv` |
| OI-A8-31 | PCB A needs double-sided SMT (267 bottom parts) — assembly cost and a second reflow | open | H / PO | JLC double-side quote; or move parts after refinement |
| OI-A8-32 | Board design rules must be set from the fab's documented capability (VSSOP 0.15 mm pad gap, ESP32 EP via drill, USB4105 hole clearance) — not changed in A8 | open | H | JLC capability sheet → rules → DRC again |
| OI-A8-33 | MCP sync put wrong nets on 169 pads; fixed from the native netlist; parity check must run after every sync | process rule | H | keep `a8_pcb_net_parity.py` in the flow |
| OI-A8-34 | B2B pins 69–72 near the ESP32 antenna end — RF review in layout | open | H | layout check |
