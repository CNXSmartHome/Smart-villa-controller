# SVC-100 DIN R1.3 - PINOUT-AUDIT

สร้างโดย `pinout_audit.py` จาก netlist ที่ KiCad 10 export และ pad จากไฟล์ `.kicad_mod` ที่ติดตั้งในเครื่อง

**ระดับหลักฐาน**
- **A** เทียบกับภาพ drawing/schematic ของผู้ผลิตโดยตรง หรือ 3D model ที่ใช้จริง
- **B** เทียบกับตารางขาใน datasheet (ข้อความ)
- **C** มีเพียง library หรือความรู้ทั่วไป **ยังไม่ถือว่าผ่าน ต้องให้คนเปิด datasheet ตรวจก่อน layout**

## สรุป

| Ref | Part | ขาที่ netlist ตรง | Footprint | หลักฐาน | แหล่ง | หมายเหตุ |
|---|---|---|---|---|---|---|
| PS1 | IRM-10-5 | 4/4 | Converter_ACDC_MeanWell_IRM-10-xx_THT | A | Mean Well IRM-10-SPEC 2025-08-08 p.3 "BOTTOM VIEW", mirrored to top view | ระยะขา 38.5 / 10.75 / 8.0 mm ตรงกับ pad |
| K1 | G5NB-1A4-EL-HA DC5 | 4/4 | Relay_SPST_Omron_G5NB | A | Omron G5NB-EL datasheet p.3 (Bottom View) terminals 1,4 coil / 2,3 NO contact | ระยะรู 11.5 / 7.0 / 4.7 mm ตรงกับ pad; เลขขา KiCad A1/A2/13/14 = Omron 1,4/2/3 |
| K2 | G5NB-1A4-EL-HA DC5 | 4/4 | Relay_SPST_Omron_G5NB | A | Omron G5NB-EL datasheet p.3 (Bottom View) terminals 1,4 coil / 2,3 NO contact | ระยะรู 11.5 / 7.0 / 4.7 mm ตรงกับ pad; เลขขา KiCad A1/A2/13/14 = Omron 1,4/2/3 |
| K3 | G5NB-1A4-EL-HA DC5 | 4/4 | Relay_SPST_Omron_G5NB | A | Omron G5NB-EL datasheet p.3 (Bottom View) terminals 1,4 coil / 2,3 NO contact | ระยะรู 11.5 / 7.0 / 4.7 mm ตรงกับ pad; เลขขา KiCad A1/A2/13/14 = Omron 1,4/2/3 |
| K4 | G5NB-1A4-EL-HA DC5 | 4/4 | Relay_SPST_Omron_G5NB | A | Omron G5NB-EL datasheet p.3 (Bottom View) terminals 1,4 coil / 2,3 NO contact | ระยะรู 11.5 / 7.0 / 4.7 mm ตรงกับ pad; เลขขา KiCad A1/A2/13/14 = Omron 1,4/2/3 |
| U1 | AP63203WU-7 | 6/6 | TSOT-23-6 | B | Diodes AP63203 DS41326 pin table; TSOT26 1=FB 2=EN 3=VIN 4=GND 5=SW 6=BST |  |
| U2 | ESP32-WROOM-32UE-N4 | 39/39 | ESP32-WROOM-32UE | B | Espressif ESP32-WROOM-32E/32UE datasheet Table 3 | ขา 17-22, 32 ไม่มีใน symbol เพราะเป็น NC |
| U3 | CH340C | 16/16 | SOIC-16_3.9x9.9mm_P1.27mm | B | WCH CH340 datasheet pin table, column CH340C (SOP-16) | VCC=3.3V จึงต่อ V3 กับ VCC ตาม datasheet |
| U4 | THVD1406D | 8/8 | SOIC-8_3.9x4.9mm_P1.27mm | B | TI THVD1406 SLLSF87A Table 5-1 | RE+SHDN ผูกกันขึ้น HIGH ผ่าน R61 = auto-direction |
| U5 | DS3231MZ | 8/8 | SOIC-8_3.9x4.9mm_P1.27mm | B | Analog Devices DS3231M datasheet, 8-pin SO: 1=32KHZ 2=VCC 3=INT/SQW 4=RST (internal 50k pull-up, no external) 5=GND 6=VBAT 7=SDA 8=SCL; DS3231MZ+ = 8 SO | RTC option |
| U6 | W5500 | 48/48 | LQFP-48_7x7mm_P0.5mm | A | WIZnet W5500 ref. schematic v1.1.0 (RJ45 with transformer) + datasheet v1.0.5 | ขา 7,12,13,46,47 ไม่มีใน symbol เพราะเป็น NC/DNC |
| U11 | LTV-817S-B | 4/4 | SMDIP-4_W9.53mm | B | Lite-On LTV-8X7 Rev.U section 2.3 LTV-817S: 1=Anode 2=Cathode 3=Emitter 4=Collector; footprint SMDIP-4_W9.53mm (R1.3b) covers Lite-On 8.1 pads |  |
| U12 | LTV-817S-B | 4/4 | SMDIP-4_W9.53mm | B | Lite-On LTV-8X7 Rev.U section 2.3 LTV-817S: 1=Anode 2=Cathode 3=Emitter 4=Collector; footprint SMDIP-4_W9.53mm (R1.3b) covers Lite-On 8.1 pads |  |
| U13 | LTV-817S-B | 4/4 | SMDIP-4_W9.53mm | B | Lite-On LTV-8X7 Rev.U section 2.3 LTV-817S: 1=Anode 2=Cathode 3=Emitter 4=Collector; footprint SMDIP-4_W9.53mm (R1.3b) covers Lite-On 8.1 pads |  |
| U14 | LTV-817S-B | 4/4 | SMDIP-4_W9.53mm | B | Lite-On LTV-8X7 Rev.U section 2.3 LTV-817S: 1=Anode 2=Cathode 3=Emitter 4=Collector; footprint SMDIP-4_W9.53mm (R1.3b) covers Lite-On 8.1 pads |  |
| U7 | TLV803S 2.93V | 3/3 | SOT-23 | B | TI TLV803 datasheet (SOT-23 DBZ: 1=GND 2=RESET open-drain 3=VDD), read 2026-12-15 | TLV803E มีหลาย pinout ห้ามแทนโดยไม่ตรวจ |
| U9 | TLV803M 4.38V | 3/3 | SOT-23 | B | TI TLV803 datasheet, same as U7; VIT 4.28/4.38/4.48V |  |
| U8 | TPS2553DBVR | 6/6 | SOT-23-6 | B | TI TPS2553 DBV pin functions |  |
| J1 | OUT4 3 2 1 COM - N - L | 9/9 | TerminalBlock_Phoenix_MKDS-1,5-9-5.08_1x09_P5.08mm_Horizontal | A | Phoenix MKDS 1,5 + KiCad 3D model; เข้าสายด้านบน = หมุน 180 องศา | R1 เดิมต่อ pad 1 = L ทำให้สลับกับตัวอักษรบนเคส แก้แล้ว |
| J2 | A B GND | 3/3 | TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal | A | Phoenix PT 1,5-3.5-H + 3D model, หมุน 0 องศา |  |
| J3 | DI1-4 PLS GND GND 5V | 8/8 | TerminalBlock_Phoenix_PT-1,5-8-3.5-H_1x08_P3.50mm_Horizontal | A | Phoenix PT 1,5-3.5-H + 3D model, หมุน 0 องศา |  |
| J4 | HR911105A | 13/13 | RJ45_Hanrun_HR911105A_Horizontal | A | HanRun HR911105A Rev A/2 p.1 schematic + p.3 PCB layout |  |
| J5 | USB4105 | 17/17 | USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal | B | GCT USB4105 drawing (4 Oct 2019): A1/A12/B1/B12 GND, A4/A9/B4/B9 VBUS, A5 CC1, B5 CC2, A6/B6 Dp, A7/B7 Dn, A8/B8 SBU, shell GND; KiCad pad spans 3.50/4.80/6.40, pegs 5.78, shell 8.64 match the recommended layout |  |
| J6 | HMI cable | 10/10 | JST_PH_B10B-PH-K_1x10_P2.00mm_Vertical | A | JST PH 1x10, สายต้องเป็น pin 1 ต่อ pin 1 |  |
| J7 | HMI cable | 10/10 | JST_PH_B10B-PH-K_1x10_P2.00mm_Vertical | A | JST PH 1x10 (HMI board) |  |
| Q1 | AO3400A | 3/3 | SOT-23 | B | AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable |  |
| Q2 | AO3400A | 3/3 | SOT-23 | B | AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable |  |
| Q3 | AO3400A | 3/3 | SOT-23 | B | AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable |  |
| Q4 | AO3400A | 3/3 | SOT-23 | B | AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable |  |
| Q7 | AO3400A | 3/3 | SOT-23 | B | AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable |  |
| Q9 | AO3400A | 3/3 | SOT-23 | B | AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable |  |
| Q10 | AO3400A | 3/3 | SOT-23 | B | AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable |  |
| Q8 | AO3401A | 3/3 | SOT-23 | B | AOS AO3401A datasheet p.1 SOT23 top view: pin-1 dot at G, S on same side, D opposite -> 1=G 2=S 3=D (pin numbers not printed; read from the pin-1 mark) |  |
| Q5 | MMBT3904 | 3/3 | SOT-23 | B | Diodes MMBT3904 datasheet (MMBT3904-7-F, marking K1N) top-view pinout: 1=B 2=E 3=C |  |
| Q6 | MMBT3904 | 3/3 | SOT-23 | B | Diodes MMBT3904 datasheet (MMBT3904-7-F, marking K1N) top-view pinout: 1=B 2=E 3=C |  |
| U16 | 74LVC1G123DP | 8/8 | TSSOP-8_3x3mm_P0.65mm | B | Nexperia 74LVC1G123 datasheet, TSSOP8 (DP): 1=A 2=B 3=CLR 4=GND 5=Q 6=CEXT 7=REXT/CEXT 8=VCC; identical to TI DCT/DCU pin table | SOT505-2 land pattern from KiCad TSSOP-8_3x3mm (NXP reflow pattern); Nexperia drawing not re-read |
| D61 | PMEG6010CEJ | 2/2 | D_SOD-323F | B | Nexperia PMEG6010CEJ datasheet: pin 1 = K, pin 2 = A, marking bar = cathode; KiCad D_SOD-323F pad 1 = K |  |
| D62 | PMEG6010CEJ | 2/2 | D_SOD-323F | B | Nexperia PMEG6010CEJ datasheet: pin 1 = K, pin 2 = A, marking bar = cathode; KiCad D_SOD-323F pad 1 = K |  |
| D63 | PMEG6010CEJ | 2/2 | D_SOD-323F | B | Nexperia PMEG6010CEJ datasheet: pin 1 = K, pin 2 = A, marking bar = cathode; KiCad D_SOD-323F pad 1 = K |  |
| D64 | PMEG6010CEJ | 2/2 | D_SOD-323F | B | Nexperia PMEG6010CEJ datasheet: pin 1 = K, pin 2 = A, marking bar = cathode; KiCad D_SOD-323F pad 1 = K |  |
| D65 | PMEG6010CEJ | 2/2 | D_SOD-323F | B | Nexperia PMEG6010CEJ datasheet: pin 1 = K, pin 2 = A; KiCad D_SOD-323F pad 1 = K |  |
| U15 | LTV-817S-B | 4/4 | SMDIP-4_W9.53mm | B | Lite-On LTV-8X7 Rev.U section 2.3 LTV-817S: 1=Anode 2=Cathode 3=Emitter 4=Collector; footprint SMDIP-4_W9.53mm (R1.3b) covers Lite-On 8.1 pads |  |

ข้อไม่ตรงระหว่าง netlist กับตารางอ้างอิง: **0**

**ยังไม่ปิด (ระดับ C):**  ต้องเปิด datasheet ของ MPN ที่สั่งจริงแล้วเซ็นรับ

ทุกชิ้น รวมระดับ A/B ยังต้องเทียบ footprint ขนาด 1:1 กับตัวอย่างจริงก่อนสั่ง PCB

## รายขา

| Ref | Pad | หน้าที่ตาม datasheet | Net | ผล |
|---|---|---|---|---|
| PS1 | 1 | AC/N | `AC_N` | ตรง |
| PS1 | 2 | AC/L | `AC_LF` | ตรง |
| PS1 | 3 | -V | `GND` | ตรง |
| PS1 | 4 | +V | `+5V_PSU` | ตรง |
| K1 | A1 | coil (no polarity) | `RLY_5V` | ตรง |
| K1 | A2 | coil (no polarity) | `COIL1` | ตรง |
| K1 | 13 | contact | `COM_F` | ตรง |
| K1 | 14 | contact | `OUT1` | ตรง |
| K2 | A1 | coil (no polarity) | `RLY_5V` | ตรง |
| K2 | A2 | coil (no polarity) | `COIL2` | ตรง |
| K2 | 13 | contact | `COM_F` | ตรง |
| K2 | 14 | contact | `OUT2` | ตรง |
| K3 | A1 | coil (no polarity) | `RLY_5V` | ตรง |
| K3 | A2 | coil (no polarity) | `COIL3` | ตรง |
| K3 | 13 | contact | `COM_F` | ตรง |
| K3 | 14 | contact | `OUT3` | ตรง |
| K4 | A1 | coil (no polarity) | `RLY_5V` | ตรง |
| K4 | A2 | coil (no polarity) | `COIL4` | ตรง |
| K4 | 13 | contact | `COM_F` | ตรง |
| K4 | 14 | contact | `OUT4` | ตรง |
| U1 | 1 | FB | `+3V3` | ตรง |
| U1 | 2 | EN | `BUCK_EN` | ตรง |
| U1 | 3 | VIN | `+5V` | ตรง |
| U1 | 4 | GND | `GND` | ตรง |
| U1 | 5 | SW | `SW` | ตรง |
| U1 | 6 | BST | `BST` | ตรง |
| U2 | 1 | GND | `GND` | ตรง |
| U2 | 2 | 3V3 | `+3V3` | ตรง |
| U2 | 3 | EN | `EN` | ตรง |
| U2 | 4 | SENSOR_VP/IO36 | `ETH_INT` | ตรง |
| U2 | 5 | SENSOR_VN/IO39 | `PSU_SENSE` | ตรง |
| U2 | 6 | IO34 | `PULSE` | ตรง |
| U2 | 7 | IO35 | `ETH_MISO` | ตรง |
| U2 | 8 | IO32 | `ETH_SCLK` | ตรง |
| U2 | 9 | IO33 | `ETH_MOSI` | ตรง |
| U2 | 10 | IO25 | `DI4` | ตรง |
| U2 | 11 | IO26 | `DI3` | ตรง |
| U2 | 12 | IO27 | `DI2` | ตรง |
| U2 | 13 | IO14 | `DI1` | ตรง |
| U2 | 14 | IO12 | `RLY_ARM` | ตรง |
| U2 | 15 | GND | `GND` | ตรง |
| U2 | 16 | IO13 | `BTN_SET` | ตรง |
| U2 | 17 | NC | NC | ตรง |
| U2 | 18 | NC | NC | ตรง |
| U2 | 19 | NC | NC | ตรง |
| U2 | 20 | NC | NC | ตรง |
| U2 | 21 | NC | NC | ตรง |
| U2 | 22 | NC | NC | ตรง |
| U2 | 23 | IO15 | `ETH_RST` | ตรง |
| U2 | 24 | IO2 | `LED_STAT` | ตรง |
| U2 | 25 | IO0 | `IO0` | ตรง |
| U2 | 26 | IO4 | `RLY4_CTRL` | ตรง |
| U2 | 27 | IO16 | `RS485_RX` | ตรง |
| U2 | 28 | IO17 | `RS485_TX` | ตรง |
| U2 | 29 | IO5 | `ETH_CS` | ตรง |
| U2 | 30 | IO18 | `RLY3_CTRL` | ตรง |
| U2 | 31 | IO19 | `RLY2_CTRL` | ตรง |
| U2 | 32 | NC | NC | ตรง |
| U2 | 33 | IO21 | `SDA` | ตรง |
| U2 | 34 | RXD0 | `U0RXD` | ตรง |
| U2 | 35 | TXD0 | `U0TXD` | ตรง |
| U2 | 36 | IO22 | `SCL` | ตรง |
| U2 | 37 | IO23 | `RLY1_CTRL` | ตรง |
| U2 | 38 | GND | `GND` | ตรง |
| U2 | 39 | GND_pad | `GND` | ตรง |
| U3 | 1 | GND | `GND` | ตรง |
| U3 | 2 | TXD | `CH_TX` | ตรง |
| U3 | 3 | RXD | `CH_RX` | ตรง |
| U3 | 4 | V3 | `+3V3` | ตรง |
| U3 | 5 | UD+ | `USB_DP` | ตรง |
| U3 | 6 | UD- | `USB_DM` | ตรง |
| U3 | 7 | NC | NC | ตรง |
| U3 | 8 | OUT# | NC | ตรง |
| U3 | 9 | CTS# | NC | ตรง |
| U3 | 10 | DSR# | NC | ตรง |
| U3 | 11 | RI# | NC | ตรง |
| U3 | 12 | DCD# | NC | ตรง |
| U3 | 13 | DTR# | `DTR` | ตรง |
| U3 | 14 | RTS# | `RTS` | ตรง |
| U3 | 15 | R232 | NC | ตรง |
| U3 | 16 | VCC | `+3V3` | ตรง |
| U4 | 1 | R | `RS485_RX` | ตรง |
| U4 | 2 | RE | `RS_EN` | ตรง |
| U4 | 3 | SHDN | `RS_EN` | ตรง |
| U4 | 4 | D | `RS485_TX` | ตรง |
| U4 | 5 | GND | `GND` | ตรง |
| U4 | 6 | A | `RS_A` | ตรง |
| U4 | 7 | B | `RS_B` | ตรง |
| U4 | 8 | VCC | `+3V3` | ตรง |
| U5 | 1 | 32KHZ | NC | ตรง |
| U5 | 2 | VCC | `+3V3` | ตรง |
| U5 | 3 | INT/SQW | NC | ตรง |
| U5 | 4 | RST | NC | ตรง |
| U5 | 5 | GND | `GND` | ตรง |
| U5 | 6 | VBAT | `VBAT` | ตรง |
| U5 | 7 | SDA | `SDA` | ตรง |
| U5 | 8 | SCL | `SCL` | ตรง |
| U6 | 1 | TXN | `TXN` | ตรง |
| U6 | 2 | TXP | `TXP` | ตรง |
| U6 | 3 | AGND | `GND` | ตรง |
| U6 | 4 | AVDD | `+3V3A` | ตรง |
| U6 | 5 | RXN | `RXN` | ตรง |
| U6 | 6 | RXP | `RXP` | ตรง |
| U6 | 7 | DNC | NC | ตรง |
| U6 | 8 | AVDD | `+3V3A` | ตรง |
| U6 | 9 | AGND | `GND` | ตรง |
| U6 | 10 | EXRES1 | `EXRES` | ตรง |
| U6 | 11 | AVDD | `+3V3A` | ตรง |
| U6 | 12 | NC | NC | ตรง |
| U6 | 13 | NC | NC | ตรง |
| U6 | 14 | AGND | `GND` | ตรง |
| U6 | 15 | AVDD | `+3V3A` | ตรง |
| U6 | 16 | AGND | `GND` | ตรง |
| U6 | 17 | AVDD | `+3V3A` | ตรง |
| U6 | 18 | VBG | NC | ตรง |
| U6 | 19 | AGND | `GND` | ตรง |
| U6 | 20 | TOCAP | `TOCAP` | ตรง |
| U6 | 21 | AVDD | `+3V3A` | ตรง |
| U6 | 22 | 1V2O | `W1V2` | ตรง |
| U6 | 23 | RSVD | `GND` | ตรง |
| U6 | 24 | SPDLED | NC | ตรง |
| U6 | 25 | LINKLED | NC | ตรง |
| U6 | 26 | DUPLED | NC | ตรง |
| U6 | 27 | ACTLED | NC | ตรง |
| U6 | 28 | VDD | `+3V3` | ตรง |
| U6 | 29 | GND | `GND` | ตรง |
| U6 | 30 | XI/CLKIN | `XI` | ตรง |
| U6 | 31 | XO | `XO` | ตรง |
| U6 | 32 | SCSn | `ETH_CS` | ตรง |
| U6 | 33 | SCLK | `ETH_SCLK` | ตรง |
| U6 | 34 | MISO | `ETH_MISO` | ตรง |
| U6 | 35 | MOSI | `ETH_MOSI` | ตรง |
| U6 | 36 | INTn | `ETH_INT` | ตรง |
| U6 | 37 | RSTn | `ETH_RST` | ตรง |
| U6 | 38 | RSVD | NC | ตรง |
| U6 | 39 | RSVD | NC | ตรง |
| U6 | 40 | RSVD | NC | ตรง |
| U6 | 41 | RSVD | NC | ตรง |
| U6 | 42 | RSVD | NC | ตรง |
| U6 | 43 | PMODE2 | NC | ตรง |
| U6 | 44 | PMODE1 | NC | ตรง |
| U6 | 45 | PMODE0 | NC | ตรง |
| U6 | 46 | NC | NC | ตรง |
| U6 | 47 | NC | NC | ตรง |
| U6 | 48 | AGND | `GND` | ตรง |
| U11 | 1 | Anode | `DI1_A` | ตรง |
| U11 | 2 | Cathode | `DI1_C` | ตรง |
| U11 | 3 | Emitter | `GND` | ตรง |
| U11 | 4 | Collector | `DI1` | ตรง |
| U12 | 1 | Anode | `DI2_A` | ตรง |
| U12 | 2 | Cathode | `DI2_C` | ตรง |
| U12 | 3 | Emitter | `GND` | ตรง |
| U12 | 4 | Collector | `DI2` | ตรง |
| U13 | 1 | Anode | `DI3_A` | ตรง |
| U13 | 2 | Cathode | `DI3_C` | ตรง |
| U13 | 3 | Emitter | `GND` | ตรง |
| U13 | 4 | Collector | `DI3` | ตรง |
| U14 | 1 | Anode | `DI4_A` | ตรง |
| U14 | 2 | Cathode | `DI4_C` | ตรง |
| U14 | 3 | Emitter | `GND` | ตรง |
| U14 | 4 | Collector | `DI4` | ตรง |
| U7 | 1 | GND | `GND` | ตรง |
| U7 | 2 | RESET | `EN` | ตรง |
| U7 | 3 | VDD | `+3V3` | ตรง |
| U9 | 1 | GND | `GND` | ตรง |
| U9 | 2 | RESET | `PSU_OK` | ตรง |
| U9 | 3 | VDD | `+5V_PSU` | ตรง |
| U8 | 1 | IN | `VBUS` | ตรง |
| U8 | 2 | GND | `GND` | ตรง |
| U8 | 3 | EN | `USB_EN` | ตรง |
| U8 | 4 | FAULT | NC | ตรง |
| U8 | 5 | ILIM | `ILIM` | ตรง |
| U8 | 6 | OUT | `+5V` | ตรง |
| J1 | 1 | pos 1 | `OUT4` | ตรง |
| J1 | 2 | pos 2 | `OUT3` | ตรง |
| J1 | 3 | pos 3 | `OUT2` | ตรง |
| J1 | 4 | pos 4 | `OUT1` | ตรง |
| J1 | 5 | pos 5 | `COM` | ตรง |
| J1 | 6 | pos 6 | NC | ตรง |
| J1 | 7 | pos 7 | `AC_N` | ตรง |
| J1 | 8 | pos 8 | NC | ตรง |
| J1 | 9 | pos 9 | `AC_L` | ตรง |
| J2 | 1 | pos 1 | `485A` | ตรง |
| J2 | 2 | pos 2 | `485B` | ตรง |
| J2 | 3 | pos 3 | `GND` | ตรง |
| J3 | 1 | pos 1 | `DI1_T` | ตรง |
| J3 | 2 | pos 2 | `DI2_T` | ตรง |
| J3 | 3 | pos 3 | `DI3_T` | ตรง |
| J3 | 4 | pos 4 | `DI4_T` | ตรง |
| J3 | 5 | pos 5 | `PLS_T` | ตรง |
| J3 | 6 | pos 6 | `GND` | ตรง |
| J3 | 7 | pos 7 | `GND` | ตรง |
| J3 | 8 | pos 8 | `+5V_FIELD` | ตรง |
| J4 | 1 | TD+ | `TXP` | ตรง |
| J4 | 2 | TD- | `TXN` | ตรง |
| J4 | 3 | RD+ | `RDP` | ตรง |
| J4 | 4 | CT (TX) | `TCT` | ตรง |
| J4 | 5 | CT (RX) | `RXCM` | ตรง |
| J4 | 6 | RD- | `RDN` | ตรง |
| J4 | 7 | NC | NC | ตรง |
| J4 | 8 | CHS GND | `CHGND` | ตรง |
| J4 | 9 | LED | NC | ตรง |
| J4 | 10 | LED | NC | ตรง |
| J4 | 11 | LED | NC | ตรง |
| J4 | 12 | LED | NC | ตรง |
| J4 | SH | shield | `CHGND` | ตรง |
| J5 | A1 | GND | `GND` | ตรง |
| J5 | A4 | VBUS | `VBUS` | ตรง |
| J5 | A5 | CC1 | `CC1` | ตรง |
| J5 | A6 | D+ | `USB_DP` | ตรง |
| J5 | A7 | D- | `USB_DM` | ตรง |
| J5 | A8 | SBU1 | NC | ตรง |
| J5 | A9 | VBUS | `VBUS` | ตรง |
| J5 | A12 | GND | `GND` | ตรง |
| J5 | B1 | GND | `GND` | ตรง |
| J5 | B4 | VBUS | `VBUS` | ตรง |
| J5 | B5 | CC2 | `CC2` | ตรง |
| J5 | B6 | D+ | `USB_DP` | ตรง |
| J5 | B7 | D- | `USB_DM` | ตรง |
| J5 | B8 | SBU2 | NC | ตรง |
| J5 | B9 | VBUS | `VBUS` | ตรง |
| J5 | B12 | GND | `GND` | ตรง |
| J5 | SH | shield | `GND` | ตรง |
| J6 | 1 | pos 1 | `+3V3` | ตรง |
| J6 | 2 | pos 2 | `SDA` | ตรง |
| J6 | 3 | pos 3 | `SCL` | ตรง |
| J6 | 4 | pos 4 | `BTN_SET` | ตรง |
| J6 | 5 | pos 5 | `LED_STAT` | ตรง |
| J6 | 6 | pos 6 | `GND` | ตรง |
| J6 | 7 | pos 7 | `RLY1_CTRL` | ตรง |
| J6 | 8 | pos 8 | `RLY2_CTRL` | ตรง |
| J6 | 9 | pos 9 | `RLY3_CTRL` | ตรง |
| J6 | 10 | pos 10 | `RLY4_CTRL` | ตรง |
| J7 | 1 | pos 1 | `H_3V3` | ตรง |
| J7 | 2 | pos 2 | `H_SDA` | ตรง |
| J7 | 3 | pos 3 | `H_SCL` | ตรง |
| J7 | 4 | pos 4 | `H_BTN` | ตรง |
| J7 | 5 | pos 5 | `H_STAT` | ตรง |
| J7 | 6 | pos 6 | `H_GND` | ตรง |
| J7 | 7 | pos 7 | `H_R1` | ตรง |
| J7 | 8 | pos 8 | `H_R2` | ตรง |
| J7 | 9 | pos 9 | `H_R3` | ตรง |
| J7 | 10 | pos 10 | `H_R4` | ตรง |
| Q1 | 1 | G | `GATE1` | ตรง |
| Q1 | 2 | S | `GND` | ตรง |
| Q1 | 3 | D | `COIL1` | ตรง |
| Q2 | 1 | G | `GATE2` | ตรง |
| Q2 | 2 | S | `GND` | ตรง |
| Q2 | 3 | D | `COIL2` | ตรง |
| Q3 | 1 | G | `GATE3` | ตรง |
| Q3 | 2 | S | `GND` | ตรง |
| Q3 | 3 | D | `COIL3` | ตรง |
| Q4 | 1 | G | `GATE4` | ตรง |
| Q4 | 2 | S | `GND` | ตรง |
| Q4 | 3 | D | `COIL4` | ตรง |
| Q7 | 1 | G | `EN` | ตรง |
| Q7 | 2 | S | `RLY_INH_A` | ตรง |
| Q7 | 3 | D | `RLY_INH` | ตรง |
| Q9 | 1 | G | `PSU_OK` | ตรง |
| Q9 | 2 | S | `GND` | ตรง |
| Q9 | 3 | D | `USB_EN` | ตรง |
| Q10 | 1 | G | `ARM_Q` | ตรง |
| Q10 | 2 | S | `GND` | ตรง |
| Q10 | 3 | D | `RLY_INH_A` | ตรง |
| Q8 | 1 | G | `RLY_INH` | ตรง |
| Q8 | 2 | S | `+5V_PSU` | ตรง |
| Q8 | 3 | D | `RLY_5V` | ตรง |
| Q5 | 1 | B | `Q5B` | ตรง |
| Q5 | 2 | E | `RTS` | ตรง |
| Q5 | 3 | C | `EN` | ตรง |
| Q6 | 1 | B | `Q6B` | ตรง |
| Q6 | 2 | E | `DTR` | ตรง |
| Q6 | 3 | C | `IO0` | ตรง |
| U16 | 1 | A | `GND` | ตรง |
| U16 | 2 | B | `ARM_B` | ตรง |
| U16 | 3 | CLR | `EN` | ตรง |
| U16 | 4 | GND | `GND` | ตรง |
| U16 | 5 | Q | `ARM_Q` | ตรง |
| U16 | 6 | Cext | `ARM_CX` | ตรง |
| U16 | 7 | Rext/Cext | `ARM_RC` | ตรง |
| U16 | 8 | VCC | `+3V3` | ตรง |
| D61 | 1 | K | `DI1_C` | ตรง |
| D61 | 2 | A | `GND` | ตรง |
| D62 | 1 | K | `DI2_C` | ตรง |
| D62 | 2 | A | `GND` | ตรง |
| D63 | 1 | K | `DI3_C` | ตรง |
| D63 | 2 | A | `GND` | ตรง |
| D64 | 1 | K | `DI4_C` | ตรง |
| D64 | 2 | A | `GND` | ตรง |
| D65 | 1 | K | `PLS_C` | ตรง |
| D65 | 2 | A | `GND` | ตรง |
| U15 | 1 | Anode | `PLS_A` | ตรง |
| U15 | 2 | Cathode | `PLS_C` | ตรง |
| U15 | 3 | Emitter | `GND` | ตรง |
| U15 | 4 | Collector | `PLS_N` | ตรง |

## Footprint geometry เทียบ datasheet (ไม่ใช่แค่เลข pad)

| Ref | รายการ | Footprint (mm) | Datasheet (mm) | ผล | หลักฐาน |
|---|---|---|---|---|---|
| PS1 | ระยะขา AC-DC / L-N / +V -V | [38.5, 10.75, 8.0] | [38.5, 10.75, 8.0] | ตรง | D: Mean Well IRM-10 drawing |
| K1-K4 | coil-contact / contact-contact / coil pitch | [11.5, 7.0, 4.7] | [11.5, 7.0, 4.7] | ตรง | D: Omron G5NB PCB layout |
| F1 F2 | pad กว้าง / สูง / ช่องระหว่าง pad | [3.75, 5.6, 10.0] | [3.75, 5.6, 10.0] | ตรง | D: Schurter UMT-H soldering pads |
| J1 | pitch / pad กว้าง (แก้ใน R1.3) / รู | [5.08, 1.7, 1.3] | [5.08, 1.8, 1.3] | **ไม่ตรง** | pitch D; pad และรูเป็นค่าที่เลือกเอง ต้องให้โรงงาน PCB ยืนยัน |
| J2 J3 | pitch | [3.5] | [3.5] | ตรง | D: Phoenix PT 1,5/..-3,5-H |
| U2 | pitch ขาด้านข้าง | [1.27] | [1.27] | ตรง | D: Espressif module land pattern (ตรวจเฉพาะ pitch) |
| J4 | pitch ขาในแถว / ระยะแถว | [2.54, 2.54] | [2.54, 2.54] | ตรง | เทียบ drawing HanRun รอบ R1.1 |
| J4 | ระยะรูยึดพลาสติก / ระยะ shield | [11.43, 15.49] | ยังไม่ได้เทียบ | **OPEN** | ค่าจาก footprint เท่านั้น |

J1: pad ติดกันห่าง 3.28 mm (nominal) เผื่อความคลาดเคลื่อน PCB +-0.14 mm [A: ลายทองแดง +-0.10, ตำแหน่งรู +-0.10 แบบ RSS] เหลือ 3.00 mm เทียบเป้า functional 3.0 mm วงแหวนทองแดงแนวแกน X เหลือ 0.25 mm

**ยังไม่ได้เทียบ recommended land pattern ของผู้ผลิต (OPEN-FP):** ชิ้นส่วน SMD ทั้งหมดที่ใช้ footprint IPC มาตรฐานจาก KiCad library (0603/0805/1206/2512, SOT-23, SOT-23-6, TSOT-23-6, SOIC, LQFP-48, SOD-123/123F, SMA, SMDIP-4, CP_Elec, 3225 crystal, IFSC-1515AH, B3U, Keystone 3000, USB4105, JST PH) ต้องเทียบก่อนสั่ง PCB

## R1.3b footprint checks (RD-13)
| Ref | MPN | KiCad footprint | Manufacturer drawing | Result |
|---|---|---|---|---|
| U5 | DS3231MZ+ (8 SO) | SOIC-8_3.9x4.9mm_P1.27mm, pads 1.95 x 0.6 at +/-2.475 | ADI ordering table: 8 SO, 150 mil; package outline drawing not opened | Pinout B; footprint standard JEDEC SOIC-8, outline drawing check still recommended (DNP option) |
| U11-U15 | LTV-817S-TA1-B | **was SMDIP-4_W7.62mm** (pads 2.0 long at +/-3.81 -> copper to 4.81 mm) | Lite-On Rev.U: lead span 10.16 +/-0.3 (toe at 5.08 mm), recommended pads 1.5 x 1.3 at 9.0 mm row pitch (3.85-5.15 mm) | **Mismatch: toe overhung the W7.62 pad by about 0.27 mm. Changed to SMDIP-4_W9.53mm** (pads 2.0 x 1.78 at +/-4.765 -> 3.77-5.77 mm, covers the Lite-On pad and the toe). Placement must be re-checked (footprint 1.9 mm wider) |
| J5 | USB4105-GF-A | USB_C_Receptacle_GCT_USB4105-xx-A_16P | GCT drawing 4 Oct 2019: pad pitch 0.5, widths 0.6/0.3 x 1.15, spans 3.50/4.80/6.40, pegs 2 x 0.65 at 5.78, shell slots at 8.64, front 2.1/1.7 and rear 1.8/1.4 ovals, 4.18 apart | Match on all dimensions checked |
| Q5, Q6 | MMBT3904-7-F | SOT-23 (pads 1.475 x 0.6) | Diodes: SOT23, 1=B 2=E 3=C | Match (standard SOT-23) |
| Q8 | AO3401A | SOT-23 | AOS: SOT23, 1=G 2=S 3=D | Match (standard SOT-23) |

After R1.3b no part remains at level C. Evidence is datasheet (D) only; physical check of the first assembled boards is still part of EVT-01.
