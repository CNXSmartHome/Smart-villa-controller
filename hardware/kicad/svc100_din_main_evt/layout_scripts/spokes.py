import sys,re
sys.path.insert(0,'/tmp/krt/py_router')
from kicad_parser import parse_kicad_pcb
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union
f=sys.argv[1];t=open(f).read();d=parse_kicad_pcb(f)
fill={}
for m in re.finditer(r'\(filled_polygon\s+\(layer "([^"]+)"\)\s+\(pts([\s\S]*?)\)\s*\)',t):
    pts=[(float(a),float(b)) for a,b in re.findall(r'\(xy ([\d.-]+) ([\d.-]+)\)',m.group(2))]
    if len(pts)>2: fill.setdefault(m.group(1),[]).append(Polygon(pts).buffer(0))
# need fill net: check zone context
zf={}
for z in re.finditer(r'\n\t\(zone\b([\s\S]*?)\n\t\)',t):
    zt=z.group(1);n=re.search(r'\(net "([^"]*)"\)',zt)
    for m in re.finditer(r'\(filled_polygon\s+\(layer "([^"]+)"\)\s+\(pts([\s\S]*?)\)\s*\)',zt):
        pts=[(float(a),float(b)) for a,b in re.findall(r'\(xy ([\d.-]+) ([\d.-]+)\)',m.group(2))]
        if len(pts)>2 and n: zf.setdefault((n.group(1),m.group(1)),[]).append(Polygon(pts).buffer(0))
segs=re.findall(r'\(segment\s+\(start ([\d.-]+) ([\d.-]+)\)\s+\(end ([\d.-]+) ([\d.-]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net "GND"\)',t)
for L in ('F.Cu','B.Cu'):
    F=unary_union(zf.get(('GND',L),[]))
    tr=[LineString([(float(a),float(b)),(float(c),float(e))]).buffer(float(w)/2) for a,b,c,e,w,l in segs if l==L]
    for p in [q for ps in d.pads_by_net.values() for q in ps if q.net_name=='GND' and (L in q.layers or '*.Cu' in q.layers)]:
        P=box(p.global_x-p.size_x/2,p.global_y-p.size_y/2,p.global_x+p.size_x/2,p.global_y+p.size_y/2)
        ring=P.buffer(0.6,join_style=2).difference(P)
        if not F.intersects(P.buffer(1.5)): continue
        if F.buffer(0.01).contains(P): continue  # solid
        sp=F.intersection(ring.intersection(P.buffer(0.05,join_style=2)))
        n=0 if sp.is_empty else (len(sp.geoms) if hasattr(sp,'geoms') else 1)
        nt=sum(1 for s in tr if s.intersects(P))
        if n+nt<2: print(p.component_ref,p.pad_number,L,'spokes',n,'tracks',nt,(round(p.global_x,2),round(p.global_y,2)))
