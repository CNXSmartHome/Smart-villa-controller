#!/usr/bin/env python3
"""EVT-R6 RD-58: routing milestones for the manual-routing handoff. Lists every SELV net with its pads, the
milestone it belongs to, and constraints. usage: milestones.py board.kicad_pcb out.csv"""
import re,sys,csv,collections,math
t=open(sys.argv[1]).read()
def blocks(t,head):
    i=0
    while True:
        i=t.find('('+head,i)
        if i<0: return
        if t[i+1+len(head)] not in ' \n\t': i+=1; continue
        d=0;j=i
        while True:
            c=t[j]
            if c=='(': d+=1
            elif c==')':
                d-=1
                if d==0: break
            j+=1
        yield t[i:j+1]; i=j+1
pads=collections.defaultdict(list)
for fp in blocks(t,'footprint'):
    at=re.search(r'\(at ([-\d.]+) ([-\d.]+)\s*([-\d.]*)\)',fp); x,y,r=float(at.group(1)),float(at.group(2)),float(at.group(3) or 0)
    ref=re.search(r'\(property "Reference" "([^"]+)"',fp).group(1); side=re.search(r'\(layer "([^"]+)"\)',fp).group(1)[0]
    c,s=math.cos(math.radians(r)),math.sin(math.radians(r))
    for pd in blocks(fp,'pad'):
        n=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',pd)
        if not n or not n.group(1): continue
        num=re.match(r'\(pad "([^"]*)"',pd).group(1); a=re.search(r'\(at ([-\d.]+) ([-\d.]+)',pd); px,py=float(a.group(1)),float(a.group(2))
        pads[n.group(1)].append('%s.%s(%s %.2f,%.2f)'%(ref,num,side,x+px*c+py*s,y-px*s+py*c))
MA={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
M=[('M1 USB D+/D- (RD-56)',['USB_DP','USB_DM'],'90 ohm diff: W 0.30 / S 0.15 mm on F.Cu over In1 GND (2-D solver, C; fab confirmation M); mismatch < 1 mm; <= 1 via pair (A6/B6, A7/B7 bridge at J5 only); D20 ESD in the path; >= 3 mm (3W) from SW, relay coil and RS485 nets'),
   ('M2 3V3 buck power loop',['SW','BST','BUCK_EN','+5V'],'hot loop C3-U1-GND as short as possible on F.Cu; SW copper minimal; GND vias at C3/C5/C6 to In1; +5V input width >= 0.8 mm'),
   ('M3 power distribution',['+3V3','+5V_PSU','RLY_5V','VBUS','+5V_FIELD','LAN_3V3'],'+3V3 via In2 pour + short stubs; decoupling caps: via to In1 at each GND pad; widths per POWER class 0.4 mm min'),
   ('M4 ESP32 fan-out + SPI LAN',['ETH_SCLK','ETH_MOSI','ETH_MISO','ETH_CS','ETH_INT','ETH_RST','LAN_SCLK','LAN_SCLK_B','LAN_MOSI','LAN_MOSI_B','LAN_CS','LAN_RST','LAN_CT','PSU_SENSE','PSU_OK','EN','IO0','U0TXD','U0RXD','CH_TX','CH_RX','DTR','RTS'],'SPI <= 20 MHz (start 8 MHz): continuous In1 reference, 33R at source (R124/R125) kept within 5 mm of U18; no SPI under the ESP32 antenna keep-out'),
   ('M5 relay drivers + watchdog/inhibit',['GATE1','GATE2','GATE3','GATE4','COIL1','COIL2','COIL3','COIL4','RLY_INH','RLY_INH_A','RLY_ARM','ARM_B','ARM_Q','ARM_RC','RLY1_CTRL','RLY2_CTRL','RLY3_CTRL','RLY4_CTRL'],'COIL loops (driver FET - flyback diode - coil) minimal; coil currents >= 0.4 mm; keep 8.5 mm to MAINS (rules enforce)'),
   ('M6 RS485',['RS485_TX','RS485_RX','RS_A','RS_B','RS_EN','485A','485B'],'A/B as a loose pair to J2, TVS/fuse in path, FIELD class 0.25 mm'),
   ('M7 DI / pulse protection',[],'all DIx_*, PLS_* and DIx/PULSE nets: protection parts between connector and optocoupler, FIELD class'),
   ('M8 remaining low-speed (autorouter allowed after M1-M7 are locked)',[],'I2C, LEDs, HMI cable, test points, RTC option')]
assigned={}
for name,nets,_ in M:
    for n in nets: assigned[n]=name
for n in pads:
    if n in MA or n=='GND' or n in assigned: continue
    assigned[n]=M[6][0] if re.match(r'(DI\d|PLS|PULSE)',n) else M[7][0]
with open(sys.argv[2],'w',newline='') as h:
    w=csv.writer(h); w.writerow(['milestone','net','pad_count','pads (ref.pin side x,y mm)','constraints'])
    cons={m[0]:m[2] for m in M}
    for name,_,_ in M:
        for n in sorted(k for k,v in assigned.items() if v==name):
            w.writerow([name,n,len(pads[n]),' '.join(pads[n]),cons[name]])
cnt=collections.Counter(assigned.values()); [print('%-70s %d nets'%(m[0],cnt[m[0]])) for m in M]
print('GND: In1 plane + via per GND pad (%d pads)'%len(pads['GND']))
