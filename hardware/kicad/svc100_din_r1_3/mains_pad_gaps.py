#!/usr/bin/env python3
"""Copper-pad distances of the proposed placement (placement.json) using real footprint pads and the KiCad netlist.
PAD TO PAD ONLY: no tracks exist yet, so this shows whether layout is possible, it does not prove clearance/creepage."""
import json,math,sys,itertools,xml.etree.ElementTree as ET
PL=sys.argv[1] if len(sys.argv)>1 else '../../enclosure/svc100_din_r1_3/placement.json'
pl=json.load(open(PL)); fp={k.split(':')[1]:v for k,v in json.load(open('footprint_data.json')).items()}; at={}
for n in ET.parse('svc100_din_r1_3.net').getroot().iter('net'):
    for x in n.iter('node'): at[(x.get('ref'),x.get('pin'))]=n.get('name')
P=[]
for ref,(f,ox,oy,rot) in pl['place'].items():
    for num,typ,shape,a,size,drill in fp[f]['pads']:
        t=math.radians(rot); x,y=a[0],-a[1]; c,s=math.cos(t),math.sin(t); ang=t-math.radians(0)
        if len(a)>2: ang=t+math.radians(a[2])-t if False else t+math.radians(a[2])
        w,h=size; ca,sa=math.cos(ang),math.sin(ang); cx,cy=ox+x*c-y*s,oy+x*s+y*c
        if shape in('circle',) or (shape=='oval' and abs(w-h)<.01): P.append((ref,num,at.get((ref,num)),'c',(cx,cy),w/2,None))
        else: P.append((ref,num,at.get((ref,num)),'r',(cx,cy),0,[(cx+i*w/2*ca-j*h/2*sa,cy+i*w/2*sa+j*h/2*ca) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]))
def sd(p,a,b):
    L=(b[0]-a[0])**2+(b[1]-a[1])**2; u=0 if L==0 else max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/L)); return math.hypot(p[0]-a[0]-u*(b[0]-a[0]),p[1]-a[1]-u*(b[1]-a[1]))
E=lambda q:[(q[i],q[(i+1)%4]) for i in range(4)]
def dist(a,b):
    if a[3]=='c' and b[3]=='c': return math.dist(a[4],b[4])-a[5]-b[5]
    if a[3]=='c': return min(sd(a[4],*e) for e in E(b[6]))-a[5]
    if b[3]=='c': return dist(b,a)
    return min([sd(p,*e) for p in a[6] for e in E(b[6])]+[sd(p,*e) for p in b[6] for e in E(a[6])])
grp={'AC_L':'L (before F1)','AC_LF':'L (after F1)','AC_N':'N','COM':'COM (before F2)','COM_F':'COM (after F2)',**{'OUT%d'%i:'OUT' for i in(1,2,3,4)}}
G={}
for p in P: G.setdefault(grp.get(p[2],'SELV' if p[2] and not p[2].startswith('unconnected') else 'NC'),[]).append(p)
def mn(a,b): return min(((dist(p,q),p,q) for p in G[a] for q in G[b] if p is not q),key=lambda t:t[0])
rows=[]; H=list(dict.fromkeys(grp.values()))
for a in H:
    d,p,q=mn(a,'SELV'); rows.append((a,'SELV',d,'R reinforced (layout target)',8.0,p,q))
for a,b in itertools.combinations(H,2):
    if 'COM' in a and 'COM' in b or {a[:3],b[:3]}=={'COM','OUT'}: kind,need='F1 functional, switched group (MAINS_SW)',3.0
    else: kind,need='F2 functional between different MAINS classes or across F1, sized to basic',3.2
    d,p,q=mn(a,b); rows.append((a,b,d,kind,need,p,q))
d,p,q=min(((dist(p,q),p,q) for p,q in itertools.combinations(G['OUT'],2) if p[2]!=q[2]),key=lambda t:t[0]); rows.append(('OUT','other OUT',d,'F1 functional, switched group (MAINS_SW)',3.0,p,q))
print('| จาก | ถึง | ระยะ pad สั้นสุด (mm) | จุด | ชนิด | เป้าหมาย layout (mm) | ผล |\n|---|---|---|---|---|---|---|')
for a,b,d,k,n,p,q in rows: print('| %s | %s | %.2f | %s.%s - %s.%s | %s | %.1f | %s |'%(a,b,d,p[0],p[1],q[0],q[1],k,n,'วางได้' if d>=n else '**ต่ำกว่าเป้า**'))
print('\nระยะ pad ไฟบ้านถึงรูสกรู (ขอบหัวสกรู dia 5.6):')
for i,(x,y) in enumerate(pl['holes']):
    s=('H%d'%(i+1),'',None,'c',(x,y),2.8,None); d,p=min((dist(s,p),p) for g in H for p in G[g]); print('- H%d (%.1f, %.1f): %.2f mm ถึง %s.%s'%(i+1,x,y,d,p[0],p[1]))
