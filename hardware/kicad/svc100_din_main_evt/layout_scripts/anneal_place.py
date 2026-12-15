#!/usr/bin/env python3
"""EVT-R5 RD-53: SELV placement optimiser (simulated annealing), rotations and sides unchanged.
Fixed: connectors (J*), relays (K*), ESP32 (U2), PS1, holes, every footprint whose courtyard touches MAINS_ISO,
J9/U17/U18 LAN expansion (approved R4b position) and everything given in --fix.
Cost = HPWL of signal nets (GND and MAINS excluded; +3V3/+5V/LAN_3V3 weight 0.3)
     + density penalty (5 mm cells, per side, courtyard fill > 0.5)
     + 0.15 x displacement from the R4b position (keeps decoupling/local structure).
Hard constraints: courtyards on the same side do not overlap (+0.2 mm), THT parts block both sides,
inside board (0.6 mm), outside MAINS_ISO (all sides), B-side parts outside the enclosure-support keep-outs.
usage: anneal_place.py board.kicad_pcb out.json [iterations] [seed]"""
import re,sys,math,json,random,collections
from shapely.geometry import Polygon,box
from shapely.prepared import prep
t=open(sys.argv[1]).read(); OUT=sys.argv[2]; IT=int(sys.argv[3]) if len(sys.argv)>3 else 60000; random.seed(int(sys.argv[4]) if len(sys.argv)>4 else 1)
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
mains=None; keeps=[]
for z in blocks(t,'zone'):
    nm=re.search(r'\(name "([^"]+)"',z)
    if not nm or nm.group(1) not in ('MAINS_ISO','ENCL_BOTTOM_SUPPORTS'): continue
    poly=z[z.find('(polygon'):]; pts=[(float(a),float(b)) for a,b in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)',poly)]
    P=Polygon(pts).buffer(0)
    if nm.group(1)=='MAINS_ISO': mains=P.buffer(0.3)
    else: keeps.append(P)
MP=prep(mains)
MA={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
parts={}
for fp in blocks(t,'footprint'):
    at=re.search(r'\(at ([-\d.]+) ([-\d.]+)\s*([-\d.]*)\)',fp); x,y,r=float(at.group(1)),float(at.group(2)),float(at.group(3) or 0)
    ref=re.search(r'\(property "Reference" "([^"]+)"',fp).group(1); side=re.search(r'\(layer "([^"]+)"\)',fp).group(1)[0]
    tht='(attr through_hole' in fp
    c,s=math.cos(math.radians(r)),math.sin(math.radians(r))
    cx=[];cy=[]
    for m in re.finditer(r'\(fp_(?:line|rect)\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_).)*?\(layer "[FB].CrtYd"\)',fp,re.S):
        for a,b in ((m.group(1),m.group(2)),(m.group(3),m.group(4))):
            a,b=float(a),float(b); cx.append(a*c+b*s); cy.append(-a*s+b*c)
    pads=[]
    for pd in blocks(fp,'pad'):
        net=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',pd)
        if not net or not net.group(1): continue
        a=re.search(r'\(at ([-\d.]+) ([-\d.]+)',pd); px,py=float(a.group(1)),float(a.group(2))
        pads.append((net.group(1),px*c+py*s,-px*s+py*c))
    for m in re.finditer(r'\(fp_poly\s*\(pts(.*?)\)\s*\)(?:(?!\(fp_).)*?\(layer "[FB].CrtYd"\)',fp,re.S):
        for a,b in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)',m.group(1)):
            a,b=float(a),float(b); cx.append(a*c+b*s); cy.append(-a*s+b*c)
    for m in re.finditer(r'\(fp_circle\s*\(center ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_).)*?\(layer "[FB].CrtYd"\)',fp,re.S):
        a,b,e,f=map(float,m.groups()); rr=math.hypot(e-a,f-b); xx,yy=a*c+b*s,-a*s+b*c; cx+=[xx-rr,xx+rr]; cy+=[yy-rr,yy+rr]
    for pd in blocks(fp,'pad'):
        a=re.search(r'\(at ([-\d.]+) ([-\d.]+)',pd); sz=re.search(r'\(size ([-\d.]+) ([-\d.]+)\)',pd)
        if not sz: continue
        px,py=float(a.group(1)),float(a.group(2)); h=max(float(sz.group(1)),float(sz.group(2)))/2+0.25
        xx,yy=px*c+py*s,-px*s+py*c; cx+=[xx-h,xx+h]; cy+=[yy-h,yy+h]
        if 'thru_hole' in pd[:40] or 'np_thru_hole' in pd[:40]: tht=True
    bb=(min(cx),max(cx),min(cy),max(cy)) if cx else (-0.3,0.3,-0.3,0.3)
    parts[ref]=dict(x=x,y=y,x0=x,y0=y,side=side,tht=tht,bb=bb,pads=pads,mains=any(n in MA for n,_,_ in pads))
FIXPREF=('J','K','H','PS')
FIXED={r for r,p in parts.items() if r.startswith(FIXPREF) or r in ('U2','U17','U18','C60','C61','C62','C63','R121','R122','R123','R124','R125','R126','R127','R132','F1','F2','RV1') or p['mains']}
for a in sys.argv[5:]: FIXED|=set(a.split(','))
def rect(p,x=None,y=None):
    x=p['x'] if x is None else x; y=p['y'] if y is None else y; a,b,c,d=p['bb']; return (x+a,x+b,y+c,y+d)
for r,p in parts.items():
    a,b,c,d=rect(p)
    if MP.intersects(box(a,c,b,d)): FIXED.add(r)
MOV=[r for r in parts if r not in FIXED]
nets=collections.defaultdict(list)
for r,p in parts.items():
    for n,px,py in p['pads']:
        if n=='GND' or n in MA: continue
        nets[n].append((r,px,py))
nets={n:v for n,v in nets.items() if len({q[0] for q in v})>1}
W={n:(0.3 if n in ('+3V3','+5V','LAN_3V3','+5V_PSU','RLY_5V','VBUS') else 6.0 if n in ('USB_DP','USB_DM','SW','BST') else 1.0) for n in nets}
pnets=collections.defaultdict(set)
for n,v in nets.items():
    for r,_,_ in v: pnets[r].add(n)
def hpwl(n):
    xs=[parts[r]['x']+px for r,px,py in nets[n]]; ys=[parts[r]['y']+py for r,px,py in nets[n]]
    return W[n]*(max(xs)-min(xs)+max(ys)-min(ys))
NH={n:hpwl(n) for n in nets}
G=5.0; NX,NY=20,17
dens={'F':[[0.0]*NY for _ in range(NX)],'B':[[0.0]*NY for _ in range(NX)]}
def sides(p): return ('F','B') if p['tht'] else (p['side'],)
def addd(p,sgn):
    a,b,c,d=rect(p)
    for s_ in sides(p):
        for i in range(max(0,int((a-50)//G)),min(NX,int((b-50)//G)+1)):
            for j in range(max(0,int((c-40)//G)),min(NY,int((d-40)//G)+1)):
                ox=min(b,50+(i+1)*G)-max(a,50+i*G); oy=min(d,40+(j+1)*G)-max(c,40+j*G)
                if ox>0 and oy>0: dens[s_][i][j]+=sgn*ox*oy/(G*G)
for p in parts.values(): addd(p,1)
def dpen():
    return sum(max(0,v-0.5)**2 for s_ in 'FB' for col in dens[s_] for v in col)
def cells(p):
    a,b,c,d=rect(p); return {(s_,i,j) for s_ in sides(p) for i in range(max(0,int((a-50)//G)),min(NX,int((b-50)//G)+1)) for j in range(max(0,int((c-40)//G)),min(NY,int((d-40)//G)+1))}
def legal(r,x,y):
    p=parts[r]; a,b,c,d=rect(p,x,y)
    if a<50.6 or b>149.4 or c<40.6 or d>124.4: return False
    bx=box(a,c,b,d)
    if MP.intersects(bx): return False
    if 'B' in sides(p) and any(k.intersects(bx) for k in keeps): return False
    for q,o in parts.items():
        if q==r or not (set(sides(p))&set(sides(o))): continue
        e,f,g,h=rect(o)
        if a<f+0.2 and e<b+0.2 and c<h+0.2 and g<d+0.2: return False
    return True
KD=0.15; KDEN=40.0
def cost_total(): return sum(NH.values())+KDEN*dpen()+KD*sum(math.hypot(parts[r]['x']-parts[r]['x0'],parts[r]['y']-parts[r]['y0']) for r in MOV)
c0=cost_total(); hp0=sum(NH.values()); d0=dpen(); print('start cost %.0f hpwl %.0f dens %.2f movable %d fixed %d'%(c0,hp0,d0,len(MOV),len(FIXED)))
T0=0.8; acc=0
for it in range(IT):
    T=T0*(1-it/IT)+0.02; r=random.choice(MOV); p=parts[r]; sig=0.5+6*(1-it/IT)
    nx=round((p['x']+random.gauss(0,sig))*20)/20; ny=round((p['y']+random.gauss(0,sig))*20)/20
    if not legal(r,nx,ny): continue
    ox,oy=p['x'],p['y']; cs=cells(p); p['x'],p['y']=nx,ny; cs|=cells(p); p['x'],p['y']=ox,oy
    before=sum(max(0,dens[s][i][j]-0.5)**2 for s,i,j in cs)
    addd(p,-1); p['x'],p['y']=nx,ny; addd(p,1)
    after=sum(max(0,dens[s][i][j]-0.5)**2 for s,i,j in cs)
    nh={n:hpwl(n) for n in pnets[r]}
    dc=sum(nh[n]-NH[n] for n in nh)+KDEN*(after-before)+KD*(math.hypot(nx-p['x0'],ny-p['y0'])-math.hypot(ox-p['x0'],oy-p['y0']))
    if dc<0 or random.random()<math.exp(-dc/T): NH.update(nh); acc+=1
    else: addd(p,-1); p['x'],p['y']=ox,oy; addd(p,1)
c1=cost_total(); print('end cost %.0f hpwl %.0f dens %.2f accepted %d'%(c1,sum(NH.values()),dpen(),acc))
moved={r:[parts[r]['x'],parts[r]['y']] for r in MOV if abs(parts[r]['x']-parts[r]['x0'])>0.01 or abs(parts[r]['y']-parts[r]['y0'])>0.01}
json.dump(dict(moved=moved,fixed=sorted(FIXED),start=dict(cost=c0,hpwl=hp0,dens=d0),end=dict(cost=c1,hpwl=sum(NH.values()),dens=dpen())),open(OUT,'w'),indent=1)
print('moved',len(moved))
