# SVC-100 DIN R1.1 - ERC REPORT

วันที่ 2026-12-15 | KiCad 10.0.4 | `svc100_din_r1_1.kicad_sch` (1 root + 6 sheets, 176 parts, 120 nets)

## ผล
| รายการ | จำนวน |
|---|---|
| Error | 0 |
| Warning | 0 |
| Excluded / ปิดกฎ | 0 (`.kicad_pro` ไม่มีการตั้งค่า erc จึงใช้ค่าเริ่มต้น) |

**Unresolved warnings: ไม่มี**

## ทดสอบว่า ERC จับผิดได้จริง
ใส่ข้อผิดชั่วคราว 2 จุด (เปลี่ยนชื่อ label ของ `ILIM` 1 ที่ และลบ no-connect 1 ที่) แล้ว ERC รายงาน 1 error, 2 warning จากนั้นคืนไฟล์เดิมตรงทุก byte และรันใหม่ได้ 0/0

## ข้อจำกัด
- ขา 116 จาก 243 ใน symbol เป็นชนิด passive จึงไม่มีการตรวจชนขับกัน
- PWR_FLAG ใช้กับ net ที่แหล่งจ่ายผ่าน diode, ฟิวส์ หรือขั้วต่อ
- ERC ไม่ตรวจว่าวงจรทำงานถูกหรือปลอดภัย จึงมีการตรวจเพิ่ม: `check_netlist.py` (97 ข้อ ไม่พบข้อผิด ดู `netlist_check.txt`) และ `pinout_audit.py`
