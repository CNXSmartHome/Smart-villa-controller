#!/usr/bin/env python3
"""SVC-100 EVT-R4b LAN module adapter (WIZ850io / WIZ820io-footprint modules) - generated from the SVC-100 generator helpers.
Single source of truth for parts/nets. Re-run: python3 gen_schematic.py
Emits root + sheets/*.kicad_sch, svc_din.kicad_sym, sym-lib-table, BOM csv, net report.
Relay / DI / RS485 / I2C / button GPIOs are identical to firmware profile pcsf_ctrl_v12."""
import uuid, os, csv, json, collections, re
NS=uuid.UUID('5c100d14-0000-4000-8000-000000000001'); _n=[0]
def U():
    _n[0]+=1; return str(uuid.uuid5(NS,str(_n[0])))
HERE=os.path.dirname(os.path.abspath(__file__)); PROJ='svc100_lan_adapter'
f=lambda v:('%.4f'%v).rstrip('0').rstrip('.') or '0'
P,I,O,B,PI,PO,OC='passive input output bidirectional power_in power_out open_collector'.split()
two=lambda a,b:('v',[(a[0],a[1],0,3.81,P),(b[0],b[1],0,-3.81,P)],3.0,5.08)
def ic(hw,L,R):
    n=max(len(L),len(R)); top=((n-1)//2)*2.54
    ps=[(a,b,-hw,top-i*2.54,t) for i,(a,b,t) in enumerate(L)]+[(a,b,hw,top-i*2.54,t) for i,(a,b,t) in enumerate(R)]
    return ('h',ps,2*hw-5.08,n*2.54+2.54)
def hdr(n,names=None): return ic(7.62,[(str(i+1),(names or {}).get(i+1,str(i+1)),P) for i in range(n)],[])
S={
'R':two(('1','~'),('2','~')),'C':two(('1','~'),('2','~')),'CP':two(('1','+'),('2','-')),
'L':two(('1','~'),('2','~')),'FB':two(('1','~'),('2','~')),'FUSE':two(('1','~'),('2','~')),'MOV':two(('1','~'),('2','~')),
'D':two(('1','K'),('2','A')),'LED':two(('1','K'),('2','A')),'TVS':two(('1','~'),('2','~')),'SW':two(('1','~'),('2','~')),
'FLAG':('v',[('1','pwr',0,0,PO)],0,0),'TP':('v',[('1','1',0,0,P)],0,0),
'NMOS':ic(7.62,[('1','G',I)],[('3','D',P),('2','S',P)]),'NPN':ic(7.62,[('1','B',I)],[('3','C',P),('2','E',P)]),
'PMOS':ic(7.62,[('1','G',I)],[('2','S',P),('3','D',P)]),'SUPER':ic(10.16,[('3','VDD',PI),('1','GND',PI)],[('2','~{RESET}',OC)]),
'USBSW':ic(10.16,[('1','IN',PI),('3','EN',I),('2','GND',PI)],[('6','OUT',PO),('4','~{FLT}',OC),('5','ILIM',P)]),'DUALD':ic(7.62,[('1','A',P)],[('3','COM',P),('2','K',P)]),
'MONO':ic(10.16,[('8','VCC',PI),('1','~{A}',I),('2','B',I),('3','~{CLR}',I),('4','GND',PI)],[('5','Q',O),('7','Rext/Cext',P),('6','Cext',P)]),
'RELAY':ic(10.16,[('A1','COIL',P),('A2','COIL',P)],[('13','COM',P),('14','NO',P)]),
'OPTO':ic(10.16,[('1','A',P),('2','K',P)],[('4','C',P),('3','E',P)]),
'ACDC':ic(12.7,[('2','AC/L',PI),('1','AC/N',PI)],[('4','+Vo',PO),('3','-Vo',PO)]),
'BUCK':ic(10.16,[('3','VIN',PI),('2','EN',I),('4','GND',PI)],[('5','SW',O),('6','BST',P),('1','FB',I)]),
'XCVR':ic(10.16,[('1','R',O),('2','~{RE}',I),('3','~{SHDN}',I),('4','D',I)],[('8','VCC',PI),('7','B',B),('6','A',B),('5','GND',PI)]),
'ESD3':ic(7.62,[('1','IO1',P),('2','IO2',P)],[('3','GND',P)]),
'USBESD':ic(10.16,[('1','IO1',P),('2','GND',P),('3','IO2',P)],[('6','IO1',P),('5','VBUS',P),('4','IO2',P)]),
'RTC':ic(10.16,[('8','SCL',I),('7','SDA',B),('4','~{RST}',B),('6','VBAT',PI)],[('2','VCC',PI),('1','32K',OC),('3','~{INT}',OC),('5','GND',PI)]),
'XTAL':ic(7.62,[('1','X1',P),('2','G',P)],[('3','X2',P),('4','G',P)]),
'CH340C':ic(12.7,[('16','VCC',PI),('4','V3',P),('5','UD+',B),('6','UD-',B),('15','R232',I),('1','GND',PI),('7','NC',P),('8','NC',P)],
 [('2','TXD',O),('3','RXD',I),('13','~{DTR}',O),('14','~{RTS}',O),('9','~{CTS}',I),('10','~{DSR}',I),('11','~{RI}',I),('12','~{DCD}',I)]),
'USBC':ic(10.16,[('A4','VBUS',P),('A9','VBUS',P),('B4','VBUS',P),('B9','VBUS',P),('A5','CC1',B),('B5','CC2',B),('A1','GND',P),('A12','GND',P),('B1','GND',P),('B12','GND',P)],
 [('A6','D+',B),('B6','D+',B),('A7','D-',B),('B7','D-',B),('A8','SBU1',P),('B8','SBU2',P),('SH','SH',P)]),
'ESP32':ic(17.78,[('2','3V3',PI),('3','EN',I),('25','IO0',B),('35','TXD0',B),('34','RXD0',B),('4','IO36',I),('5','IO39',I),('6','IO34',I),('7','IO35',I),('8','IO32',B),('9','IO33',B),('24','IO2',B),('29','IO5',B),('14','IO12',B),('23','IO15',B),('1','GND',PI),('15','GND',PI),('38','GND',PI),('39','EP',PI)],
 [('37','IO23',B),('31','IO19',B),('30','IO18',B),('26','IO4',B),('13','IO14',B),('12','IO27',B),('11','IO26',B),('10','IO25',B),('28','IO17',B),('27','IO16',B),('33','IO21',B),('36','IO22',B),('16','IO13',B)]),
'W5500':ic(15.24,[('28','VDD',PI)]+[(x,'AVDD',PI) for x in ('4','8','11','15','17','21')]+[('32','~{SCS}',I),('33','SCLK',I),('34','MISO',O),('35','MOSI',I),('36','~{INT}',O),('37','~{RST}',I),('30','XI',I),('31','XO',O),('10','EXRES1',P),('20','TOCAP',P),('22','1V2O',P),('18','VBG',P),('45','PMODE0',I),('44','PMODE1',I),('43','PMODE2',I)],
 [('2','TXP',O),('1','TXN',O),('6','RXP',I),('5','RXN',I),('24','SPDLED',O),('25','LINKLED',O),('26','DUPLED',O),('27','ACTLED',O),('29','GND',PI)]+[(x,'AGND',PI) for x in ('3','9','14','16','19','48')]+[(x,'RSVD',I) for x in ('23','38','39','40','41','42')]),
'RJ45':ic(10.16,[('1','TD+',P),('2','TD-',P),('4','TCT',P),('3','RD+',P),('6','RD-',P),('5','RCT',P)],[('8','CHS',P),('SH','SH',P),('9','LED',P),('10','LED',P),('11','LED',P),('12','LED',P),('7','NC',P)]),
}
for n in (3,8,9,10): S['J%d'%n]=hdr(n)
PREF=dict(R='R',C='C',CP='C',L='L',FB='FB',FUSE='F',MOV='RV',D='D',LED='D',TVS='D',SW='SW',FLAG='#FLG',TP='TP',NMOS='Q',NPN='Q',PMOS='Q',DUALD='D',RELAY='K',OPTO='U',ACDC='PS',XTAL='Y',USBC='J',RJ45='J')
R6,C6='Resistor_SMD:R_0603_1608Metric','Capacitor_SMD:C_0603_1608Metric'
C8,C12='Capacitor_SMD:C_0805_2012Metric','Capacitor_SMD:C_1206_3216Metric'
SO8='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'; S23='Package_TO_SOT_SMD:SOT-23'; LD='LED_SMD:LED_0805_2012Metric'
JST='Connector_JST:JST_PH_B10B-PH-K_1x10_P2.00mm_Vertical'
MPN={('470uF 10V 105C','Capacitor_SMD:CP_Elec_8x10.5'):'Panasonic EEE-FK1A471P',('100uF 16V 105C','Capacitor_SMD:CP_Elec_6.3x5.8'):'Panasonic EEE-FK1C101P',
('22uF 25V',C12):'Murata GRM31CR61E226KE15L',('22uF 10V',C12):'Murata GRM31CR71A226KE15L',('10uF 25V',C12):'Murata GRM31CR71E106KA12L',('10uF',C8):'Murata GRM21BR71A106KE51L',
('100nF',C6):'Murata GRM188R71H104KA93D',('1uF 25V',C6):'Murata GRM188R61E105KA12D',('1uF',C6):'Murata GRM188R61E105KA12D',('4.7uF',C6):'Murata GRM188R61A475KE15D',('2.2uF',C6):'Murata GRM188R61A225KE34D',
('10nF',C6):'Murata GRM188R71H103KA01D',('22nF',C6):'Murata GRM188R71H223KA01D',('6.8nF',C6):'Murata GRM188R71H682KA01D',('27pF C0G',C6):'Murata GRM1885C1H270JA01D',
('120R@100MHz','Inductor_SMD:L_0603_1608Metric'):'Murata BLM18PG121SN1D',('MMBT3904',S23):'Diodes MMBT3904-7-F',('BOOT','Button_Switch_SMD:SW_SPST_B3U-1000P'):'Omron B3U-1000P',('SET','Button_Switch_SMD:SW_SPST_B3U-1000P'):'Omron B3U-1000P',
('HMI cable',JST):'JST B10B-PH-K-S',('TERM jumper','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical'):'Wurth 61300211121',
('PWR green',LD):'Wurth 150080VS75000',('NET blue',LD):'Wurth 150080BS75000',('R1 amber',LD):'Wurth 150080AS75000',('R2 amber',LD):'Wurth 150080AS75000',('R3 amber',LD):'Wurth 150080AS75000',('R4 amber',LD):'Wurth 150080AS75000'}
sheets=[]; cur=None; cnt=collections.Counter()
def sheet(n,t): sheets.append(dict(name=n,title=t,groups=[]))
def group(t): sheets[-1]['groups'].append((t,[]))
def a(ref,sym,val,fp,*nets,dnp=False,mpn='',var='BASE',**kw):
    mpn=mpn or MPN.get((val,fp),'')
    pins=[p[0] for p in S[sym][1]]
    m=dict(zip(pins,nets)) if nets else {}
    m.update({k.lstrip('_'):v for k,v in kw.items()})
    bad=set(m)-set(pins); assert not bad,(ref,bad)
    sheets[-1]['groups'][-1][1].append(dict(ref=ref,sym=sym,val=val,fp=fp,nets=m,dnp=dnp,mpn=mpn,var=var))
def ymp(v,sz='0603'):
    q=v.split()[0].replace('k','K')
    if q=='0R': return 'Yageo RC%sJR-070RL'%sz
    m=re.match(r'(\d+)(?:\.(\d+))?([RKM])$',q); return 'Yageo RC%sFR-07%s%s%sL'%(sz,m[1],m[3],(m[2] or '').rstrip('0'))
R=lambda r,v,x,y,**k:a(r,'R',v,R6,x,y,**{'mpn':ymp(v),**k})
C=lambda r,v,x,y='GND',fp=C6,**k:a(r,'C',v,fp,x,y,**k)
flg=lambda n,net:a('#FLG%02d'%n,'FLAG','PWR_FLAG','',net)

S['LAN16']=hdr(16); S['SOCK6']=hdr(6)
sheet('01_LAN_ADAPTER','LAN module adapter: 16-way IDC ribbon from SVC-100 J9 -> WIZ850io J1/J2 (WIZ820io footprint). NOT FOR FAB until module row pitch is measured (M).')
group('Ribbon input - same keyed box header as J9 on the main PCB, straight-through 1:1 IDC cable')
a('J1','LAN16','LAN EXP 2x8 1.27mm keyed','svc_din:Header_2x08_P1.27mm_Shrouded_Vertical_Amphenol_20021511-00016T4LF','LAN_3V3','GND','LAN_SCLK','GND','LAN_MOSI','GND','ETH_MISO','GND','LAN_CS','GND','ETH_INT','LAN_RST','LAN_3V3','GND',None,None,mpn='Amphenol 20021511-00016T4LF')
group('Module sockets (WIZnet WIZ850io pin description; USR-ES1 only claimed WIZ820io-compatible: verify M)')
a('J2','SOCK6','WIZ J1 (SPI)','Connector_PinSocket_2.54mm:PinSocket_1x06_P2.54mm_Vertical','GND','GND','LAN_MOSI','LAN_SCLK','LAN_CS','ETH_INT',mpn='Wurth 61300611821')
a('J3','SOCK6','WIZ J2 (PWR/CTRL)','Connector_PinSocket_2.54mm:PinSocket_1x06_P2.54mm_Vertical','GND','LAN_3V3','LAN_3V3',None,'LAN_RST','ETH_MISO',mpn='Wurth 61300611821')
group('Local decoupling at the module (ribbon inductance; module IDD 141 mA typ)')
C('C1','10uF','LAN_3V3',fp=C8); C('C2','100nF','LAN_3V3')
flg(1,'LAN_3V3'); flg(2,'GND')

# ============ emit
LF=lambda f_:('svc_din:'+f_.split(':')[1]) if f_ else ''
def gfx(n):
    s='(stroke (width 0.2) (type default)) (fill (type %s))'
    L=lambda *p,fill='none':'(polyline (pts %s) %s)\n'%(' '.join('(xy %s %s)'%(f(x),f(y)) for x,y in p),s%fill)
    if n=='C': return L((-1.6,.5),(1.6,.5))+L((-1.6,-.5),(1.6,-.5))+L((0,.5),(0,1.4))+L((0,-.5),(0,-1.4))
    if n=='CP': return L((-1.6,.5),(1.6,.5))+L((-1.6,-.1),(-1.6,-.6),(1.6,-.6),(1.6,-.1))+L((0,.5),(0,1.4))+L((0,-.6),(0,-1.4))+L((1.1,1.2),(1.9,1.2))+L((1.5,.8),(1.5,1.6))
    if n in('D','LED'): 
        g=L((-1.2,.9),(1.2,.9))+L((0,.9),(-1.2,-.9),(1.2,-.9),(0,.9),fill='outline')+L((0,.9),(0,1.4))+L((0,-.9),(0,-1.4))
        return g+(L((1.6,.2),(2.6,1.2)) if n=='LED' else '')
    if n=='TVS': return L((-1,1.2),(1,1.2),(-1,-1.2),(1,-1.2),(-1,1.2))
    if n in('L','FB'): return '(rectangle (start -0.9 1.4) (end 0.9 -1.4) %s)\n'%(s%'outline')
    if n=='FUSE': return '(rectangle (start -0.9 1.4) (end 0.9 -1.4) %s)\n'%(s%'none')+L((0,1.4),(0,-1.4))
    if n=='MOV': return '(rectangle (start -0.9 1.4) (end 0.9 -1.4) %s)\n'%(s%'none')+L((-1.8,-1.4),(1.8,1.4))
    if n=='SW': return L((0,-1.4),(1.3,1.2))
    if n=='TP': return '(circle (center 0 1.3) (radius 0.6) %s)\n'%(s%'none')+L((0,0),(0,.7))
    if n=='FLAG': return L((0,0),(0,1),(-1,1.8),(0,2.6),(1,1.8),(0,1))
    if n=='R': return '(rectangle (start -0.9 1.4) (end 0.9 -1.4) %s)\n'%(s%'none')
    k,ps,w,h=S[n]; ys=[p[3] for p in ps]
    return '(rectangle (start %s %s) (end %s %s) %s)\n'%(f(-w/2),f(max(ys)+2.54),f(w/2),f(min(ys)-2.54),(s%'background').replace('0.2','0.254'))
def symdef(n,pre):
    k,ps,w,h=S[n]; hide='(pin_numbers hide) (pin_names (offset 0) hide)' if k=='v' else '(pin_names (offset 0.8))'
    o='(symbol "%s%s" %s (exclude_from_sim no) (in_bom %s) (on_board %s)\n'%(pre,n,hide,*(('no','no') if n=='FLAG' else ('yes','yes')))
    e='(effects (font (size 1.27 1.27))%s)'
    for q,v,hd in (('Reference',PREF.get(n,'#FLG' if n=='FLAG' else ('J' if n[0]=='J' else 'U')),''),('Value',n,''),('Footprint','',' hide'),('Datasheet','',' hide')):
        o+=' (property "%s" "%s" (at 0 0 0) %s)\n'%(q,v,e%hd)
    o+=' (symbol "%s_0_1"\n%s )\n (symbol "%s_1_1"\n'%(n,gfx(n),n)
    for num,nm,x,y,t in ps:
        if k=='v': ln=0 if x==0 and y==0 else 2.41; ang=270 if y>0 else 90
        else: ln=2.54; ang=0 if x<0 else 180
        o+='  (pin %s line (at %s %s %d) (length %s) (name "%s" (effects (font (size 1.1 1.1)))) (number "%s" (effects (font (size 1 1)))))\n'%(t,f(x),f(y),ang,f(ln),nm,num)
    return o+' ))\n'
root=U(); allnets=collections.defaultdict(list); bom=collections.OrderedDict(); refs=collections.Counter()
g=lambda v:round(v/2.54)*2.54
for s in sheets: s['uuid']=U()
for si,s in enumerate(sheets):
    body=''; used=[]; X0,Y0=20.32,30.48; W=405; gx,gy,rowh=X0,Y0,0
    for title,comps in s['groups']:
        # flow layout inside the group
        x=y=0; rh=0; maxw=0; pos=[]; lim=250 if len(comps)>7 else 125
        for c in comps:
            k,ps,w,h=S[c['sym']]
            if k=='v': cw,up,dn,ox=27.94,10.16,10.16,5.08
            else:
                hw=max(abs(p[2]) for p in ps); ll=max([len(c['nets'].get(p[0]) or '') for p in ps if p[2]<0]+[0]); rl=max([len(c['nets'].get(p[0]) or '') for p in ps if p[2]>0]+[0])
                ox=hw+ll*1.25+6; cw=ox+hw+rl*1.25+8; ys=[p[3] for p in ps]; up=max(ys)+10.16; dn=-min(ys)+10.16
            if x and x+cw>lim: x=0; y+=rh; rh=0
            pos.append((c,x+ox,y,up)); x+=cw; rh=max(rh,up+dn); maxw=max(maxw,x)
        gh=y+rh+7.62; gw=max(maxw,len(title)*2.0+6)
        if gx+gw>W and gx>X0: gx=X0; gy+=rowh+7.62; rowh=0
        # align within row: use per-row max 'up'
        rows=collections.defaultdict(float)
        for c,px,py,up in pos: rows[py]=max(rows[py],up)
        body+='(rectangle (start %s %s) (end %s %s) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid "%s"))\n'%(f(gx),f(gy),f(gx+gw),f(gy+gh),U())
        body+='(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size 2 2) bold) (justify left bottom)) (uuid "%s"))\n'%(title,f(gx+2),f(gy+4.5),U())
        for c,px,py,up in pos:
            k,ps,w,h=S[c['sym']]; n=c['sym']; used.append(n); cx,cy=g(gx+px),g(gy+6+py+rows[py]); refs[c['ref']]+=1
            flag=n=='FLAG'; e='(effects (font (size 1.27 1.27))%s)'
            body+='(symbol (lib_id "svc_din:%s") (at %s %s 0) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp %s) (uuid "%s")\n'%(n,f(cx),f(cy),*(('no','no') if flag else ('yes','yes')),'yes' if c['dnp'] else 'no',U())
            if k=='v': rx,ry,vx,vy,j=cx+2.6,cy-1.1,cx+2.6,cy+1.1,' (justify left)'
            else:
                ys=[p[3] for p in ps]; rx,ry,vx,vy,j=cx,cy-max(ys)-5.6,cx,cy-max(ys)-3.6,''
            if n=='TP': rx,ry,j=cx+1.2,cy-2.2,' (justify left)'
            body+=' (property "Reference" "%s" (at %s %s 0) %s)\n'%(c['ref'],f(rx),f(ry),e%(' hide' if flag else j))
            body+=' (property "Value" "%s" (at %s %s 0) %s)\n'%(c['val'],f(vx),f(vy),e%(' hide' if flag or n=='TP' else j))
            for q,v in (('Footprint',LF(c['fp'])),('Datasheet',''),('MPN',c['mpn'])): body+=' (property "%s" "%s" (at %s %s 0) %s)\n'%(q,v,f(cx),f(cy),e%' hide')
            for p in ps: body+=' (pin "%s" (uuid "%s"))\n'%(p[0],U())
            body+=' (instances (project "%s" (path "/%s/%s" (reference "%s") (unit 1)))))\n'%(PROJ,root,s['uuid'],c['ref'])
            for num,nm,lx,ly,t in ps:
                X,Y=cx+lx,cy-ly; net=c['nets'].get(num)
                if net is None: body+='(no_connect (at %s %s) (uuid "%s"))\n'%(f(X),f(Y),U()); continue
                if not flag: allnets[net].append(c['ref']+'.'+num)
                left=lx<0
                body+='(global_label "%s" (shape passive) (at %s %s %d) (fields_autoplaced yes) (effects (font (size 1.1 1.1)) (justify %s)) (uuid "%s") (property "Intersheetrefs" "${INTERSHEET_REFS}" (at 0 0 0) (effects (font (size 1 1)) hide)))\n'%(net,f(X),f(Y),180 if left else 0,'right' if left else 'left',U())
            if not flag and n!='TP':
                key=(c['val'],c['fp'],c['dnp'],c['mpn']); bom.setdefault(key,[]).append(c['ref'])
        gx+=gw+7.62; rowh=max(rowh,gh)
    s['bottom']=gy+rowh
    out='(kicad_sch (version 20231120) (generator "svc100_din_gen") (generator_version "8.0") (uuid "%s") (paper "%s")\n(title_block (title "SVC-100 DIN EVT-R4 MODULAR TRIAL - %s") (date "2026-12-15") (rev "EVT-R4 MODULAR TRIAL") (company "CNX Smart Solutions Co., Ltd.") (comment 1 "%s"))\n(lib_symbols\n'%(s['uuid'],'A2' if s['bottom']>280 else 'A3',s['name'],s['title'])
    for n in sorted(set(used)): out+=symdef(n,'svc_din:')
    out+=')\n'+body+')\n'
    open(os.path.join(HERE,'sheets',s['name']+'.kicad_sch'),'w').write(out)
r='(kicad_sch (version 20231120) (generator "svc100_din_gen") (generator_version "8.0") (uuid "%s") (paper "A4")\n(title_block (title "SVC-100 DIN R1.3b") (date "2026-12-15") (rev "EVT-R4 MODULAR TRIAL") (company "CNX Smart Solutions Co., Ltd."))\n(lib_symbols)\n'%root
for i,s in enumerate(sheets):
    x,y=25.4+(i%3)*83.82,45.72+(i//3)*50.8
    r+='(sheet (at %s %s) (size 63.5 25.4) (fields_autoplaced yes) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "%s") (property "Sheetname" "%s" (at %s %s 0) (effects (font (size 2 2)) (justify left bottom))) (property "Sheetfile" "sheets/%s.kicad_sch" (at %s %s 0) (effects (font (size 1.2 1.2)) (justify left top))) (instances (project "%s" (path "/%s" (page "%d")))))\n'%(f(x),f(y),s['uuid'],s['name'],f(x),f(y-1),s['name'],f(x),f(y+26.5),PROJ,root,i+2)
r+='(sheet_instances (path "/" (page "1"))))\n'
open(os.path.join(HERE,PROJ+'.kicad_sch'),'w').write(r)
open(os.path.join(HERE,'svc_din.kicad_sym'),'w').write('(kicad_symbol_lib (version 20231120) (generator "svc100_din_gen") (generator_version "8.0")\n'+''.join(symdef(n,'') for n in S)+')\n')
open(os.path.join(HERE,'fp-lib-table'),'w').write('(fp_lib_table\n (version 7)\n (lib (name "svc_din")(type "KiCad")(uri "${KIPRJMOD}/svc_din.pretty")(options "")(descr "SVC-100 DIN footprints"))\n)\n')
open(os.path.join(HERE,'sym-lib-table'),'w').write('(sym_lib_table\n (version 7)\n (lib (name "svc_din")(type "KiCad")(uri "${KIPRJMOD}/svc_din.kicad_sym")(options "")(descr "SVC-100 DIN R1.3b generated symbols"))\n)\n')
pro=os.path.join(HERE,PROJ+'.kicad_pro')
NC=lambda n,cl,tw:{"name":n,"clearance":cl,"track_width":tw,"via_diameter":0.8,"via_drill":0.4,"microvia_diameter":0.3,"microvia_drill":0.1,"diff_pair_width":0.2,"diff_pair_gap":0.25,"diff_pair_via_gap":0.25,"bus_width":12,"line_style":0,"wire_width":6,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)"}
PAT=[("MAINS_L",x) for x in ("AC_L","AC_LF")]+[("MAINS_N","AC_N")]+[("MAINS_SW",x) for x in ("COM","COM_F","OUT1","OUT2","OUT3","OUT4")]+[("POWER",x) for x in ("+5V","+5V_PSU","+3V3","+3V3A","VBUS","RLY_5V","GND","SW")]+[("FIELD",x) for x in ("485A","485B","RS_A","RS_B","PLS_T","DI?_T","+5V_FIELD")]
json.dump({"meta":{"filename":PROJ+".kicad_pro","version":3},"board":{},"sheets":[],"text_variables":{},"net_settings":{"meta":{"version":4},"classes":[NC("Default",0.2,0.2),NC("MAINS_L",3.2,1.0),NC("MAINS_N",3.2,1.0),NC("MAINS_SW",3.0,1.0),NC("POWER",0.2,0.5),NC("FIELD",0.3,0.3)],"net_colors":None,"netclass_assignments":None,"netclass_patterns":[{"netclass":c,"pattern":x} for c,x in PAT]}},open(pro,'w'),indent=1)
import itertools
rows=collections.OrderedDict()
for s_ in sheets:
    for _,cs in s_['groups']:
        for c in cs:
            if c['sym'] in('FLAG','TP'): continue
            rows.setdefault((c['val'],c['mpn'],LF(c['fp']),c['var'],'HMI' if s_['name'].startswith('06') else 'MAIN'),[]).append(c['ref'])
DS_={'Schurter 3403.0279.11','Littelfuse TMOV14RP300E','Littelfuse 1206L010/60WR','Murata GRM31CR71A226KE15L','Panasonic EEE-FK1A471P','Omron G5NB-1A4-EL-HA DC5','HanRun HR911105A','WCH CH340C','Mean Well IRM-10-5','WIZnet W5500','Diodes AP63203WU-7',
'Diodes B340A-13-F','Panasonic EEE-FK1C101P','TI TLV803MDBZR','TI TLV803SDBZR','AOS AO3400A','Lite-On LTV-817S-TA1-B','Nexperia PMEG6010CEJ,115','Nexperia 74LVC1G123DP,125','Coilcraft XAL4030-472MEC','Abracon ABM8G-25.000MHZ-18-D2Y-T','Littelfuse SMF28CA','Littelfuse SMAJ5.0A','TDK B72207S0301K101','Espressif ESP32-WROOM-32UE-N4','TI TPS2553DBVR','Phoenix Contact MKDS 1,5/ 9-5,08','TI THVD1406DR'}
OP_={'Johanson 202R18W102KV4E':'LISTED (legacy P/N; current catalogue P/N VPDD202W102K1GV001E)','AOS AO3401A':'LISTED (aggregator only)'}
EV=lambda m:'DATASHEET' if m in DS_ else OP_[m] if m in OP_ else 'LISTED (series ordering rule)' if m.startswith('Yageo RC0603FR') else 'LISTED'
# option SUPP (RV2-RV5) removed in EVT-R4 MODULAR TRIAL (external coil suppression, SD-5/SD-6)
FITS={'WIFI':{'BASE'},'LAN':{'BASE','LAN'},'WIFI-RTC':{'BASE','RTC'},'LAN-RTC':{'BASE','LAN','RTC'}}
with open(os.path.join(HERE,PROJ+'_bom.csv'),'w',newline='',encoding='utf-8-sig') as h:
    w=csv.writer(h); w.writerow(['Qty','References','Value','Manufacturer MPN','Footprint','PCB','Option','MPN evidence']+list(FITS))
    for (v,m,fp,va,pcb),rs in rows.items(): w.writerow([len(rs),' '.join(rs),v,m,fp,pcb,va,EV(m)]+[len(rs) if va in f_ else 0 for f_ in FITS.values()])
for n,f_ in FITS.items():
    with open(os.path.join(HERE,'bom',PROJ+'_bom_%s.csv'%n),'w',newline='',encoding='utf-8-sig') as h:
        w=csv.writer(h); w.writerow(['Qty','References','Value','Manufacturer MPN','Footprint','PCB'])
        for (v,m,fp,va,pcb),rs in rows.items():
            if va in f_: w.writerow([len(rs),' '.join(rs),v,m,fp,pcb])
print('missing MPN',[(k[0],v) for k,v in rows.items() if not k[1]]); print('fit count',{n:sum(len(v) for k,v in rows.items() if k[3] in f_) for n,f_ in FITS.items()})
dup=[k for k,v in refs.items() if v>1]; one={k:v for k,v in allnets.items() if len(v)<2}
print('sheets',[(s['name'],round(s['bottom'])) for s in sheets]); print('parts',sum(len(v) for v in rows.values()),'nets',len(allnets)); print('dup refs',dup); print('single-pin nets',one)
