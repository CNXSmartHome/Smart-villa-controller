# Netlist diff svc100_din_r1_2.net -> svc100_din_r1_3.net

Components: 220 -> 235

## Removed parts
- C14 2.2uF (C_0603_1608Metric)
- D38 BAT54S (SOT-23)

## Added parts
- C17 100nF (C_0603_1608Metric)
- D61 BAT54WS (D_SOD-323)
- D62 BAT54WS (D_SOD-323)
- D63 BAT54WS (D_SOD-323)
- D64 BAT54WS (D_SOD-323)
- D65 BAT54WS (D_SOD-323)
- R102 22k (R_0603_1608Metric)
- R103 2.2k 1% 1W (R_2512_6332Metric)
- R114 2.2k 1% 1W (R_2512_6332Metric)
- R16 100k 1% (R_0603_1608Metric)
- R72 22k (R_0603_1608Metric)
- R73 2.2k 1% 1W (R_2512_6332Metric)
- R82 22k (R_0603_1608Metric)
- R83 2.2k 1% 1W (R_2512_6332Metric)
- R92 22k (R_0603_1608Metric)
- R93 2.2k 1% 1W (R_2512_6332Metric)
- U16 SN74LVC1G123DCTR (SSOP-8_2.95x2.8mm_P0.65mm)

## Changed value / footprint
- L1: 3.3uH 2.2A INTERIM / L_Vishay_IFSC-1515AH_4x4x1.8mm -> 4.7uH XAL4030 / L_Coilcraft_XAL4030-XXX
- R101: 22k / R_0603_1608Metric -> 47k / R_0603_1608Metric
- R111: 2.2k 1% 1W / R_2512_6332Metric -> 680R / R_0603_1608Metric
- R123: 10k / R_0603_1608Metric -> 4.7k / R_0603_1608Metric
- R71: 22k / R_0603_1608Metric -> 47k / R_0603_1608Metric
- R81: 22k / R_0603_1608Metric -> 47k / R_0603_1608Metric
- R91: 22k / R_0603_1608Metric -> 47k / R_0603_1608Metric
- TP30: ARM_DC / TestPoint_Pad_D1.5mm -> ARM_Q / TestPoint_Pad_D1.5mm

## Pin moved to another net (parts present in both)
- C13.1: ARM_C -> ARM_RC
- C13.2: ARM_X -> ARM_CX
- F5.1: +5V -> +5V_PSU
- Q10.1: ARM_DC -> ARM_Q
- R113.2: PLS_T -> PLS_C
- R123.1: +3V3 -> ETH_RST
- R123.2: ETH_RST -> GND
- R7.2: ARM_C -> ARM_B
- R9.1: ARM_DC -> ARM_Q
- TP30.1: ARM_DC -> ARM_Q
- U11.2: DI1_T -> DI1_C
- U12.2: DI2_T -> DI2_C
- U13.2: DI3_T -> DI3_C
- U14.2: DI4_T -> DI4_C
- U15.2: PLS_T -> PLS_C

## Nets removed: ARM_C, ARM_DC, ARM_X
## Nets added: ARM_B, ARM_CX, ARM_Q, ARM_RC, DI1_C, DI2_C, DI3_C, DI4_C, PLS_C
