#!/usr/bin/env python3
"""R1.1 netlist gate. Reads the netlist exported by KiCad (not the generator's data)."""
import sys, xml.etree.ElementTree as ET
f=sys.argv[1] if len(sys.argv)>1 else 'svc100_din_r1_1.net'
root=ET.parse(f); nets={n.get('name'):{(x.get('ref'),x.get('pin')) for x in n.iter('node')} for n in root.iter('net')}
val={c.get('ref'):c.findtext('value') for c in root.iter('comp')}; at={p:n for n,s in nets.items() for p in s}; bad=[]
def ck(name,ok,info=''):
    print(('PASS ' if ok else 'FAIL ')+name+(' '+str(info) if info!='' else '')); ok or bad.append(name)
def exact(net,pins): ck('net %-10s'%net, {p for p in nets.get(net,set()) if not p[0].startswith('TP')}=={tuple(p.split('.')) for p in pins.split()}, ' '.join(sorted('.'.join(p) for p in nets.get(net,[]))))
print('--- GPIO map (unchanged from R1 / pcsf_ctrl_v12)')
for p,n in {'37':'RLY1_CTRL','31':'RLY2_CTRL','30':'RLY3_CTRL','26':'RLY4_CTRL','13':'DI1','12':'DI2','11':'DI3','10':'DI4','28':'RS485_TX','27':'RS485_RX','33':'SDA','36':'SCL','16':'BTN_SET','6':'PULSE','24':'LED_STAT','25':'IO0','8':'ETH_SCLK','9':'ETH_MOSI','7':'ETH_MISO','29':'ETH_CS','4':'ETH_INT','23':'ETH_RST','3':'EN'}.items(): ck('U2.%s=%s'%(p,n),at.get(('U2',p))==n)
print('--- W5500 vs WIZnet "RJ45 with transformer" reference, net by net')
exact('RXP','U6.6 C51.2 R128.1'); exact('RXN','U6.5 C52.2 R129.1'); exact('RDP','J4.3 C51.1'); exact('RDN','J4.6 C52.1')
exact('RXCM','R128.2 R129.2 C53.1 J4.5'); exact('TXP','U6.2 J4.1 R125.2'); exact('TXN','U6.1 J4.2 R126.2'); exact('TCT','J4.4 R127.2 C50.1')
exact('CHGND','J4.8 J4.SH C55.1'); exact('XI','U6.30 Y1.1 R124.1 C47.1'); exact('XO','U6.31 R124.2 R131.1'); exact('XO_X','R131.2 Y1.3 C48.1')
exact('EXRES','U6.10 R120.1'); exact('TOCAP','U6.20 C45.1'); exact('W1V2','U6.22 C46.1'); exact('ETH_RST','U2.23 U6.37 R123.2')
for p in '38 39 40 41 42 43 44 45 18'.split(): ck('U6.%s NC'%p, at.get(('U6',p),'unconnected').startswith('unconnected'))
ck('U6.23 GND',at[('U6','23')]=='GND')
for r,v in {'R128':'49.9R 1%','R129':'49.9R 1%','C51':'6.8nF','C52':'6.8nF','C53':'10nF','C50':'22nF','R127':'10R','R120':'12.4k 1%','C45':'4.7uF','C46':'10nF'}.items(): ck('%s=%s'%(r,v),val[r]==v)
print('--- relay inhibit')
exact('EN','U2.3 R50.2 C22.1 Q5.3 U7.2 Q7.1'); exact('RLY_INH','Q7.3 R6.2 Q8.1')
exact('RLY_5V','Q8.3 K1.A1 K2.A1 K3.A1 K4.A1 D11.1 D12.1 D13.1 D14.1')
for i in '1234': exact('GATE'+i,'Q%s.1 R%s0.2 R%s1.1'%(i,i,i)); ck('R%s1 4.7k to GND'%i,val['R%s1'%i]=='4.7k' and at[('R%s1'%i,'2')]=='GND'); ck('MOV%s OUT-N'%i,{at[('RV%d'%(int(i)+1),'1')],at[('RV%d'%(int(i)+1),'2')]}=={'OUT'+i,'AC_N'})
hm=[at[('J6',str(i))] for i in range(1,11)]; ck('HMI order',hm[5]=='GND' and all(x.startswith('RLY') for x in hm[6:]),hm)
ck('HMI J6/J7 same pinout',[x.replace('LED_STAT','STAT').replace('BTN_SET','BTN').replace('RLY','R').replace('_CTRL','').replace('+','') for x in hm]==[at[('J7',str(i))][2:] for i in range(1,11)])
print('--- 5V / USB'); exact('USB_EN','U8.3 R4.2 Q9.3'); exact('PSU_OK','U9.2 R5.2 Q9.1'); exact('ILIM','U8.5 R3.1')
ck('C1 on PSU rail, not USB side',at[('C1','1')]=='+5V_PSU'); ck('VBUS->+5V only through U8',{r for r,_ in nets['VBUS']}&{r for r,_ in nets['+5V']}=={'U8'})
print('--- factory test points'); tp={n for n,s in nets.items() if any(r.startswith('TP') for r,_ in s)}
need='+5V_PSU +5V +3V3 GND EN IO0 U0TXD U0RXD RS485_TX RS485_RX RS_A RS_B RLY_5V RLY_INH GATE1 GATE2 GATE3 GATE4 COIL1 COIL2 COIL3 COIL4'.split(); ck('TP nets present',set(need)<=tp,len(tp))
print('--- J1 left-to-right (rot 180): L - N - COM 1 2 3 4'); want=['AC_L',None,'AC_N',None,'COM','OUT1','OUT2','OUT3','OUT4']; got=[at.get(('J1',str(9-i))) for i in range(9)]; ck('J1 order',all((w is None and (g or 'unconnected').startswith('unconnected')) or w==g for w,g in zip(want,got)),got)
print('--- THVD1406 auto-direction'); exact('RS_EN','U4.2 U4.3 R61.2'); ck('R61 to +3V3',at[('R61','1')]=='+3V3'); exact('RS485_RX','U4.1 U2.27 R62.2'); exact('RS485_TX','U4.4 U2.28 R63.2')
print('--- inputs'); exact('PULSE','U2.6 R112.2 C35.1'); exact('PLS_N','R111.2 R110.2 D37.3 R112.1'); exact('PLS_T','J3.5 D35.1 R111.1'); ck('D37 clamps',(at[('D37','1')],at[('D37','2')])==('GND','+3V3'))
for i in '1234': ck('DI%s blocking diode'%i,at[('D5'+i,'1')]=='DI%s_A'%i and at[('D5'+i,'2')]=='DI%s_S'%i)
ck('no TP on mains',not any(r.startswith('TP') for n in ('AC_L','AC_N','AC_LF','COM','COM_F','OUT1','OUT2','OUT3','OUT4') for r,_ in nets[n]))
print('--- isolation'); M={'AC_L','AC_N','AC_LF','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}; parts={r for n in M for r,_ in nets[n]}
br=sorted({r for (r,p),n in at.items() if r in parts and n not in M and not n.startswith('unconnected')}); ck('only isolators cross mains/SELV',br==['K1','K2','K3','K4','PS1'],br)
print('\nRESULT','FAIL '+str(bad) if bad else 'ALL PASS'); sys.exit(bool(bad))
