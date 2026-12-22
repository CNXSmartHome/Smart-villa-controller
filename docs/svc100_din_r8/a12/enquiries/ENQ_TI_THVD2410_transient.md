# DRAFT — technical enquiry to Texas Instruments (NOT SENT; needs PO approval before any external contact)

**Subject:** THVD2410 bus-pin transient capability above the ±70 V absolute maximum

**Product context:** RS-485 node (THVD2410DR, 3.3 V supply, 9.6–115.2 kbaud) with external protection on each bus line, in this order: Bourns TBU-CA065-200-WH series protector (Itrigger 200–400 mA, tblock ≈ 1 µs), then a Bourns TISP4070H3BJ thyristor to GND (VDRM 58 V, V(BO) ≤ 70 V at 750 V/ms, impulse V(BO) ≤ 78 V at ≤ 1000 V/µs).

**Questions**
1. The bus pins (A, B) are rated ±70 V absolute maximum relative to GND. Is there any transient or pulse rating above ±70 V for durations ≤ 1 µs and ≤ 10 µs, at currents ≤ 0.4 A (limited by the series TBU)?
2. If there is none, does TI recommend a specific secondary protector or clamp level for a 57 V DC fault requirement? Our design target is that a 57 V DC miswire on A/B causes no damage.
3. What is the differential (A–B) transient limit when both lines are clamped to GND by separate protectors (worst case ≈ V(BO) + VT ≈ 81 V)?
4. What are the bus-pin behaviour and leakage with VCC = 0 V (unpowered node) at 57 V DC on A/B through the TBU?
5. What is the guaranteed driver short-circuit current (IOS) over temperature? It is needed to rule out nuisance trips of a 200 mA-min TBU.

**What we can provide:** schematic excerpt and model results (calc/v7_dynamic_a12.out). No customer or confidential data.
