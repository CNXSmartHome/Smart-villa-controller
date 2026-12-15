#!/usr/bin/env python3
"""Pin-to-pad audit: KiCad netlist x real footprint pads x datasheet pin function. Writes docs/svc100_din_r1_3b/PINOUT-AUDIT.md"""
import json,sys,xml.etree.ElementTree as ET
root=ET.parse('svc100_din_r1_3.net'); fpd=json.load(open('footprint_data.json')); at={}; fp={c.get('ref'):c.findtext('footprint') for c in root.iter('comp')}; val={c.get('ref'):c.findtext('value') for c in root.iter('comp')}
for n in root.iter('net'):
    for x in n.iter('node'): at[(x.get('ref'),x.get('pin'))]=n.get('name')
by={k.split(':')[1]:v for k,v in fpd.items()}
def L(s): return dict(x.split('=') for x in s.split())
NC='*'  # expected unconnected
G=lambda ps:' '.join('%s=GND'%p for p in ps.split())
DS={}
def add(ref,ev,src,pins,note=''): DS[ref]=(ev,src,pins,note)
# function -> (pad, datasheet name, expected net)
add('PS1','A','Mean Well IRM-10-SPEC 2025-08-08 p.3 "BOTTOM VIEW", mirrored to top view',[('1','AC/N','AC_N'),('2','AC/L','AC_LF'),('3','-V','GND'),('4','+V','+5V_PSU')],'ระยะขา 38.5 / 10.75 / 8.0 mm ตรงกับ pad')
for i in '1234': add('K'+i,'A','Omron G5NB-EL datasheet p.3 (Bottom View) terminals 1,4 coil / 2,3 NO contact',[('A1','coil (no polarity)','RLY_5V'),('A2','coil (no polarity)','COIL'+i),('13','contact','COM_F'),('14','contact','OUT'+i)],'ระยะรู 11.5 / 7.0 / 4.7 mm ตรงกับ pad; เลขขา KiCad A1/A2/13/14 = Omron 1,4/2/3')
add('U1','B','Diodes AP63203 DS41326 pin table; TSOT26 1=FB 2=EN 3=VIN 4=GND 5=SW 6=BST',[('1','FB','+3V3'),('2','EN','BUCK_EN'),('3','VIN','+5V'),('4','GND','GND'),('5','SW','SW'),('6','BST','BST')])
esp='1=GND 2=3V3 3=EN 4=SENSOR_VP/IO36 5=SENSOR_VN/IO39 6=IO34 7=IO35 8=IO32 9=IO33 10=IO25 11=IO26 12=IO27 13=IO14 14=IO12 15=GND 16=IO13 17=NC 18=NC 19=NC 20=NC 21=NC 22=NC 23=IO15 24=IO2 25=IO0 26=IO4 27=IO16 28=IO17 29=IO5 30=IO18 31=IO19 32=NC 33=IO21 34=RXD0 35=TXD0 36=IO22 37=IO23 38=GND 39=GND_pad'
en=L('1=GND 2=+3V3 3=EN 4=ETH_INT 5=PSU_SENSE 6=PULSE 7=ETH_MISO 8=ETH_SCLK 9=ETH_MOSI 10=DI4 11=DI3 12=DI2 13=DI1 14=RLY_ARM 15=GND 16=BTN_SET 17=* 18=* 19=* 20=* 21=* 22=* 23=ETH_RST 24=LED_STAT 25=IO0 26=RLY4_CTRL 27=RS485_RX 28=RS485_TX 29=ETH_CS 30=RLY3_CTRL 31=RLY2_CTRL 32=* 33=SDA 34=U0RXD 35=U0TXD 36=SCL 37=RLY1_CTRL 38=GND 39=GND')
add('U2','B','Espressif ESP32-WROOM-32E/32UE datasheet Table 3',[(k,v,en[k]) for k,v in L(esp).items()],'ขา 17-22, 32 ไม่มีใน symbol เพราะเป็น NC')
add('U3','B','WCH CH340 datasheet pin table, column CH340C (SOP-16)',[('1','GND','GND'),('2','TXD','CH_TX'),('3','RXD','CH_RX'),('4','V3','+3V3'),('5','UD+','USB_DP'),('6','UD-','USB_DM'),('7','NC',NC),('8','OUT#',NC),('9','CTS#',NC),('10','DSR#',NC),('11','RI#',NC),('12','DCD#',NC),('13','DTR#','DTR'),('14','RTS#','RTS'),('15','R232',NC),('16','VCC','+3V3')],'VCC=3.3V จึงต่อ V3 กับ VCC ตาม datasheet')
add('U4','B','TI THVD1406 SLLSF87A Table 5-1',[('1','R','RS485_RX'),('2','RE','RS_EN'),('3','SHDN','RS_EN'),('4','D','RS485_TX'),('5','GND','GND'),('6','A','RS_A'),('7','B','RS_B'),('8','VCC','+3V3')],'RE+SHDN ผูกกันขึ้น HIGH ผ่าน R61 = auto-direction')
add('U5','B','Analog Devices DS3231M datasheet, 8-pin SO: 1=32KHZ 2=VCC 3=INT/SQW 4=RST (internal 50k pull-up, no external) 5=GND 6=VBAT 7=SDA 8=SCL; DS3231MZ+ = 8 SO',[('1','32KHZ',NC),('2','VCC','+3V3'),('3','INT/SQW',NC),('4','RST',NC),('5','GND','GND'),('6','VBAT','VBAT'),('7','SDA','SDA'),('8','SCL','SCL')],'RTC option')
w=L('1=TXN 2=TXP 3=AGND 4=AVDD 5=RXN 6=RXP 7=DNC 8=AVDD 9=AGND 10=EXRES1 11=AVDD 12=NC 13=NC 14=AGND 15=AVDD 16=AGND 17=AVDD 18=VBG 19=AGND 20=TOCAP 21=AVDD 22=1V2O 23=RSVD 24=SPDLED 25=LINKLED 26=DUPLED 27=ACTLED 28=VDD 29=GND 30=XI/CLKIN 31=XO 32=SCSn 33=SCLK 34=MISO 35=MOSI 36=INTn 37=RSTn 38=RSVD 39=RSVD 40=RSVD 41=RSVD 42=RSVD 43=PMODE2 44=PMODE1 45=PMODE0 46=NC 47=NC 48=AGND')
wn=dict(AGND='GND',AVDD='+3V3A',DNC='*',NC='*',VBG='*',SPDLED='*',LINKLED='*',DUPLED='*',ACTLED='*',PMODE0='*',PMODE1='*',PMODE2='*',GND='GND',VDD='+3V3',EXRES1='EXRES',TOCAP='TOCAP',SCSn='ETH_CS',SCLK='ETH_SCLK',MISO='ETH_MISO',MOSI='ETH_MOSI',INTn='ETH_INT',RSTn='ETH_RST',XO='XO'); wn.update({'1V2O':'W1V2','XI/CLKIN':'XI','TXN':'TXN','TXP':'TXP','RXN':'RXN','RXP':'RXP'})
add('U6','A','WIZnet W5500 ref. schematic v1.1.0 (RJ45 with transformer) + datasheet v1.0.5',[(k,v,('GND' if k=='23' else '*') if v=='RSVD' else wn[v]) for k,v in w.items()],'ขา 7,12,13,46,47 ไม่มีใน symbol เพราะเป็น NC/DNC')
for i in '1234': add('U1'+i,'B','Lite-On LTV-8X7 Rev.U section 2.3 LTV-817S: 1=Anode 2=Cathode 3=Emitter 4=Collector; footprint SMDIP-4_W9.53mm (R1.3b) covers Lite-On 8.1 pads',[('1','Anode','DI%s_A'%i),('2','Cathode','DI%s_C'%i),('3','Emitter','GND'),('4','Collector','DI'+i)])
add('U7','B','TI TLV803 datasheet (SOT-23 DBZ: 1=GND 2=RESET open-drain 3=VDD), read 2026-12-15',[('1','GND','GND'),('2','RESET','EN'),('3','VDD','+3V3')],'TLV803E มีหลาย pinout ห้ามแทนโดยไม่ตรวจ')
add('U9','B','TI TLV803 datasheet, same as U7; VIT 4.28/4.38/4.48V',[('1','GND','GND'),('2','RESET','PSU_OK'),('3','VDD','+5V_PSU')])
add('U8','B','TI TPS2553 DBV pin functions',[('1','IN','VBUS'),('2','GND','GND'),('3','EN','USB_EN'),('4','FAULT',NC),('5','ILIM','ILIM'),('6','OUT','+5V')])
add('J1','A','Phoenix MKDS 1,5 + KiCad 3D model; เข้าสายด้านบน = หมุน 180 องศา',[(str(i+1),'pos %d'%(i+1),n) for i,n in enumerate(['OUT4','OUT3','OUT2','OUT1','COM',NC,'AC_N',NC,'AC_L'])],'R1 เดิมต่อ pad 1 = L ทำให้สลับกับตัวอักษรบนเคส แก้แล้ว')
add('J2','A','Phoenix PT 1,5-3.5-H + 3D model, หมุน 0 องศา',[('1','pos 1','485A'),('2','pos 2','485B'),('3','pos 3','GND')])
add('J3','A','Phoenix PT 1,5-3.5-H + 3D model, หมุน 0 องศา',[(str(i+1),'pos %d'%(i+1),n) for i,n in enumerate(['DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','GND','GND','+5V_FIELD'])])
add('J4','A','HanRun HR911105A Rev A/2 p.1 schematic + p.3 PCB layout',[('1','TD+','TXP'),('2','TD-','TXN'),('3','RD+','RDP'),('4','CT (TX)','TCT'),('5','CT (RX)','RXCM'),('6','RD-','RDN'),('7','NC',NC),('8','CHS GND','CHGND'),('9','LED',NC),('10','LED',NC),('11','LED',NC),('12','LED',NC),('SH','shield','CHGND')])
add('J5','B','GCT USB4105 drawing (4 Oct 2019): A1/A12/B1/B12 GND, A4/A9/B4/B9 VBUS, A5 CC1, B5 CC2, A6/B6 Dp, A7/B7 Dn, A8/B8 SBU, shell GND; KiCad pad spans 3.50/4.80/6.40, pegs 5.78, shell 8.64 match the recommended layout',[('A1','GND','GND'),('A4','VBUS','VBUS'),('A5','CC1','CC1'),('A6','D+','USB_DP'),('A7','D-','USB_DM'),('A8','SBU1',NC),('A9','VBUS','VBUS'),('A12','GND','GND'),('B1','GND','GND'),('B4','VBUS','VBUS'),('B5','CC2','CC2'),('B6','D+','USB_DP'),('B7','D-','USB_DM'),('B8','SBU2',NC),('B9','VBUS','VBUS'),('B12','GND','GND'),('SH','shield','GND')])
hm=['+3V3','SDA','SCL','BTN_SET','LED_STAT','GND','RLY1_CTRL','RLY2_CTRL','RLY3_CTRL','RLY4_CTRL']; h7=['H_3V3','H_SDA','H_SCL','H_BTN','H_STAT','H_GND','H_R1','H_R2','H_R3','H_R4']
add('J6','A','JST PH 1x10, สายต้องเป็น pin 1 ต่อ pin 1',[(str(i+1),'pos %d'%(i+1),n) for i,n in enumerate(hm)]); add('J7','A','JST PH 1x10 (HMI board)',[(str(i+1),'pos %d'%(i+1),n) for i,n in enumerate(h7)])
AO='AOS AO3400A datasheet package drawing (1=G 2=S 3=D), text partly readable'
for q in '1234': add('Q'+q,'B',AO,[('1','G','GATE'+q),('2','S','GND'),('3','D','COIL'+q)])
add('Q7','B',AO,[('1','G','EN'),('2','S','RLY_INH_A'),('3','D','RLY_INH')]); add('Q9','B',AO,[('1','G','PSU_OK'),('2','S','GND'),('3','D','USB_EN')]); add('Q10','B',AO,[('1','G','ARM_Q'),('2','S','GND'),('3','D','RLY_INH_A')])
add('Q8','B','AOS AO3401A datasheet p.1 SOT23 top view: pin-1 dot at G, S on same side, D opposite -> 1=G 2=S 3=D (pin numbers not printed; read from the pin-1 mark)',[('1','G','RLY_INH'),('2','S','+5V_PSU'),('3','D','RLY_5V')])
add('Q5','B','Diodes MMBT3904 datasheet (MMBT3904-7-F, marking K1N) top-view pinout: 1=B 2=E 3=C',[('1','B','Q5B'),('2','E','RTS'),('3','C','EN')]); add('Q6','B','Diodes MMBT3904 datasheet (MMBT3904-7-F, marking K1N) top-view pinout: 1=B 2=E 3=C',[('1','B','Q6B'),('2','E','DTR'),('3','C','IO0')])
add('U16','B','Nexperia 74LVC1G123 datasheet, TSSOP8 (DP): 1=A 2=B 3=CLR 4=GND 5=Q 6=CEXT 7=REXT/CEXT 8=VCC; identical to TI DCT/DCU pin table',[('1','A','GND'),('2','B','ARM_B'),('3','CLR','EN'),('4','GND','GND'),('5','Q','ARM_Q'),('6','Cext','ARM_CX'),('7','Rext/Cext','ARM_RC'),('8','VCC','+3V3')],'SOT505-2 land pattern from KiCad TSSOP-8_3x3mm (NXP reflow pattern); Nexperia drawing not re-read')
for i in '1234': add('D6'+i,'B','Nexperia PMEG6010CEJ datasheet: pin 1 = K, pin 2 = A, marking bar = cathode; KiCad D_SOD-323F pad 1 = K',[('1','K','DI%s_C'%i),('2','A','GND')])
add('D65','B','Nexperia PMEG6010CEJ datasheet: pin 1 = K, pin 2 = A; KiCad D_SOD-323F pad 1 = K',[('1','K','PLS_C'),('2','A','GND')])
add('U15','B','Lite-On LTV-8X7 Rev.U section 2.3 LTV-817S: 1=Anode 2=Cathode 3=Emitter 4=Collector; footprint SMDIP-4_W9.53mm (R1.3b) covers Lite-On 8.1 pads',[('1','Anode','PLS_A'),('2','Cathode','PLS_C'),('3','Emitter','GND'),('4','Collector','PLS_N')])
out=[]; W=out.append; bad=0; rows=[]
W('# SVC-100 DIN R1.3 - PINOUT-AUDIT\n\nสร้างโดย `pinout_audit.py` จาก netlist ที่ KiCad 10 export และ pad จากไฟล์ `.kicad_mod` ที่ติดตั้งในเครื่อง\n')
W('**ระดับหลักฐาน**\n- **A** เทียบกับภาพ drawing/schematic ของผู้ผลิตโดยตรง หรือ 3D model ที่ใช้จริง\n- **B** เทียบกับตารางขาใน datasheet (ข้อความ)\n- **C** มีเพียง library หรือความรู้ทั่วไป **ยังไม่ถือว่าผ่าน ต้องให้คนเปิด datasheet ตรวจก่อน layout**\n')
det=[]
for ref,(ev,src,pins,note) in DS.items():
    f=by[fp[ref].split(':')[1]]; pads={p[0] for p in f['pads'] if p[0]}; exp={p[0] for p in pins}; e=[]
    for pad,fn,net in pins:
        got=at.get((ref,pad)); ok=(got is None or got.startswith('unconnected')) if net==NC else got==net
        if pad not in pads: e.append('pad %s missing in footprint'%pad)
        if not ok: e.append('%s(%s) got %s want %s'%(pad,fn,got,net))
        det.append('| %s | %s | %s | %s | %s |'%(ref,pad,fn,'NC' if net==NC else '`%s`'%net,'ตรง' if ok and pad in pads else '**ไม่ตรง**'))
    if pads-exp: e.append('footprint pads not covered: %s'%sorted(pads-exp))
    bad+=len(e); rows.append('| %s | %s | %d/%d | %s | %s | %s | %s |'%(ref,val[ref],len(pins)-sum('got' in x for x in e),len(pins),fp[ref].split(':')[1],ev,src,('; '.join(e)+' ' if e else '')+note))
W('## สรุป\n\n| Ref | Part | ขาที่ netlist ตรง | Footprint | หลักฐาน | แหล่ง | หมายเหตุ |\n|---|---|---|---|---|---|---|'); out+=rows
W('\nข้อไม่ตรงระหว่าง netlist กับตารางอ้างอิง: **%d**\n'%bad)
C=[r for r,v in DS.items() if v[0]=='C']; W('**ยังไม่ปิด (ระดับ C):** '+', '.join(C)+' ต้องเปิด datasheet ของ MPN ที่สั่งจริงแล้วเซ็นรับ\n')
W('ทุกชิ้น รวมระดับ A/B ยังต้องเทียบ footprint ขนาด 1:1 กับตัวอย่างจริงก่อนสั่ง PCB\n\n## รายขา\n\n| Ref | Pad | หน้าที่ตาม datasheet | Net | ผล |\n|---|---|---|---|---|'); out+=det
import math
W('\n## Footprint geometry เทียบ datasheet (ไม่ใช่แค่เลข pad)\n\n| Ref | รายการ | Footprint (mm) | Datasheet (mm) | ผล | หลักฐาน |\n|---|---|---|---|---|---|')
pd=lambda f:{p[0]:p for p in by[f]['pads'] if p[0]}
def G(ref,what,got,want,ev,tol=.06): W('| %s | %s | %s | %s | %s | %s |'%(ref,what,got,want,'ตรง' if all(abs(a-b)<=tol for a,b in zip(got,want)) else '**ไม่ตรง**',ev))
q=pd('Converter_ACDC_MeanWell_IRM-10-xx_THT'); G('PS1','ระยะขา AC-DC / L-N / +V -V',[q['3'][3][0]-q['1'][3][0],q['2'][3][1]-q['1'][3][1],q['3'][3][1]-q['4'][3][1]],[38.5,10.75,8.0],'D: Mean Well IRM-10 drawing')
q=pd('Relay_SPST_Omron_G5NB'); G('K1-K4','coil-contact / contact-contact / coil pitch',[q['13'][3][0]-q['A1'][3][0],q['14'][3][0]-q['13'][3][0],q['A2'][3][1]-q['A1'][3][1]],[11.5,7.0,4.7],'D: Omron G5NB PCB layout')
q=pd('Fuse_Schurter_UMT-H_5.3x16.0mm'); G('F1 F2','pad กว้าง / สูง / ช่องระหว่าง pad',[q['1'][4][0],q['1'][4][1],q['2'][3][0]-q['1'][3][0]-q['1'][4][0]],[3.75,5.6,10.0],'D: Schurter UMT-H soldering pads')
f='TerminalBlock_Phoenix_MKDS-1,5-9-5.08_1x09_P5.08mm_Horizontal'; q=pd(f); G('J1','pitch / pad กว้าง (แก้ใน R1.3) / รู',[q['2'][3][0]-q['1'][3][0],q['1'][4][0],float(q['1'][5][0])],[5.08,1.8,1.3],'pitch D; pad และรูเป็นค่าที่เลือกเอง ต้องให้โรงงาน PCB ยืนยัน')
q=pd('TerminalBlock_Phoenix_PT-1,5-8-3.5-H_1x08_P3.50mm_Horizontal'); G('J2 J3','pitch',[q['2'][3][0]-q['1'][3][0]],[3.5],'D: Phoenix PT 1,5/..-3,5-H')
q=pd('ESP32-WROOM-32UE'); G('U2','pitch ขาด้านข้าง',[round(abs(q['2'][3][1]-q['1'][3][1]),3)],[1.27],'D: Espressif module land pattern (ตรวจเฉพาะ pitch)')
q=pd('RJ45_Hanrun_HR911105A_Horizontal'); G('J4','pitch ขาในแถว / ระยะแถว',[q['3'][3][0]-q['1'][3][0],q['1'][3][1]-q['2'][3][1]],[2.54,2.54],'เทียบ drawing HanRun รอบ R1.1')
np_=[p for p in by['RJ45_Hanrun_HR911105A_Horizontal']['pads'] if p[1]=='np_thru_hole']; W('| J4 | ระยะรูยึดพลาสติก / ระยะ shield | [%.2f, %.2f] | ยังไม่ได้เทียบ | **OPEN** | ค่าจาก footprint เท่านั้น |'%(np_[1][3][0]-np_[0][3][0],15.49))
W('\nJ1: pad ติดกันห่าง %.2f mm (nominal) เผื่อความคลาดเคลื่อน PCB +-0.14 mm [A: ลายทองแดง +-0.10, ตำแหน่งรู +-0.10 แบบ RSS] เหลือ %.2f mm เทียบเป้า functional 3.0 mm วงแหวนทองแดงแนวแกน X เหลือ 0.25 mm'%(5.08-1.8,5.08-1.8-.28))
W('\n**ยังไม่ได้เทียบ recommended land pattern ของผู้ผลิต (OPEN-FP):** ชิ้นส่วน SMD ทั้งหมดที่ใช้ footprint IPC มาตรฐานจาก KiCad library (0603/0805/1206/2512, SOT-23, SOT-23-6, TSOT-23-6, SOIC, LQFP-48, SOD-123/123F, SMA, SMDIP-4, CP_Elec, 3225 crystal, IFSC-1515AH, B3U, Keystone 3000, USB4105, JST PH) ต้องเทียบก่อนสั่ง PCB')
open('../../../docs/svc100_din_r1_3b/PINOUT-AUDIT.md','w').write('\n'.join(out)+'\n'); print('audited',len(DS),'parts',len(det),'pads, mismatches',bad,'| level C:',C); [print(x) for x in rows if 'missing' in x or 'want' in x or 'not covered' in x]; sys.exit(bool(bad))
