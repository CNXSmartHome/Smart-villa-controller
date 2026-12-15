#!/usr/bin/env python3
"""EVT-R4b independent connectivity check of a routed .kicad_pcb (KiCad 10 text format).
Copper items per net: pads (rect/roundrect/circle/oval approximated by their outline), track segments (width-buffered),
vias (all copper layers), zone filled_polygons. Items of the same net touching on a shared copper layer are merged.
Reports, per net, the number of pad groups that are not connected (= missing ratsnest links).
usage: conn_check.py board.kicad_pcb"""
import re,sys,math,collections
from shapely.geometry import Point,LineString,Polygon,box
from shapely import affinity
from shapely.strtree import STRtree
t=open(sys.argv[1]).read()
def sexp_blocks(t,head):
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
CU=['F.Cu','In1.Cu','In2.Cu','B.Cu']
def lays(spec):
    out=[]
    for L in spec:
        if L=='*.Cu': out+=CU
        elif L=='F&B.Cu': out+=['F.Cu','B.Cu']
        elif L in CU: out.append(L)
    return out
items=[]   # (net, layers, geom, is_pad, label)
for fp in sexp_blocks(t,'footprint'):
    at=re.search(r'\(at ([-\d.]+) ([-\d.]+)\s*([-\d.]*)\)',fp); fx,fy=float(at.group(1)),float(at.group(2)); fr=float(at.group(3) or 0)
    ref=re.search(r'\(property "Reference" "([^"]+)"',fp).group(1)
    for pd in sexp_blocks(fp,'pad'):
        m=re.match(r'\(pad "([^"]*)" (\w+) (\w+)',pd); num,kind,shape=m.groups()
        net=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',pd)
        if not net or not net.group(1): continue
        a=re.search(r'\(at ([-\d.]+) ([-\d.]+)\s*([-\d.]*)\)',pd); px,py=float(a.group(1)),float(a.group(2)); pr=float(a.group(3) or 0)
        sz=re.search(r'\(size ([-\d.]+) ([-\d.]+)\)',pd); w,h=float(sz.group(1)),float(sz.group(2))
        L=lays(re.findall(r'"([^"]+)"',re.search(r'\(layers ([^)]*)\)',pd).group(1)))
        if not L: continue
        if shape=='circle': g=Point(0,0).buffer(w/2,16)
        elif shape=='oval':
            r=min(w,h)/2; g=LineString([(-(w/2-r),0),(w/2-r,0)] if w>=h else [(0,-(h/2-r)),(0,h/2-r)]).buffer(r,16)
        else: g=box(-w/2,-h/2,w/2,h/2)
        # pad angle in KiCad file is absolute (includes footprint rotation); rotate clockwise on screen (y down)
        g=affinity.rotate(g,-pr,origin=(0,0))
        c,s=math.cos(math.radians(fr)),math.sin(math.radians(fr))
        ax=fx+px*c+py*s; ay=fy-px*s+py*c
        g=affinity.translate(g,ax,ay)
        items.append((net.group(1),L,g,True,'%s.%s'%(ref,num)))
for sg in sexp_blocks(t,'segment'):
    s_=re.search(r'\(start ([-\d.]+) ([-\d.]+)\)',sg); e=re.search(r'\(end ([-\d.]+) ([-\d.]+)\)',sg)
    w=float(re.search(r'\(width ([-\d.]+)\)',sg).group(1)); L=re.search(r'\(layer "([^"]+)"\)',sg).group(1)
    net=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',sg)
    if not net: continue
    g=LineString([(float(s_.group(1)),float(s_.group(2))),(float(e.group(1)),float(e.group(2)))]).buffer(w/2,8)
    items.append((net.group(1),[L],g,False,'seg'))
for v in sexp_blocks(t,'via'):
    a=re.search(r'\(at ([-\d.]+) ([-\d.]+)\)',v); sz=float(re.search(r'\(size ([-\d.]+)\)',v).group(1))
    net=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',v)
    if not net: continue
    items.append((net.group(1),CU,Point(float(a.group(1)),float(a.group(2))).buffer(sz/2,12),False,'via'))
for z in sexp_blocks(t,'zone'):
    net=re.search(r'\(net_name "([^"]*)"\)',z) or re.search(r'\(net (?:\d+ )?"([^"]*)"\)',z)
    if not net or not net.group(1): continue
    for fpz in sexp_blocks(z,'filled_polygon'):
        L=re.search(r'\(layer "([^"]+)"\)',fpz).group(1)
        pts=[(float(x),float(y)) for x,y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)',fpz)]
        if len(pts)>2: items.append((net.group(1),[L],Polygon(pts).buffer(0),False,'zone'))
par=list(range(len(items)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
bynet=collections.defaultdict(list)
for i,it in enumerate(items): bynet[it[0]].append(i)
tot=0; rep=[]
for net,idx in bynet.items():
    geoms=[items[i][2] for i in idx]; tree=STRtree(geoms)
    for k,i in enumerate(idx):
        for j in tree.query(geoms[k]):
            jj=idx[j]
            if jj<=i: continue
            if set(items[i][1])&set(items[jj][1]) and geoms[k].intersects(geoms[j]): par[f(i)]=f(jj)
    groups=collections.defaultdict(list)
    for i in idx:
        if items[i][3]: groups[f(i)].append(items[i][4])
    if len(groups)>1:
        n=len(groups)-1; tot+=n
        rep.append((net,n,[sorted(g)[:3] for g in groups.values()]))
rep.sort(key=lambda r:-r[1])
print('pads',sum(1 for it in items if it[3]),'tracks',sum(1 for it in items if it[4]=='seg'),'vias',sum(1 for it in items if it[4]=='via'),'zone polys',sum(1 for it in items if it[4]=='zone'))
print('MISSING LINKS TOTAL',tot,'in',len(rep),'nets')
for net,n,g in rep: print('  %-14s %3d  %s'%(net,n,' | '.join(','.join(x) for x in g[:4])))
