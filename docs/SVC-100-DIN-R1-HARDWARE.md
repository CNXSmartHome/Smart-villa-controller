# SVC-100 DIN R1 — วงจรและเคส (R1-draft, 2026-12-15)

บอร์ดควบคุมห้องพักแบบ DIN-rail กว้าง 6 ช่อง สำหรับตู้ NN-HT24
**สถานะ: แบบร่างก่อนทำ PCB** ยังไม่ได้เดินลายทองแดง ยังไม่ผ่านการทดสอบความปลอดภัย ห้ามต่อ 220V จนกว่าจะผ่าน gate ด้านล่าง

## ไฟล์
- `hardware/kicad/svc100_din_r1/` : KiCad project, `gen_schematic.py` (แหล่งข้อมูลหลัก), PDF, BOM, netlist
- `hardware/enclosure/svc100_din_r1/` : `gen_case.py` (parametric), STEP/STL, PCB outline DXF, `placement.json`

อย่าแก้ไฟล์ในโฟลเดอร์ `sheets/` ด้วยมือแล้วรัน generator ซ้ำ เพราะจะถูกเขียนทับ

## GPIO (relay/DI/RS485/I2C/ปุ่ม เหมือน profile `pcsf_ctrl_v12`)
| หน้าที่ | GPIO | หมายเหตุ |
|---|---|---|
| Relay 1-4 | 23, 19, 18, 4 | active high, pull-down 10k = OFF ตอน reset |
| DI 1-4 | 14, 27, 26, 25 | active low ผ่าน opto, หน้าสัมผัสแห้งลง GND |
| RS485 TX / RX | 17 / 16 | auto-direction ไม่ใช้ DE |
| I2C SDA / SCL | 21 / 22 | RTC เป็น option |
| ปุ่ม SET | 13 | active low |
| Water pulse | 34 | ใหม่, input only, pull-up ภายนอก |
| LED สถานะ | 2 | ใหม่ |
| W5500 SCLK/MOSI/MISO/CS/INT/RST | 32/33/35/5/36/15 | ใหม่, รุ่น LAN เท่านั้น |
| ไม่ใช้ | 12 | strapping pin |

## เฟิร์มแวร์ที่ต้องเพิ่ม
- HAL profile ใหม่ `svc100_din_r1` (board_id แยก) + LED GPIO2 + pulse GPIO34
- เปิด RS485/Modbus สำหรับมิเตอร์ (ตอนนี้ `app_main` เปิดเฉพาะบอร์ดที่มี Modbus presence)
- `netmgr_eth_bringup()` ยังเป็น TODO ต้องเขียนก่อนขายรุ่น LAN
- SPI clock ของ W5500 (EVT-R7): ค่าเริ่มต้น 10 MHz ผ่าน Kconfig `SVC_ETH_SPI_CLOCK_HZ` และเพดาน 20 MHz ที่บังคับทั้งตอน build (Kconfig range และ `_Static_assert`) และตอนรัน (`netmgr_eth_spi_clock_hz()` ใน `components/netmgr/netmgr_eth_spi.c`) เหตุผลคือขา 32/33/35 ผ่าน GPIO matrix และมี 74LVC125A คั่น ดู `docs/svc100_din_evt_r7/engineering/r7_claude/RD-153/RD-153-notes.md` ห้ามเพิ่มเพดานจนกว่าจะมีผลทดสอบ timing และ reliability

## ขั้วต่อ
- ด้านบน 220V: `L`, `N`, `C` (COM), `1-4` (ออกไป A1 ของ contactor) สาย L จากเบรกเกอร์ F5 เข้าทั้ง `L` และ `C`; A2 ของ contactor ลง N
- ด้านล่างแรงดันต่ำ: `A B G` (RS485), `1-4` (DI), `P` (pulse), `G G`, `+` (5V จำกัดกระแส), USB-C, RJ45, SMA
- เอาต์พุตนี้ขับ **คอยล์ contactor เท่านั้น** ไม่ต่อโหลดตรง

## กติกาเดินลาย PCB
- PCB 100 x 85 x 1.6 mm, 4 ชั้น, รู M3 3 จุดตาม DXF
- MAINS กับ SELV: ตั้งเป้าห่าง >= 8 mm บนผิวบอร์ด ไม่มี plane ใต้ฝั่ง 220V เซาะร่องใต้รีเลย์ระหว่างขาคอยล์กับหน้าสัมผัส
- รีเลย์ G5NB ระบุ clearance/creepage 6 mm ในตัวเอง ต้องให้ผู้ตรวจความปลอดภัยยืนยันกับ overvoltage category ของตู้ไฟ (ในตู้เมนมักประเมินเป็น OVC III)
- L-N-COM เว้นขา 2 และ 4 ของ J1 ไว้ ให้ระยะห่างระหว่างขั้ว 10.16 mm
- นำไฟล์ 3D ของ PCB กลับมาเช็กกับเคสอีกครั้งหลังวางอุปกรณ์จริง

## เคส
- 105 x 90 mm, ลึก 62 mm จากหน้าราง, จมูกสูง 44.6 mm ลอดช่องหน้ากาก 45 mm
- ประกอบด้วยสกรู M3 เกลียวปล่อย 3 ตัวจากด้านหลัง ต้องถอดจากรางและใช้เครื่องมือจึงเปิดได้
- ตัวอย่างลองขนาดพิมพ์ PETG ได้ แต่รุ่นที่ต่อ 220V ต้องใช้วัสดุ UL94 V-0 ที่มีใบรับรอง

## Gate ก่อนใช้งานจริง
| Gate | ต้องผ่าน |
|---|---|
| RG-D1 | พิมพ์เคส ลองกับราง หน้ากาก และตู้ NN-HT24 จริง |
| RG-D2 | เทียบวงจร W5500/RJ45 กับ reference schematic ของ WIZnet และขา HR911105A ของล็อตที่ซื้อ |
| RG-D3 | เทียบ pinout/footprint ทุกชิ้นกับ datasheet ก่อนสั่ง PCB |
| RG-D4 | วัดรีเลย์ไม่กระตุกตอน boot/reset และ brown-out |
| RG-D5 | อุณหภูมิในตู้ปิด โหลดเต็ม (IRM-10 ต้อง derate เมื่อร้อน) |
| RG-D6 | hi-pot, insulation resistance, clearance/creepage audit และผู้เชี่ยวชาญความปลอดภัยเซ็นรับ |
| RG-D7 | บันทึกการอนุมัติให้มี 220V บนบอร์ดรุ่นนี้ใน `docs/RELEASE_GATES.md` (Rev A กำหนดเป็นแรงดันต่ำเท่านั้น ดู `REV_B_MAINS_SPEC.md`) |
