# SVC-100 DIN R1.1 - INTERFERENCE REPORT

สร้างจาก `hardware/enclosure/svc100_din_r1_1/gen_case.py` ด้วย boolean intersection ของ solid จริง เกณฑ์ชน > 0.05 mm3

**ผล: ไม่พบการชน** (ตำแหน่งอุปกรณ์เป็นข้อเสนอก่อน layout ต้องรันซ้ำด้วย STEP ของ PCB จริง)

## แหล่งโมเดล
| ชนิด | Ref |
|---|---|
| STEP จาก KiCad library | J1, K1, K2, K3, K4, RV2, RV3, RV4, RV5, J2, J3, J5, J6, U3, U4, U6, U8, U11, U12, U13, U14, C1, C8, BT1 |
| Solid ตามขนาดใน datasheet เพราะ KiCad ไม่มี STEP | F1, F2, RV1, PS1, J4, U2 |

RV1 ใช้ขนาดสูงสุดของ TMOV14RP300E (17 x 11 x 22 mm) C8 ใช้ STEP ความสูง 5.4 mm แทนตัว 5.8 mm (ต่าง 0.4 mm ไม่กระทบ) ชิ้นส่วนเล็ก (R, C, SOT, L1, Y1, TP) ไม่ได้ใส่ เพราะเตี้ยและยังไม่มีตำแหน่ง

## อุปกรณ์เสริมที่ตรวจ
screw1 M3x14, screw2 M3x14, screw3 M3x14, antenna coax 1.37, SMA bulkhead, HMI harness, J7 header on HMI, plug USB-C overmold, plug RJ45 + boot, screwdriver J1, screwdriver J3

สายไฟ: J1 ทุกขั้วที่ใช้ dia 3.6 mm และขั้ว SELV 11 เส้น dia 2.5 mm

## ระยะเหลือ
| จุด | mm |
|---|---|
| RV1 (TMOV max height) to cover | 1.90 |
| PS1 to cover | 2.40 |
| J1 to cover | 0.70 |
| C1 to cover | 15.21 |
| coax to cover | 7.75 |
| coax to HMI harness | 2.22 |
| RJ45 boot to cover | 1.60 |
| coax to PS1 | 2.50 |
| harness to cover | 4.52 |
| harness to K2 | 11.34 |
| RV1 to J1 | 0.90 |
| RV1 to F1 | 1.50 |
| RV1 to PS1 | 0.65 |
| F2 to screw1 | 8.84 |
| F2 to RV5 | 4.55 |
| PS1 pins to base floor | 1.94 |
| J4 to cover window | 0.33 |
| USB plug to cover | 0.25 |
| USB plug to base | 0.35 |

## จุดที่ต้องดูในของจริง
- USB 0.25 mm และ RJ45 0.33 mm แคบกว่าความคลาดเคลื่อนการพิมพ์ 3D ทั่วไป ให้ลองพิมพ์ก่อน
- ขนาดปลั๊ก USB (12.35 x 6.5) และ RJ45 boot (13.5 x 12.5) เป็นค่าประมาณ สายบางยี่ห้อใหญ่กว่า
- RV1 ห่าง PS1 0.65 mm และ J1 0.90 mm: ไม่ชน แต่เป็นประเด็นความร้อน (SD-4)
- Coax ที่คาด: 1.37 mm ยาวประมาณ 80 mm; SMA 1/4-36 ยึดผนัง 2 mm
- รุ่น WiFi: ช่อง RJ45 เปิดโล่ง (SD-8)

## แก้จากรอบก่อน
- Coax เคยชน PS1 (2.17 mm3) และสาย HMI (7.17 mm3): เดินใหม่ด้านหน้า J6
- RJ45 boot เคยชนขอบช่อง (1.35 mm3): เพิ่มความสูงช่องเป็น 17.2 mm
- F2 ขยับ 2.7 mm เพื่อระยะไฟฟ้า
