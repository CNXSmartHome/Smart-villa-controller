#!/usr/bin/env python3
"""EVT-R6 M3 power-plane audit (from KiCad's own zone fill). usage: plane_audit.py board.kicad_pcb"""
import re,sys,math
sys.path.insert(0,'/tmp/krt/py_router')
from kicad_parser import parse_kicad_pcb
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
f=sys.argv[1];t=open(f).read();d=parse_kicad_pcb(f)
allp=[p for ps in d.pads_by_net.values() for p in ps]
vias=[(float(x),float(y),float(s),n) for x,y,s,n in re.findall(r'\(via\s+\(at ([\d.-]+) ([\d.-]+)\)\s+\(size ([\d.]+)\)[\s\S]*?\(net "([^"]+)"\)',t)]
zf={}
for z in re.finditer(r'\n\t\(zone\b([\s\S]*?)\n\t\)',t):
    zt=z.group(1);n=re.search(r'\(net "([^"]*)"\)',zt)
    if not n: continue
    for m in re.finditer(r'\(filled_polygon\s+\(layer "([^"]+)"\)\s+\(pts([\s\S]*?)\)\s*\)',zt):
        pts=[(float(a),float(b)) for a,b in re.findall(r'\(xy ([\d.-]+) ([\d.-]+)\)',m.group(2))]
        if len(pts)>2: zf.setdefault((n.group(1),m.group(1)),[]).append(Polygon(pts).buffer(0))
print('== zone fills (net, layer): islands, area mm2, islands without any same-net via/pad')
for (net,L),ps in sorted(zf.items()):
    anchors=[Point(x,y).buffer(s/2) for x,y,s,n in vias if n==net]+[box(p.global_x-p.size_x/2,p.global_y-p.size_y/2,p.global_x+p.size_x/2,p.global_y+p.size_y/2) for p in allp if p.net_name==net and (L in p.layers or '*.Cu' in p.layers)]
    A=unary_union(anchors) if anchors else None
    dead=[(round(g.area,2),tuple(round(c,1) for c in g.representative_point().coords[0])) for g in ps if A is None or not g.intersects(A)]
    print(' %-6s %-6s islands %2d area %8.1f  dangling %d %s'%(net,L,len(ps),sum(g.area for g in ps),len(dead),dead[:6]))
# In2 +3V3: antipads, bottleneck between source (L1.2 vias) and ESP32 (U2.2 vias)
P=unary_union(zf.get(('+3V3','In2.Cu'),[]))
v33=[(x,y) for x,y,s,n in vias if n=='+3V3']
other=[(x,y) for x,y,s,n in vias if n!='+3V3']+[(p.global_x,p.global_y) for p in allp if p.drill and p.net_name!='+3V3']
print('\n== In2 +3V3 plane: fill area %.1f mm2, +3V3 vias %d, foreign through-holes/vias (antipads) %d'%(P.area,len(v33),len(other)))
def near(px,py,k=3): return sorted(v33,key=lambda v:math.hypot(v[0]-px,v[1]-py))[:k]
src=[p for p in allp if p.component_ref=='L1' and p.pad_number=='2'][0]
loads={'U2.2 (ESP32 3V3)':('U2','2'),'U16.8':('U16','8'),'U18.1? n/a':None}
def comp_of(geom,pt):
    for i,g in enumerate(list(geom.geoms) if hasattr(geom,'geoms') else [geom]):
        if g.distance(Point(pt))<0.35: return i
    return None
S=near(src.global_x,src.global_y,3)
for lname,lr in [('U2.2 ESP32',('U2','2')),('U3.16 CH340C',('U3','16')),('C60.1 LAN area',('C60','1')),('U17.1',('U17','1'))]:
    lp=[p for p in allp if p.component_ref==lr[0] and p.pad_number==lr[1]][0];Lv=near(lp.global_x,lp.global_y,2)
    r=0.0;crit=None
    while r<5:
        E=unary_union([P.buffer(-r)]+[Point(*q).buffer(1.2) for q in S+Lv])
        ok=any(comp_of(E,s) is not None and comp_of(E,s)==comp_of(E,l) for s in S for l in Lv) if not E.is_empty else False
        if not ok: crit=r;break
        r+=0.05
    print('  plane bottleneck (local via spokes excluded, 1.2 mm disks) L1.2 -> %-16s : path survives erosion up to r=%.2f mm  => min neck ~%.2f mm'%(lname,(crit or r)-0.05,2*((crit or r)-0.05)))
