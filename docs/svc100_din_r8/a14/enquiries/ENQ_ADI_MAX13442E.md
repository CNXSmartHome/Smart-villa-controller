# DRAFT — technical enquiry to Analog Devices (NOT SENT; PO approved sending, channel to be confirmed)

**Subject:** MAX13442E bus-pin transient tolerance with an external thyristor protector

We are evaluating MAX13442EASA+ for an RS-485 node (5 V supply, 115.2 kbaud) that must survive a continuous 57 V DC miswire on A/B and IEC 61000-4-5 surges (±0.5 kV line-to-line, ±1 kV line-to-ground, 1.2/50 µs through 42 Ω).

Questions
1. Is there a pulse or transient rating for A/B above ±80 V (for example for ≤ 1 µs and ≤ 10 µs)? If not, what overshoot above 80 V is acceptable?
2. With a thyristor protector to ground on each line (breakover ≤ 78 V, holding current ≥ 150 mA) and a 22 Ω series resistor between the protector and the pin, do you see any concern for the device?
3. Is there an ADI recommended surge network for MAX13442E that keeps the 57 V DC case passive (no part conducting continuously)?
4. Is the ±80 V rating valid at the full −40 °C to +125 °C range and for a continuous (hours) 57 V DC fault while the driver is enabled and transmitting?
5. Lead time and expected availability of MAX13442EASA+ for about 500–1,000 units per year.

No schematics or customer data attached.
