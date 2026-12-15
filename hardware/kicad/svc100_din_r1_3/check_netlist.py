#!/usr/bin/env python3
"""R1.3b netlist gate. Reads the netlist exported by KiCad (not the generator's data)."""
import sys, xml.etree.ElementTree as ET
f=sys.argv[1] if len(sys.argv)>1 else 'svc100_din_r1_3.net'
root=ET.parse(f); nets={n.get('name'):{(x.get('ref'),x.get('pin')) for x in n.iter('node')} for n in root.iter('net')}
val={c.get('ref'):c.findtext('value') for c in root.iter('comp')}; at={p:n for n,s in nets.items() for p in s}; bad=[]
def ck(name,ok,info=''):
    print(('PASS ' if ok else 'FAIL ')+name+(' '+str(info) if info!='' else '')); ok or bad.append(name)
def exact(net,pins): ck('net %-10s'%net, {p for p in nets.get(net,set()) if not p[0].startswith('TP')}=={tuple(p.split('.')) for p in pins.split()}, ' '.join(sorted('.'.join(p) for p in nets.get(net,[]))))
print('--- GPIO map (R1/R1.1 mapping unchanged; R1.3 ADDS GPIO12=RLY_ARM, GPIO39=PSU_SENSE input)')
ck('U2.14=RLY_ARM (GPIO12)',at.get(('U2','14'))=='RLY_ARM'); ck('U2.5=PSU_SENSE (GPIO39 input only)',at.get(('U2','5'))=='PSU_SENSE')
for p,n in {'37':'RLY1_CTRL','31':'RLY2_CTRL','30':'RLY3_CTRL','26':'RLY4_CTRL','13':'DI1','12':'DI2','11':'DI3','10':'DI4','28':'RS485_TX','27':'RS485_RX','33':'SDA','36':'SCL','16':'BTN_SET','6':'PULSE','24':'LED_STAT','25':'IO0','8':'ETH_SCLK','9':'ETH_MOSI','7':'ETH_MISO','29':'ETH_CS','4':'ETH_INT','23':'ETH_RST','3':'EN'}.items(): ck('U2.%s=%s'%(p,n),at.get(('U2',p))==n)
print('--- EVT-R4 modular LAN: switched rail, Ioff barrier, keyed J9 (on-board W5500/RJ45 removed)')
ck('no on-board W5500 / RJ45 / 25 MHz crystal (U6, J4, Y1 absent)',not any(r in val for r in ('U6','J4','Y1')))
exact('LAN_3V3','U17.6 U17.5 C61.1 U18.14 C63.1 R126.1 R122.1 J9.1 J9.13'); exact('LAN_CT','U17.4 C62.1')
ck('U17 TPS22918 VIN=+3V3 GND ON=PSU_SENSE',at[('U17','1')]=='+3V3' and at[('U17','2')]=='GND' and at[('U17','3')]=='PSU_SENSE')
exact('ETH_SCLK','U2.8 U18.2'); exact('ETH_MOSI','U2.9 U18.5'); exact('ETH_CS','U2.29 U18.9 R121.2'); exact('ETH_RST','U2.23 U18.12 R123.1')
exact('LAN_SCLK_B','U18.3 R124.1'); exact('LAN_SCLK','R124.2 J9.3'); exact('LAN_MOSI_B','U18.6 R125.1'); exact('LAN_MOSI','R125.2 J9.5')
exact('LAN_CS','U18.8 R126.2 J9.9'); exact('LAN_RST','U18.11 R127.1 J9.12')
exact('ETH_MISO','U2.7 R132.1 J9.7'); exact('ETH_INT','U2.4 R122.2 J9.11')
ck('U18 all four OE tied GND (always enabled when LAN_3V3 present)',all(at[('U18',p)]=='GND' for p in ('1','4','10','13','7')))
ck('R121 ETH_CS pull-up goes to +3V3 (not LAN_3V3: no backfeed path)',at[('R121','1')]=='+3V3')
ck('no ESP32-driven net (ETH_SCLK/MOSI/CS/RST) reaches J9 directly',not any(at.get(('J9',str(p))) in ('ETH_SCLK','ETH_MOSI','ETH_CS','ETH_RST') for p in range(1,17)))
ck('J9 GND on 2,4,6,8,10,14',all(at[('J9',str(p))]=='GND' for p in (2,4,6,8,10,14)))
ck('J9 15/16 not connected',all(at.get(('J9',p),'unconnected').startswith('unconnected') for p in ('15','16')))
ck('R123 4.7k pull-DOWN: module in reset at cold boot',at[('R123','2')]=='GND' and val['R123']=='4.7k')
print('--- relay inhibit')
exact('EN','U2.3 R50.2 C22.1 Q5.3 U7.2 Q7.1 U16.3'); exact('RLY_INH','Q7.3 R6.2 Q8.1'); exact('RLY_INH_A','Q7.2 Q10.3')
print('--- RELAY_ARM retriggerable monostable (R1.3)'); exact('RLY_ARM','U2.14 R7.1 R8.1'); ck('R8 10k pull-down keeps GPIO12 strap low',at[('R8','2')]=='GND' and val['R8']=='10k'); exact('ARM_B','R7.2 U16.2')
ck('U16 A (pin1) = GND: only B rising edge triggers',at[('U16','1')]=='GND'); ck('U16 CLR (pin3) = EN',at[('U16','3')]=='EN'); ck('U16 VCC/GND',at[('U16','8')]=='+3V3' and at[('U16','4')]=='GND')
exact('ARM_RC','U16.7 R16.2 C13.1'); exact('ARM_CX','U16.6 C13.2'); ck('R16 to +3V3 (Rext >= 1k)',at[('R16','1')]=='+3V3'); exact('ARM_Q','U16.5 R9.1 Q10.1'); ck('R9 Q10 gate pull-down',at[('R9','2')]=='GND')
ck('Q10 source GND',at[('Q10','2')]=='GND'); ck('charge pump removed (C14, D38 absent)',not {'C14','D38'}&set(val)); ck('no DC path GPIO12 -> Q10 gate except through U16 logic',{r for r,_ in nets['ARM_B']}=={'R7','U16'})
ck('RLY_INH reaches GND only through Q7 then Q10',at[('Q7','2')]=='RLY_INH_A' and not any(n=='GND' for (r,p),n in at.items() if r=='Q7'))
exact('RLY_5V','Q8.3 K1.A1 K2.A1 K3.A1 K4.A1 D11.1 D12.1 D13.1 D14.1')
for i in '1234': exact('GATE'+i,'Q%s.1 R%s0.2 R%s1.1'%(i,i,i)); ck('R%s1 4.7k to GND'%i,val['R%s1'%i]=='4.7k' and at[('R%s1'%i,'2')]=='GND'); ck('EVT-R3: no on-board MOV on OUT%s (external coil suppression)'%i,not any(r.startswith('RV') for r,_ in nets['OUT'+i]))
hm=[at[('J6',str(i))] for i in range(1,11)]; ck('HMI order',hm[5]=='GND' and all(x.startswith('RLY') for x in hm[6:]),hm)
ck('HMI J6/J7 same pinout',[x.replace('LED_STAT','STAT').replace('BTN_SET','BTN').replace('RLY','R').replace('_CTRL','').replace('+','') for x in hm]==[at[('J7',str(i))][2:] for i in range(1,11)])
print('--- 5V / USB'); exact('USB_EN','U8.3 R4.2 Q9.3'); exact('PSU_OK','U9.2 R5.2 Q9.1 R12.1'); exact('PSU_SENSE','U2.5 R12.2 R13.1 C15.1 U17.3'); exact('VBUS_SN','R15.2 C16.1'); exact('ILIM','U8.5 R3.1')
ck('C1 on PSU rail, not USB side',at[('C1','1')]=='+5V_PSU'); ck('VBUS->+5V only through U8',{r for r,_ in nets['VBUS']}&{r for r,_ in nets['+5V']}=={'U8'})
print('--- factory test points'); tp={n for n,s in nets.items() if any(r.startswith('TP') for r,_ in s)}
need='RLY_ARM ARM_Q PSU_SENSE PULSE +5V_PSU +5V +3V3 GND EN IO0 U0TXD U0RXD RS485_TX RS485_RX RS_A RS_B RLY_5V RLY_INH GATE1 GATE2 GATE3 GATE4 COIL1 COIL2 COIL3 COIL4'.split(); ck('TP nets present',set(need)<=tp,len(tp))
print('--- J1 left-to-right (rot 180): L - N - COM 1 2 3 4'); want=['AC_L',None,'AC_N',None,'COM','OUT1','OUT2','OUT3','OUT4']; got=[at.get(('J1',str(9-i))) for i in range(9)]; ck('J1 order',all((w is None and (g or 'unconnected').startswith('unconnected')) or w==g for w,g in zip(want,got)),got)
print('--- THVD1406 auto-direction'); exact('RS_EN','U4.2 U4.3 R61.2'); ck('R61 to +3V3',at[('R61','1')]=='+3V3'); exact('RS485_RX','U4.1 U2.27 R62.2'); exact('RS485_TX','U4.4 U2.28 R63.2')
print('--- inputs'); exact('PULSE','U2.6 R112.2 C35.1'); exact('PLS_N','U15.4 R110.2 R112.1'); exact('PLS_T','J3.5 D35.1 R114.2'); exact('PLS_C','U15.2 R113.2 R114.1 D65.1'); exact('PLS_A','U15.1 D55.1 R113.1'); ck('D65 clamp anode GND',at[('D65','2')]=='GND'); exact('PLS_S','R111.2 D55.2')
ck('D55 blocks terminal -> +5V (K=PLS_A, A=PLS_S)',at[('D55','1')]=='PLS_A' and at[('D55','2')]=='PLS_S'); ck('K1 is NOT flagged dnp (self-test of the dnp check)',not any(p.get('name','').lower()=='dnp' for c_ in root.iter('comp') if c_.get('ref')=='K1' for p in c_.iter('property')))
ck('R111 330R fed from +5V, R113 4.7k shunt, D65 PMEG6010CEJ',at[('R111','1')]=='+5V' and val['R111']=='330R' and val['R113']=='4.7k' and val['D65']=='PMEG6010CEJ'); ck('R114 2512 series to terminal',val['R114'].startswith('2.2k')); ck('U15 emitter GND',at[('U15','3')]=='GND'); ck('D37 removed','D37' not in val)
def reach(start,stop):   # conductive walk through 2-pin passives/diodes only; optos, ICs and FETs do not conduct
    seen={start}; todo=[start]
    while todo:
        n=todo.pop()
        for r,p in nets[n]:
            if r[0] in 'RDLF' and r[:2] not in('RV',) and not r.startswith('FB') or r.startswith('FB'):
                for (r2,p2),n2 in at.items():
                    if r2==r and n2 not in seen and n2 not in stop: seen.add(n2); todo.append(n2)
    return seen
w=reach('PLS_T',{'GND'}); ck('J3.5 has no R/D/L/F path to +3V3',('+3V3' not in w),sorted(w))
for i in '1234':
    w=reach('DI%s_T'%i,{'GND'}); ck('J3.%s has no R/D/L/F path to +3V3'%i,'+3V3' not in w)
ck('EVT-R3: RV2-RV5 removed, only RV1 (TMOV) remains on the mains',sorted(r for r in val if r.startswith('RV'))==['RV1'])
for i in '1234':
    ck('DI%s blocking diode'%i,at[('D5'+i,'1')]=='DI%s_A'%i and at[('D5'+i,'2')]=='DI%s_S'%i); b=int(i)*10+60
    exact('DI%s_T'%i,'J3.%s D3%s.1 R%d.2'%(i,i,b+3)); exact('DI%s_C'%i,'U1%s.2 R%d.2 R%d.1 D6%s.1'%(i,b+2,b+3,i)); ck('D6%s clamp anode GND'%i,at[('D6'+i,'2')]=='GND'); ck('R%d 2.2k series'%(b+3),val['R%d'%(b+3)].startswith('2.2k')); ck('R%d 47k pull-up'%(b+1),val['R%d'%(b+1)]=='47k'); ck('R%d 4.7k LED shunt, R%d 330R feed (R1.3a)'%(b+2,b),val['R%d'%(b+2)]=='4.7k' and val['R%d'%b]=='330R'); ck('D6%s PMEG6010CEJ SOD-323F'%i,val['D6'+i]=='PMEG6010CEJ')
for n in ('PLS_C','DI1_C','DI2_C','DI3_C','DI4_C'):
    ck('%s: no direct rail connection (only opto LED, shunt, series R, clamp)'%n,not ({'+5V','+3V3'}&{at.get(x) for x in nets[n]}))
ck('F5 field supply from +5V_PSU (off in USB-only mode)',at[('F5','1')]=='+5V_PSU' and at[('F5','2')]=='+5V_FIELD'); ck('USB-only: +5V reaches +5V_PSU only through D1 (anode +5V_PSU)',{r for r,_ in nets['+5V']}&{r for r,_ in nets['+5V_PSU']}=={'D1'} and at[('D1','2')]=='+5V_PSU')
ck('no TP on mains',not any(r.startswith('TP') for n in ('AC_L','AC_N','AC_LF','COM','COM_F','OUT1','OUT2','OUT3','OUT4') for r,_ in nets[n]))
print('--- isolation'); M={'AC_L','AC_N','AC_LF','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}; parts={r for n in M for r,_ in nets[n]}
br=sorted({r for (r,p),n in at.items() if r in parts and n not in M and not n.startswith('unconnected')}); ck('only isolators cross mains/SELV',br==['K1','K2','K3','K4','PS1'],br)
# RD-30: DNP rail clamp D39 (D37/D38 refs retired earlier), anode GND, cathode +5V (pin 1 = K, pin 2 = A as for D1/B340A)
d39={n for n,ps in nets.items() for p in ps if p[0]=='D39'}
ck('D39 DNP clamp K=+5V A=GND', ('D39','1') in nets.get('+5V',set()) and ('D39','2') in nets.get('GND',set()), str(sorted(d39)))

print('\nRESULT','FAIL '+str(bad) if bad else 'ALL PASS'); sys.exit(bool(bad))
