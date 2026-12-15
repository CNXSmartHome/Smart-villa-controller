#!/usr/bin/env python3
"""SVC-100 DIN EVT layout - placement v4 (EVT-R2: RD-28, RD-29, RD-30, RD-32 on top of v3 / RD-22). Functional placement on the existing 100 x 85 mm board.
Inputs: svc100_din_main_evt.kicad_pcb (synced from schematic), footprint_data.json, placement.json (R1.2 mechanical
anchors), groups.json (schematic groups). Output: positions in the board file + placement_evt.txt.
Rules applied while placing (C):
- courtyard + 0.25 mm spacing per side; 1.0 mm from the board edge (connectors at the edge excepted);
- every non-MAINS pad >= 8.7 mm from every MAINS pad (8.5 mm DRC rule + 0.2 mm placement margin), both sides;
- top side: no part within 4.0 mm of a mounting-hole centre (screw head); bottom side: no part over the Ø8.8 mm
  enclosure bosses (+0.5 mm) or the five PCB support ribs (+0.5 mm);
- test points: bottom side only, >= 3 mm from the edge (fixture);
- each schematic group is seeded at its functional anchor (connector pin, relay coil, IC); parts inside a group are
  seeded at the parts they share a signal net with."""
import re,json,math,xml.etree.ElementTree as ET,numpy as np
BRD='main.kicad_pcb'
FD=json.load(open('footprint_data.json')); PL=json.load(open('placement.json')); GR=json.load(open('groups.json'))
CX,CY=100.0,82.5; W,H=100.0,85.0
MAINS={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
GLOBAL={'GND','+3V3','+5V','+5V_PSU','RLY_5V','+3V3A','CHGND','PWR_FLAG'}
net=ET.parse('main.net').getroot()
fpn={c.get('ref'):c.findtext('footprint') for c in net.iter('comp')}
pnet={(nd.get('ref'),nd.get('pin')):n.get('name') for n in net.iter('net') for nd in n.iter('node')}
refnets={}
for (r,p),n in pnet.items(): refnets.setdefault(r,set()).add(n)
grp={}
for g in GR:
    for r in g['refs']:
        if r in fpn: grp[r]=g['group']
HOLES=PL['holes']
RIBS=[(-49.6,30,2.6,16),(-49.6,-14,3,20),(49.6,16,3,14),(-20,41.6,30,3),(10,-41.7,20,3)]   # gen_case.py base supports (board coords, centre + size)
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
K=lambda x,y:(CX+x,CY-y)                        # board (Y up, centre) -> KiCad
pos={}
MOVE={'RV1':(-0.45,-0.85),'J5':(-0.6,0),'RV2':(1.25,-1.25),'RV3':(-1.0,-1.25),'RV4':(0,-1.25),'RV5':(0,-1.25),
      'K1':(0,-2.75),'K2':(0,-2.75),'K3':(0,-2.75),'K4':(0,-2.75),'PS1':(0,-2.0),'F2':(0,-0.8)}   # v4: RV1/K1/PS1/RV2 from rv1_joint search (RD-29, >= 2 mm 3D body gaps); F2 down 0.8 mm: >= 8.5 mm to the H1 screw hole edge (RD-27), keeps 3.2 mm to RV5   # RV2-RV5: opens the MAINS routing channel (route_mains.py search)              # RD-22.1: RV1-K1 and J4-J5 courtyard overlaps
UNANCHOR={'U3','C8','U11','U12','U13','U14','J6'}   # v4: J6 placed last, outside the DI zone above J3 (RD-28)    # free for functional grouping (R1.2 anchors overlapped / not mechanical)
for ref,(fp,x,y,r) in PL['place'].items():
    if ref in UNANCHOR or ref not in fpn: continue
    dx,dy=MOVE.get(ref,(0,0)); pos[ref]=(*K(x+dx,y+dy),r%360,False)
pos['BT1']=(*K(-37.3,-9.5),90,True)
pos['J6']=(124.0,89.5,270,False)   # RD-28: chosen by j6_search.py (outside the DI band above J3, 14.8 mm from MAINS, shortest HMI harness)   # BT1: no top-side position >= 8.7 mm from MAINS and clear of the screw head -> bottom side under PS1 (height check in the enclosure report)
ANCH=set(pos)
def bb(r,p,m=.25): c=crt(r,p[2],p[3]); return (p[0]+c[0]-m,p[1]+c[1]-m,p[0]+c[2]+m,p[1]+c[3]+m)
occT=[bb(r,p) for r,p in pos.items() if not p[3]]; occB=[bb(r,p) for r,p in pos.items() if p[3]]   # v4 fix: anchored bottom parts (BT1) go to the bottom list
mp=[]
for r,p in pos.items():
    for num,typ,*q in pads(r,*p):
        if pnet.get((r,num)) in MAINS: mp.append(q)
        if typ!='smd': occB.append([q[0]-.25,q[1]-.25,q[2]+.25,q[3]+.25])
MPA=np.array(mp)
holesK=[K(x,y) for x,y in HOLES]
ribK=[(CX+x-dx/2-.5,CY-y-dy/2-.5,CX+x+dx/2+.5,CY-y+dy/2+.5) for x,y,dx,dy in RIBS]
def padc(ref,num):
    p=pos[ref]
    for n,t,*q in pads(ref,*p):
        if n==num: return ((q[0]+q[2])/2,(q[1]+q[3])/2)
def padn(ref,netname):
    for (r,n),nn in pnet.items():
        if r==ref and nn==netname: return padc(ref,n)
OPTO={'U11','U12','U13','U14','U15'}
DIZONE=None   # set after J3 is known (KiCad coords): band above J3 reserved for DI/PULSE protection (RD-28)
TOPONLY={'U1','L1','C3','C4','C5','C6','C7','R1','Y1'}   # buck loop and crystal stay on the top side with their IC
def small(r):
    if r in OPTO: return True
    c=crt(r,0); return (c[2]-c[0])*(c[3]-c[1])<40 and all(p[1]=='smd' for p in FD[fpn[r]]['pads'])
RD32={'C3','C4','Y1','D11','D12','D13','D14','Q1','Q2','Q3','Q4'}
DIPROT={'R73','R83','R93','R103','R114','D31','D32','D33','D34','D35','D61','D62','D63','D64','D65'}   # RD-28: first stage at the connector   # RD-32: placed first, seeded at their own pins
def prio(r):   # pass-1 order: RD-32 loop parts, decoupling / timing / buck, then input protection, then the rest
    if r=='U1': return -2
    if r in RD32 or r in DIPROT: return -1
    if r in TOPONLY or r in {'C20','C21','C22','C23','C24','C25','C12','C17','C30','C40','C41','C42','C43','C44','C45','C46','C47','C48','C56','C57','C58','C59','C9','C10','C11'}: return 0
    if r in OPTO or r[:3] in ('D31','D32','D33','D34','D35','D61','D62','D63','D64','D65') or r in ('R73','R83','R93','R103','R114'): return 1
    return 2
def fits(r,X,Y,a,b,O):
    c=crt(r,a,b); q=(X+c[0]-.25,Y+c[1]-.25,X+c[2]+.25,Y+c[3]+.25)
    if r=='J6' and q[0]<DIZONE[2] and q[2]>DIZONE[0] and q[1]<DIZONE[3] and q[3]>DIZONE[1]: return None
    edge=3.0 if r.startswith('TP') else 1.0
    if q[0]<CX-W/2+edge or q[2]>CX+W/2-edge or q[1]<CY-H/2+edge or q[3]>CY+H/2-edge: return None
    if len(O) and np.any((O[:,0]<q[2])&(O[:,2]>q[0])&(O[:,1]<q[3])&(O[:,3]>q[1])): return None
    for hx,hy in holesK:
        R=4.9 if b else 4.0
        if math.hypot(max(q[0]-hx,0,hx-q[2]),max(q[1]-hy,0,hy-q[3]))<R: return None
    if b and any(q[0]<k[2] and q[2]>k[0] and q[1]<k[3] and q[3]>k[1] for k in ribK): return None
    near=MPA[(MPA[:,0]<q[2]+9)&(MPA[:,2]>q[0]-9)&(MPA[:,1]<q[3]+9)&(MPA[:,3]>q[1]-9)]
    if len(near):
        pp=np.array([p[2:] for p in pads(r,X,Y,a,b)])
        dx=np.maximum(np.maximum(near[None,:,0]-pp[:,None,2],pp[:,None,0]-near[None,:,2]),0)
        dy=np.maximum(np.maximum(near[None,:,1]-pp[:,None,3],pp[:,None,1]-near[None,:,3]),0)
        if np.min(np.hypot(dx,dy))<8.7: return None
    return q
def search(r,X0,Y0,b,R,rots=(0,90,180,270),k0=0):
    O=np.array(occB if b else occT)
    for k in range(k0,R):
        for i in range(-k,k+1):
            for j in ((-k,k) if abs(i)!=k else range(-k,k+1)):
                for a in rots:
                    q=fits(r,X0+i*.5,Y0+j*.5,a,b,O)
                    if q: return (X0+i*.5,Y0+j*.5,a,b),q,k
    return None,None,None
def commit(r,p,q):
    pos[r]=p; (occB if p[3] else occT).append(list(q))
    if not p[3]:
        for num,typ,*s in pads(r,*p):
            if typ!='smd': occB.append([s[0]-.25,s[1]-.25,s[2]+.25,s[3]+.25])
def off(pt,dx,dy): return (pt[0]+dx,pt[1]-dy)
# ---------------- group seeds (KiCad coordinates)
J3pin=lambda n: padn('J3',n)
_j3=[q for n,t,*q in pads('J3',*pos['J3'])]
DIZONE=(min(q[0] for q in _j3)-3,min(q[1] for q in _j3)-14,max(q[2] for q in _j3)+3,min(q[1] for q in _j3)-0.5)   # RD-28: J6 may not use this band
def mid(a,b): return ((a[0]+b[0])/2,(a[1]+b[1])/2)
OVR={'C3':lambda:padn('U1','+5V'),'C4':lambda:mid(padn('U1','BST'),padn('U1','SW')),'L1':lambda:padn('U1','SW'),'Y1':lambda:mid(padn('U6','XI'),padn('U6','XO'))}
for i,ch in enumerate(('DI1','DI2','DI3','DI4','PLS')):
    tn=ch+'_T'
    tv='D3%d'%(i+1); sr='R114' if ch=='PLS' else 'R%d'%(73+10*i); cl='D6%d'%(i+1)
    OVR[tv]=(lambda tn=tn:off(J3pin(tn),0,3)); OVR[sr]=(lambda tn=tn:off(J3pin(tn),0,5)); OVR[cl]=(lambda tn=tn:off(J3pin(tn),0,8))
for i in '1234':
    OVR['D1'+i]=(lambda i=i:mid(padn('K'+i,'RLY_5V'),padn('K'+i,'COIL'+i))); OVR['Q'+i]=(lambda i=i:padn('K'+i,'COIL'+i))
SEED={}
for g in GR:
    t=g['group']
    if t.startswith('5V: PSU'): SEED[t]=off(padn('PS1','+5V_PSU'),4,-2)
    elif t.startswith('USB SERVICE'): SEED[t]=off(pos['U8'][:2],0,4)
    elif t.startswith('3V3 buck'): SEED[t]=K(-4,-4)
    elif t.startswith('Master inhibit'): SEED[t]=K(-2,-6)
    elif t.startswith('RELAY_ARM'): SEED[t]=K(2,-6)
    elif t.startswith('RELAY '): i=t.split()[1]; SEED[t]=off(padn('K'+i,'COIL'+i),0,-4)
    elif t.startswith('ESP32'): SEED[t]=pos['U2'][:2]
    elif t.startswith('USB-C'): SEED[t]=off(pos['J5'][:2],-2,9)
    elif t.startswith('Auto reset'): SEED[t]=off(pos['J5'][:2],-8,12)
    elif t.startswith('HMI cable'): SEED[t]=off(pos['BT1'][:2],0,-10)
    elif t.startswith('RS485'): SEED[t]=off(padn('J2','485A'),2,7)
    elif t.startswith('DI'): i=t[2]; SEED[t]=off(J3pin('DI%s_T'%i),0,6)
    elif t.startswith('Water pulse'): SEED[t]=off(J3pin('PLS_T'),0,6)
    elif t.startswith('W5500'): SEED[t]=pos['U6'][:2]
    elif t.startswith('RJ45'): SEED[t]=off(pos['J4'][:2],0,8)
# RD-32: buck cluster placed as one rigid group (relative layout of v3), translated to the
# nearest legal spot around its v3 position; avoids the cluster being scattered after the relay row moved down 2.75 mm.
V3={'U1':(94.0,91.5,90),'L1':(96.0,86.5,0),'C3':(97.45,92.1375,90),'C4':(97.455,96.075,0),'C5':(90.6175,85.06875,0),'C6':(100.12583333333335,86.56874999999998,90),'C7':(102.87583333333335,85.56249999999999,90),'R1':None}
CL=[r for r in V3 if V3[r]]
def place_cluster():
    O=np.array(occT)
    for k in range(0,60):
        for i in range(-k,k+1):
            for j in ((-k,k) if abs(i)!=k else range(-k,k+1)):
                dx,dy=i*0.5,j*0.5; qs={}; Ox=O
                for r in CL:
                    x,y,a=V3[r]; q=fits(r,x+dx,y+dy,a,False,Ox)
                    if not q: break
                    qs[r]=q; Ox=np.vstack([Ox,[list(q)]])
                else:
                    for r in CL: x,y,a=V3[r]; commit(r,(x+dx,y+dy,a,False),qs[r])
                    return dx,dy
    return None
CLUSTER_SHIFT=place_cluster()
log=[]
ORDER=[g for g in GR if not g['group'].startswith('Factory test')]+[g for g in GR if g['group'].startswith('Factory test')]
JOBS=[]
for pas in (0,1,2):   # pass 0: large/THT parts of every group, pass 1: small SMD, pass 2: test points
    for g in ORDER:
        rs=[r for r in g['refs'] if r in fpn and r not in pos and (2 if r.startswith('TP') else 1 if small(r) else 0)==pas]
        rs.sort(key=lambda r:-(lambda c:(c[2]-c[0])*(c[3]-c[1]))(crt(r,0)))
        JOBS+=[(g['group'],r) for r in rs]
    if pas==1: JOBS=[j for j in JOBS if not small(j[1]) or j[1].startswith('TP')]+sorted([j for j in JOBS if small(j[1]) and not j[1].startswith('TP')],key=lambda j:prio(j[1]))
JOBS=[j for j in JOBS if j[1]=='U1']+[j for j in JOBS if j[1] not in ('J6','U1') and not j[1].startswith('TP')]+[j for j in JOBS if j[1]=='J6']+[j for j in JOBS if j[1].startswith('TP')]   # RD-28: J6 after DI protection
def partner_points(r,t):
    mine=refnets.get(r,set())-{'GND'}
    pts=[]
    for x in pos:
        if x==r: continue
        same=grp.get(x)==t
        for num,typ,*q in pads(x,*pos[x]):
            n=pnet.get((x,num))
            if n in mine and (n not in GLOBAL or same): pts.append(((q[0]+q[2])/2,(q[1]+q[3])/2))
    return pts
for t,r in JOBS:
    if True:
        pts=partner_points(r,t)
        s=tuple(np.mean(pts,axis=0)) if pts else SEED.get(t,K(0,0))
        if r in OVR:
            try: s=OVR[r]()
            except KeyError: pass
        if r=='D39' and 'D36' in pos: s=pos['D36'][:2]
        if r.startswith('TP'):
            p,q,k=search(r,*s,True,160,(0,))
        elif small(r) and r in TOPONLY:
            p,q,k=search(r,*s,False,170)
        elif small(r):
            pt,qt,kt=search(r,*s,False,60); pb,qb,kb=search(r,*s,True,60)
            if pt and (not pb or kt<=kb+2): p,q=pt,qt
            elif pb: p,q=pb,qb
            else:
                p,q,k=search(r,*s,False,170,k0=60)
                if not p: p,q,k=search(r,*s,True,170,k0=60)
        else:
            p,q,k=search(r,*s,False,170)
        if p: commit(r,p,q)
        else: log.append('NOT PLACED '+r)
json.dump({r:list(p) for r,p in pos.items()},open('positions_evt.json','w'),indent=0)
# ---------------- report
def mind():
    out=[]
    for r,p in pos.items():
        for num,typ,*q in pads(r,*p):
            n=pnet.get((r,num))
            if n and n not in MAINS and not n.startswith('unconnected'):
                out.append((min(math.hypot(max(m[0]-q[2],q[0]-m[2],0),max(m[1]-q[3],q[1]-m[3],0)) for m in mp),r,num,n))
    return sorted(out)
md=mind(); ov=[]
it=[(r,p,bb(r,p,0)) for r,p in pos.items()]
for i,(r1,p1,b1) in enumerate(it):
    for r2,p2,b2 in it[i+1:]:
        if p1[3]==p2[3] and b1[0]<b2[2] and b2[0]<b1[2] and b1[1]<b2[3] and b2[1]<b1[3]: ov.append((r1,r2,'B' if p1[3] else 'T'))
def dist(a,b): return math.hypot(pos[a][0]-pos[b][0],pos[a][1]-pos[b][1])
with open('placement_evt.txt','w') as f:
    nb=sum(p[3] for p in pos.values()); f.write('EVT placement v4: %d parts, %d anchors, %d top, %d bottom\n'%(len(pos),len(ANCH),len(pos)-nb,nb))
    for l in log: f.write(l+'\n')
    f.write('same-side courtyard overlaps: %d %s\n'%(len(ov),ov))
    f.write('closest connected non-MAINS pad to MAINS pad: '+', '.join('%.2f mm %s.%s %s'%x for x in md[:5])+'\n')
    f.write('\nFunctional distances (part centre to centre, mm):\n')
    D=lambda jp,x:math.hypot(jp[0]-pos[x][0],jp[1]-pos[x][1]) if x in pos else float('nan')
    for i,(b,ch) in enumerate(((70,'DI1'),(80,'DI2'),(90,'DI3'),(100,'DI4'))):
        jp=J3pin('%s_T'%ch); f.write('  %s: J3 pin -> R%d %.1f, D3%d %.1f, D6%d %.1f, U1%d %.1f\n'%(ch,b+3,math.hypot(jp[0]-pos['R%d'%(b+3)][0],jp[1]-pos['R%d'%(b+3)][1]),i+1,math.hypot(jp[0]-pos['D3%d'%(i+1)][0],jp[1]-pos['D3%d'%(i+1)][1]),i+1,math.hypot(jp[0]-pos['D6%d'%(i+1)][0],jp[1]-pos['D6%d'%(i+1)][1]),i+1,math.hypot(jp[0]-pos['U1%d'%(i+1)][0],jp[1]-pos['U1%d'%(i+1)][1])))
    jp=J3pin('PLS_T'); f.write('  PULSE: J3 pin -> R114 %.1f, D35 %.1f, D65 %.1f, U15 %.1f\n'%tuple(math.hypot(jp[0]-pos[x][0],jp[1]-pos[x][1]) for x in ('R114','D35','D65','U15')))
    f.write('  Buck U1 -> C3 %.1f, C4 %.1f, L1 %.1f, C5 %.1f, C6 %.1f, C7 %.1f\n'%tuple(dist('U1',x) for x in ('C3','C4','L1','C5','C6','C7')))
    for i in '1234': f.write('  Relay %s: K%s -> Q%s %.1f, D1%s %.1f\n'%(i,i,i,dist('K'+i,'Q'+i),i,dist('K'+i,'D1'+i)))
    f.write('  W5500 U6 -> Y1 %.1f, J4 %.1f, C40 %.1f, C41 %.1f, C42 %.1f, C43 %.1f\n'%tuple(dist('U6',x) for x in ('Y1','J4','C40','C41','C42','C43')))
    f.write('  Buck cluster shift from v3 (mm): %s\n'%(CLUSTER_SHIFT,)); f.write('  Buck loop: U1 VIN pad -> C3 pad %.1f mm; Y1 -> U6 XI pad %.1f mm; J6 at board (%.1f, %.1f)\n'%(math.hypot(padn('U1','+5V')[0]-pos['C3'][0],padn('U1','+5V')[1]-pos['C3'][1]),math.hypot(padn('U6','XI')[0]-pos['Y1'][0],padn('U6','XI')[1]-pos['Y1'][1]),pos['J6'][0]-CX,CY-pos['J6'][1]))
    f.write('  ESP32 U2 -> C20 %.1f, C21 %.1f; USB J5 -> U3 %.1f, D20 %.1f\n'%(dist('U2','C20'),dist('U2','C21'),dist('J5','U3'),dist('J5','D20')))
    f.write('\nref\tx(board, mm)\ty\trot\tside\tgroup\n')
    for r in sorted(pos): f.write('%s\t%.2f\t%.2f\t%g\t%s\t%s\n'%(r,pos[r][0]-CX,CY-pos[r][1],pos[r][2],'B' if pos[r][3] else 'T',grp.get(r,'')[:40]))
print(open('placement_evt.txt').read()[:2500])
