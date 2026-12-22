# RD-A11-03 — split +3V3 and OVP response (baseline 031c134)

Status: **OPEN — study only.** No change to the baseline schematic. Evidence: `calc/power_a11.py` → `.out`. No PASS is claimed.

## Findings
1. **Split rail is feasible**, with the hardware interlock kept on 3V3_PERIPH: SFL, KA, seen-latches, PWR_OK, CPU_PRESENT, TCA9555 and the THVD2410s. The ESP32 and USB ESD part go on 3V3_MCU (U2 TPS7B8633QKVURQ1 kept).
   - Losing 3V3_PERIPH removes EN_A/EN_B, so the system still fails safe.
   - PWR_OK must see both rails. Proposal: two open-drain TLV803S wired-AND onto PG_3V3, which keeps U11 unchanged [VERIFY output type].
2. **27 cross-rail nets** are listed from the CPU netlist: UART/DE ×3, I²C, IOX_INT_N, OUT1–6_CMD, KA_ARM/KILL_N, FLT_REL, OUT_FAULT_N, IR, WATER, V24_SENSE.
   - When PERIPH is up and MCU is down, LVC/TCA9555/THVD outputs back-feed 3V3_MCU through the ESP32 ESD diodes. This needs series resistors or proven sequencing; both power-up orders must be designed for.
   - TCA9555 and THVD2410 inputs with VCC = 0 must be checked in the datasheets [VERIFY].
3. **Regulators:**
   - TPS7B8633QDDARQ1 (C2871868) and TLS850B0TEV33 (C3750823) are **not in the JLC DB** → consignment or a different source.
   - LT3086 is in the DB only as C670380 EFE TSSOP-16 (26 pcs) and DDPAK (10–13 pcs). C670386 is not listed.
   - MST541AKP is a cost-down candidate only.
4. **Buck:** the split does not change the buck input current. Margin is the same as A10.
5. **OVP (C8 2.2 µF kept, TLV431 + Q2/R11 clamp, TPS3700 latch + Q3 crowbar + BUCK_EN low):**
   - The time-step model gives a V3 peak of **3.55–3.86 V**.
   - With clamp response ≤ 1 µs and Rsh ≥ 0.5 Ω the peak is < 3.6 V. With **td_clamp 10 µs, every case exceeds 3.6 V**, and Rsh 0.05 Ω exceeds it even at 1 µs.
   - → **Clamp response time is the critical parameter**, more than C9 within its 100–120 µF window. A guaranteed TLV431 + 10 k gate response is not in the data [VERIFY]. The SMBJ3V3 crowbar TVS is not modelled.
   - Not closed. Next step: TI dynamic data, or a bench proof after energizing approval.
6. **The split weakens the 5× rule on the peripheral rail** (C3 ≈ 10–14 µF). That rail needs a separate OVP chain, or a proof that its LDO cannot fail short. The cost of the split is a second LDO **plus** a second OVP.

## Open for the reviewer
- Accept the split with a second OVP chain on the peripheral rail, or keep a single rail plus an improved clamp (faster gate drive: smaller R10 or a comparator driver)?
- Clamp response target: ≤ 1 µs needs data or a test. The TPS3760 / TPS26624 front-end (C1879891, TI, 60 V eFuse, 122 pcs) is a candidate for limiting at the LDO input instead.
- Firmware is not part of any protection in this study.
