# SVC-100 DIN R1.3c - remaining safety and vendor-data blockers

| ID | Blocker | Blocks stage | Closed by | Owner | Status |
|---|---|---|---|---|---|
| SD-1 | Upstream fuse coordination: no tabulated I2t, cut-off or backup statement for FR10GG50V2 with UMT-H; contactor coil inrush missing | 5 (mains) | Mersen data or lab short-circuit test (EVT-13, EVT-13a) | CNX + lab | OPEN |
| SD-2 | Applicable product standard not named | 5 | qualified safety reviewer / lab | lab | OPEN |
| SD-6 | NCH8-25/20 coil pick-up/holding VA, inrush, drop-out, ambient derating | 5 | CHINT data or EVT-14 in an approved lab | CNX + lab | OPEN |
| V-1 | Vendor requests (CHINT, Mersen, Nexperia, Lite-On) | 4-6 | send VENDOR-EMAILS.md, record replies | CNX | **NOT SENT** |
| V-2 | U16 74LVC1G123DP,125 not yet purchased; stock varies by distributor | 3 | buy >= 50 pcs before EVT assembly | CNX | OPEN |
| V-3 | No guaranteed CTR at 0.6-1.2 mA, no hot ICEO max, no hot clamp IR max | 4 / production BOM | EVT-06f, 06c, 06g measurements + Lite-On/Nexperia replies | CNX | OPEN |
| L-1 | Assembler confirmation of SMDIP-4_W9.53mm land pattern and double-sided assembly | 2 | assembler DFM reply | CNX | OPEN |
| L-2 | Layout not done; RV1-K1 and J4-J5 courtyard overlaps; enclosure re-check | 2 | layout + independent safety design review | layout | OPEN |
| E-1 | Unpowered +5V may reach -0.27 V (sim) vs -0.25 V UPR limit | 4 | EVT-06d | CNX | OPEN (contingency, not implemented: Schottky +5V-GND clamp would be a schematic change) |
| E-2 | Absolute-minimum ratings of CH340C, THVD1406, DS3231M, W5500, TLV803S, 74LVC1G123 on +3V3 not yet entered in UPR | 4 | read data sheets before EVT-06d | CNX | OPEN |
