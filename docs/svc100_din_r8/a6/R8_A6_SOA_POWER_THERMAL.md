# R8 A6 — SOA, power and thermal update

**ECO-7 (provisional).** The rail-before-driver sequencing (EN_A, EN_B) is kept.

The A5 calculation `calc/eco7_soa_a5_out.txt` still holds:
- capacitive inrush only, 9.2–14.6 W for 0.23–0.35 ms;
- allowable envelope 19.7 W (1 ms line, derated for Tj, −30 % for curve-reading error).

The D-05 seen-latches added in A6 do not change the ramp.

**Repeated pulses — new A6 interaction.** Every disarm now clears the SFL, so every re-enable is a complete arm sequence with one rail ramp. FW-A5-5 (≥ 1 s between arm attempts) bounds the average to < 5 mW per rail switch. The hardware does not enforce this limit; the residual is listed.

**Shutdown latency.** Second-channel disconnect ≤ about 50 ms (unchanged). In A6 a rail or KA loss also clears the SFL within µs.

**Power-budget changes from A5 to A6 (3V3 rail, maximum):**

| Item | Current | Power |
|---|---|---|
| TPS3700 | ≤ 13 µA **[VERIFY]** | negligible |
| 3 × 74LVC1G74 + 2 × 74LVC2G14 + 3 × 74LVC1G32 + 2 × 74LVC1G11 | static ≤ 10 µA each | negligible |
| Pull-ups: GND_OK 10k, DROPN_B 10k, GSENSE 1M | ≤ 0.66 mA worst case | 2.2 mW |
| **Total change** | | **< 3 mW** |

Housing temperature rise stays at +7 to +18 K (A4 estimate). If ECO-5R option B is adopted later, the LDO adds 0.5 W at 0.3 A, which raises the housing by about +2 K.

**T6 terminals.** Contact resistance is not specified in the extracted data **[VERIFY]**. With J_PWR at 4.5 A and a typical PCB terminal contact of a few mΩ, dissipation is < 0.1 W per position. Negligible.

**eFuse sustained short** (`R8_SCH_A6_SAFETY_ANALYSIS.md` §5): energy cannot be bounded with the present MODE setting (TSD is a typical value only). A proposal to switch to circuit-breaker mode (≤ 0.25 J per event, ≤ 0.46 W average) is open for review.
