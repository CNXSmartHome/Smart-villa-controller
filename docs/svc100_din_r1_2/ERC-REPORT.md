# SVC-100 DIN R1.2 - ERC REPORT และ NETLIST ASSERTIONS

วันที่ 2026-12-15 | KiCad 10.0.4 | `svc100_din_r1_2.kicad_sch` (1 root + 6 sheets, 190 parts, 128 nets)

## ERC
| รายการ | จำนวน |
|---|---|
| Error | 0 |
| Warning | 0 |
| Excluded / ปิดกฎ | 0 |

Unresolved warnings: ไม่มี

ข้อจำกัด: ขาส่วนใหญ่ของ symbol ที่สร้างเองเป็นชนิด passive จึงไม่ตรวจการขับชนกัน; PWR_FLAG ใช้กับ net ที่แหล่งจ่ายผ่าน diode ฟิวส์ หรือขั้วต่อ; การทดสอบว่า ERC จับข้อผิดได้ทำในรอบ R1.1 กับ generator ตัวเดียวกัน ไม่ได้ทำซ้ำในรอบนี้

## Netlist assertions (`netlist_check.txt`)
อ่านจาก netlist ที่ KiCad export ไม่ใช่ข้อมูลของ generator: **123 ข้อ ไม่พบข้อผิด**

ข้อที่เพิ่มใน R1.2
| กลุ่ม | ตรวจอะไร |
|---|---|
| GPIO | 23 ขาเดิมไม่เปลี่ยน; U2.14 = `RLY_ARM`; U2.5 = `PSU_SENSE` |
| RELAY_ARM | net `RLY_ARM`, `ARM_C`, `ARM_X`, `ARM_DC`, `RLY_INH_A` ตรงทุกขา; R8 10k ลง GND; ไม่มีทาง DC จาก GPIO12 ถึง gate Q10; `RLY_INH` ลง GND ได้ผ่าน Q7 แล้ว Q10 เท่านั้น |
| USB | `PSU_SENSE`, `VBUS_SN`; VBUS ถึง `+5V` ผ่าน U8 เท่านั้น |
| Pulse | D37 ถูกถอด; net `PLS_T`, `PLS_A`, `PLS_S`, `PLS_N`, `PULSE`; D55 หันกั้น; J3.5 และ J3.1-J3.4 ไม่มีทาง R/D/L/F ถึง `+3V3` |
| SD-5 | RV2-RV5 ติดธง DNP (มีการตรวจกลับว่า K1 ไม่ติดธง) |
| Test points | เพิ่ม `RLY_ARM`, `ARM_DC`, `PSU_SENSE`; ไม่มี TP บน net ไฟบ้าน |

**ERC และ assertion ยืนยันได้เพียงว่าการต่อวงจรตรงตามที่ตั้งใจ ไม่ได้ยืนยันว่าวงจรทำงานถูก ปลอดภัย หรือพร้อมต่อ 220V**
