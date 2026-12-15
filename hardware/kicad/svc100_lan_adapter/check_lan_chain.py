#!/usr/bin/env python3
"""EVT-R4b: end-to-end check ESP32 GPIO -> (Ioff buffer) -> main J9 -> 1:1 IDC ribbon -> adapter J1 -> WIZ850io pin.
Module pin names from WIZnet WIZ850io pin description (J1: GND GND MOSI SCLK SCSn INTn; J2: GND 3V3 3V3 NC RSTn MISO)."""
import xml.etree.ElementTree as ET,sys
def load(p):
    at={}
    for n in ET.parse(p).getroot().iter('net'):
        for nd in n.iter('node'): at[(nd.get('ref'),nd.get('pin'))]=n.get('name')
    return at
M=load(sys.argv[1]); A=load(sys.argv[2])
WIZ={('J2','1'):'GND',('J2','2'):'GND',('J2','3'):'MOSI',('J2','4'):'SCLK',('J2','5'):'SCSn',('J2','6'):'INTn',
     ('J3','1'):'GND',('J3','2'):'3V3',('J3','3'):'3V3',('J3','4'):'NC',('J3','5'):'RSTn',('J3','6'):'MISO'}
# what each module pin must ultimately be driven by on the main board
WANT={'MOSI':('U18','5','ETH_MOSI','GPIO33'),'SCLK':('U18','2','ETH_SCLK','GPIO32'),'SCSn':('U18','9','ETH_CS','GPIO5'),'RSTn':('U18','12','ETH_RST','GPIO15'),
      'MISO':(None,None,'ETH_MISO','GPIO35'),'INTn':(None,None,'ETH_INT','GPIO36'),'3V3':(None,None,'LAN_3V3',''),'GND':(None,None,'GND','')}
BUFMAP={('U18','2'):('U18','3'),('U18','5'):('U18','6'),('U18','9'):('U18','8'),('U18','12'):('U18','11')}
fails=0
for (r,p),name in sorted(WIZ.items()):
    an=A.get((r,p),'unconnected')
    if name=='NC': ok=an.startswith('unconnected'); print('%s %s.%s %-5s adapter=%s'%('PASS' if ok else 'FAIL',r,p,name,an)); fails+=not ok; continue
    j1=[q for (rr,q),n in A.items() if rr=='J1' and n==an]; main=sorted({M.get(('J9',q)) for q in j1})
    br,bp,esp,gpio=WANT[name]
    if br:  # buffered: the J9 net must be the output of the buffer gate whose input is the ESP32 net (through the series R if any)
        outnet=M[BUFMAP[(br,bp)]]; innet=M[(br,bp)]
        series={M[(rr,'2')] for (rr,pp),n in M.items() if rr.startswith('R') and pp=='1' and n==outnet}
        ok=innet==esp and (main==[outnet] or (len(main)==1 and main[0] in series))
    else: ok=main==[esp]
    print('%s %s.%s %-5s adapter=%-9s J9 pins %-12s main=%s %s'%('PASS' if ok else 'FAIL',r,p,name,an,','.join(j1),main,gpio)); fails+=not ok
print('RESULT','PASS' if not fails else 'FAIL %d'%fails)
