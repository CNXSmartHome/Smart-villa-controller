# Standard safety register — SP-06b (existing gap, disposition required before schematic freeze)

| ID | Item | Applies to | Description | Status |
|---|---|---|---|---|
| SP-06b | Negative ground offset PCB A ↔ PCB B | **Standard (two-board) and Lite** | U8 TPS3700 INB− is the over-voltage comparator: GND_OK detects only a positive offset (PCB B ground > +0.396…0.404 V vs PCB A). A negative offset is not detected, and below −0.3 V GSENSE drives INB− beyond its absolute maximum (current limited by R30 1 k). | **OPEN — existing gap.** Candidate fix studied in `rd_lite_500/R8_ECO_GSENSE_NEG.md` (comparator A + input clamp). Standard baseline not modified in this work; reviewer disposition needed before Standard schematic freeze. |
| SP-06c | U8 common cause | Standard and Lite | U8 dead or VDD lost → open-drain outputs not driven → R31 holds GND_OK HIGH (not safe-side); PG_3V3 still gates PWR_OK only for the 3V3-loss case | OPEN — to disposition with SP-06b |
