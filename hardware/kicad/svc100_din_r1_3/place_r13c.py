#!/usr/bin/env python3
"""R1.3c PRELIMINARY placement - not a layout, no routing.
Anchors (30 parts): enclosure placement.json from the R1.2 mechanical check.
Other parts: packed close to a seed per schematic sheet on a 0.5 mm grid, courtyard + 0.25 mm spacing,
every pad >= 8.0 mm from every MAINS-net pad (reinforced layout value). Top side first; small SMD parts that do
not fit go to the bottom side (must avoid all through-hole pads). HMI board (sheet 06) = separate PCB, parked
below the outline. Output: positions written into svc100_din_r1_3.kicad_pcb and placement_r13c.txt."""
import re,json,math,xml.etree.ElementTree as ET,numpy as np
B='svc100_din_r1_3.kicad_pcb'; s=open(B).read()
FD=json.load(open('footprint_data.json')); PL=json.load(open('../../enclosure/svc100_din_r1_2/placement.json'))
CX,CY=100.0,82.5; W,H=100.0,85.0
MAINS={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
net=ET.parse('svc100_din_r1_3.net').getroot()
sheet={c.get('ref'):c.find('sheetpath').get('names').strip('/') for c in net.iter('comp')}
fpn={c.get('ref'):c.findtext('footprint') for c in net.iter('comp')}
pnet={(nd.get('ref'),nd.get('pin')):n.get('name') for n in net.iter('net') for nd in n.iter('node')}
def rot(x,y,a):
    t=math.radians(a); return x*math.cos(t)+y*math.sin(t), -x*math.sin(t)+y*math.cos(t)
def crt(ref,a,b=False):
    c=FD[fpn[ref]]['courtyard'] or ([-1.3,-1.3,1.3,1.3] if 'TestPoint' in fpn[ref] else [-1,-1,1,1])
    P=[rot(-x if b else x,y,a) for x in (c[0],c[2]) for y in (c[1],c[3])]
    return min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P)
def pads(ref,X,Y,a,b=False):
    out=[]
    for num,typ,shape,at,size,dr in FD[fpn[ref]]['pads']:
        px,py=rot(-at[0] if b else at[0],at[1],a); sx,sy=size; pa=(at[2] if len(at)>2 else 0)+a
        if round(pa)%180==90: sx,sy=sy,sx
        out.append((num,typ,X+px-sx/2,Y+py-sy/2,X+px+sx/2,Y+py+sy/2))
    return out
pos={}
ANCHOR_MOVE={**{'U%d'%(11+i):(26.1,-9.5-5.9*i) for i in range(4)},'U6':(37.5,-12)}  # R1.3c: W9.53 opto footprint is 1.9 mm wider (RD-18)
UNANCHOR={'U13','U14','U3','C8'}  # R1.3c: R1.2 anchors whose courtyards overlap (J4, C1) -> re-packed
for ref,(fp,x,y,r) in PL['place'].items():
    if ref in UNANCHOR: continue
    x,y=ANCHOR_MOVE.get(ref,(x,y)); pos[ref]=(CX+x,CY-y,r%360,False)
def bbox(r,p): c=crt(r,p[2],p[3]); return (p[0]+c[0]-.25,p[1]+c[1]-.25,p[0]+c[2]+.25,p[1]+c[3]+.25)
occT=[bbox(r,p) for r,p in pos.items()]; occB=[]
mp=[];
for r,p in pos.items():
    for num,typ,*bb in pads(r,*p):
        if pnet.get((r,num)) in MAINS: mp.append(bb)
        if typ!='smd': occB.append([bb[0]-.25,bb[1]-.25,bb[2]+.25,bb[3]+.25])
MPA=np.array(mp)
SEED={'01_POWER':(-10,-3),'02_RELAYS':(0,-6),'03_MCU_USB':(12,-31),'04_FIELD_IO':(2,-30),'05_LAN_OPTION':(36,-20)}
SEEDREF={'U15':(25,-33.1),'U16':(-6,-8),'U13':(22,-22),'U14':(22,-28),'U3':(-5,-15),'C8':(-5,-6)}
def small(r): c=crt(r,0); return (c[2]-c[0])*(c[3]-c[1])<30 and all(p[1]=='smd' for p in FD[fpn[r]]['pads'])
def fits(r,X,Y,a,b,O):
    c=crt(r,a,b); bb=(X+c[0]-.25,Y+c[1]-.25,X+c[2]+.25,Y+c[3]+.25)
    if bb[0]<CX-W/2+1 or bb[2]>CX+W/2-1 or bb[1]<CY-H/2+1 or bb[3]>CY+H/2-1: return None
    if len(O) and np.any((O[:,0]<bb[2])&(O[:,2]>bb[0])&(O[:,1]<bb[3])&(O[:,3]>bb[1])): return None
    near=MPA[(MPA[:,0]<bb[2]+8.5)&(MPA[:,2]>bb[0]-8.5)&(MPA[:,1]<bb[3]+8.5)&(MPA[:,3]>bb[1]-8.5)]
    if len(near):
        pp=np.array([p[2:] for p in pads(r,X,Y,a,b)])
        dx=np.maximum(np.maximum(near[None,:,0]-pp[:,None,2],pp[:,None,0]-near[None,:,2]),0)
        dy=np.maximum(np.maximum(near[None,:,1]-pp[:,None,3],pp[:,None,1]-near[None,:,3]),0)
        if np.min(np.hypot(dx,dy))<8.0: return None
    return bb
def search(r,X0,Y0,b,R):
    O=np.array(occB if b else occT)
    for k in range(R):
        for i in range(-k,k+1):
            for j in ((-k,k) if abs(i)!=k else range(-k,k+1)):
                for a in (0,90):
                    bb=fits(r,X0+i*.5,Y0+j*.5,a,b,O)
                    if bb: return (X0+i*.5,Y0+j*.5,a,b),bb
    return None,None
todo=[r for r in fpn if r not in pos and sheet[r]!='06_HMI_BOARD']
todo.sort(key=lambda r:-(lambda c:(c[2]-c[0])*(c[3]-c[1]))(crt(r,0)))
log=[]
for r in todo:
    if any(pnet.get((r,p[0])) in MAINS for p in FD[fpn[r]]['pads']): log.append(r+' has a MAINS pad but is not anchored')
    sx,sy=SEEDREF.get(r,SEED[sheet[r]]); X0,Y0=CX+sx,CY-sy
    p,bb=search(r,X0,Y0,False,24)
    if not p and small(r): p,bb=search(r,X0,Y0,True,40)
    if not p: p,bb=search(r,X0,Y0,False,170)
    if not p and small(r): p,bb=search(r,X0,Y0,True,170)
    if not p: log.append('NOT PLACED: '+r); continue
    pos[r]=p
    (occB if p[3] else occT).append(list(bb))
    if not p[3]:
        for num,typ,*q in pads(r,*p):
            if typ!='smd': occB.append([q[0]-.25,q[1]-.25,q[2]+.25,q[3]+.25])
hx=CX-40
for r in [r for r in fpn if sheet[r]=='06_HMI_BOARD']:
    c=crt(r,0); pos[r]=(hx-c[0],CY+H/2+12,0,False); hx+=c[2]-c[0]+1.5
# ---- write
FB={'F.Cu':'B.Cu','F.Mask':'B.Mask','F.Paste':'B.Paste','F.SilkS':'B.SilkS','F.Fab':'B.Fab','F.CrtYd':'B.CrtYd','F.Adhes':'B.Adhes'}
def setpos(m):
    blk=m.group(0); ref=re.search(r'\(property "Reference" "([^"]+)"',blk).group(1)
    if ref not in pos: return blk
    X,Y,a,b=pos[ref]
    head,body=blk.split('\n',1)
    body=re.sub(r'\A([\s\S]*?\n\t\t\(at )[-\d.]+ [-\d.]+(?: [-\d.]+)?\)',lambda q:q.group(1)+'%.3f %.3f %g)'%(X,Y,a),body,count=1)
    if b:
        body=re.sub(r'\(layer "(F\.\w+)"\)',lambda q:'(layer "%s")'%FB.get(q.group(1),q.group(1)),body,count=1)  # footprint layer
        body=re.sub(r'"(F\.(?:Cu|Mask|Paste|SilkS|Fab|CrtYd|Adhes))"',lambda q:'"%s"'%FB[q.group(1)],body)
        body=re.sub(r'\((start|end|center|mid|xy) ([-\d.]+) ([-\d.]+)\)',lambda q:'(%s %g %s)'%(q.group(1),-float(q.group(2)),q.group(3)),body)
    def padfix(q):
        x=float(q.group(2)); x=-x if b else x; ang=(float(q.group(4) or 0)*(-1 if b else 1)+a)%360
        return '%s(at %g %s %g)'%(q.group(1),x,q.group(3),ang)
    body=re.sub(r'(\(pad "[^"]*" \w+ \w+\s*)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',padfix,body)
    body=re.sub(r'(\(property "(?:Reference|Value)" "[^"]*"\s*)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',lambda q:'%s(at %g %s %g)'%(q.group(1),(-1 if b else 1)*float(q.group(2)),q.group(3),a),body)
    return head+'\n'+body
s2=re.sub(r'\t\(footprint "svc_din:[\s\S]*?\n\t\)\n',setpos,s)
open(B,'w').write(s2)
mind=[]
for r,p in pos.items():
    if sheet[r]=='06_HMI_BOARD': continue
    for num,typ,*bb in pads(r,*p):
        n=pnet.get((r,num))
        if n and n not in MAINS and not n.startswith('unconnected'): mind.append((min(math.hypot(max(m[0]-bb[2],bb[0]-m[2],0),max(m[1]-bb[3],bb[1]-m[3],0)) for m in mp),r,num,n))
mind.sort()
ov=[]
items=[(r,p,bbox(r,p)) for r,p in pos.items() if sheet[r]!='06_HMI_BOARD']
for i,(r1,p1,b1) in enumerate(items):
    for r2,p2,b2 in items[i+1:]:
        if p1[3]==p2[3] and b1[0]+.25<b2[2]-.25 and b2[0]+.25<b1[2]-.25 and b1[1]+.25<b2[3]-.25 and b2[1]+.25<b1[3]-.25: ov.append((r1,r2,'B' if p1[3] else 'T'))
nb=sum(1 for r,p in pos.items() if p[3]); nt=sum(1 for r,p in pos.items() if not p[3] and sheet[r]!='06_HMI_BOARD')
with open('placement_r13c.txt','w') as f:
    f.write('R1.3c PRELIMINARY placement: %d anchors (R1.2 list minus U3,C8,U13,U14), %d top-side, %d bottom-side, %d HMI (separate PCB)\n'%(len(PL['place'])-4,nt,nb,sum(sheet[r]=='06_HMI_BOARD' for r in fpn)))
    for l in log: f.write(l+'\n')
    f.write('Same-side courtyard overlaps (no spacing): %d %s\n'%(len(ov),ov))
    f.write('Closest connected non-MAINS pad to a MAINS pad (reinforced, required >= 8.0 mm layout value):\n')
    for d,r,num,n in mind[:8]: f.write('  %.2f mm  %s.%s (%s)\n'%(d,r,num,n))
    f.write('ref\tsheet\tx_mm\ty_mm(Y up, board centre)\trot\tside\n')
    for r in sorted(pos,key=lambda q:(sheet[q],q)): f.write('%s\t%s\t%.2f\t%.2f\t%g\t%s\n'%(r,sheet[r],pos[r][0]-CX,CY-pos[r][1],pos[r][2],'B' if pos[r][3] else 'T'))
print(open('placement_r13c.txt').read()[:900])
