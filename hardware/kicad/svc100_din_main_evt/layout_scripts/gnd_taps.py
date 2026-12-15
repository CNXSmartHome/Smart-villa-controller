#!/usr/bin/env python3
"""Add a short GND stub + through via (0.6/0.3) beside listed GND pads to restore thermal/plane connection.
usage: gnd_taps.py in.kicad_pcb out.kicad_pcb REF.PAD.LAYER ..."""
import sys,re,math,uuid
sys.path.insert(0,'/tmp/krt/py_router')
from kicad_parser import parse_kicad_pcb
from shapely.geometry import LineString,box,Point
from shapely.ops import unary_union
src,dst=sys.argv[1:3];want=[a.split('.',2) for a in sys.argv[3:]]
d=parse_kicad_pcb(src);t=open(src).read()
segs=re.findall(r'\(segment\s+\(start ([\d.-]+) ([\d.-]+)\)\s+\(end ([\d.-]+) ([\d.-]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net "([^"]+)"\)',t)
vias=[(float(x),float(y),float(s),n) for x,y,s,n in re.findall(r'\(via\s+\(at ([\d.-]+) ([\d.-]+)\)\s+\(size ([\d.]+)\)[\s\S]*?\(net "([^"]+)"\)',t)]
allp=[p for ps in d.pads_by_net.values() for p in ps]
def obst(L):
    o=[LineString([(float(a),float(b)),(float(c),float(e))]).buffer(float(w)/2) for a,b,c,e,w,l,n in segs if l==L and n!='GND']
    o+=[Point(x,y).buffer(s/2) for x,y,s,n in vias if n!='GND']
    o+=[box(p.global_x-p.size_x/2,p.global_y-p.size_y/2,p.global_x+p.size_x/2,p.global_y+p.size_y/2) for p in allp if p.net_name!='GND' and (L in p.layers or '*.Cu' in p.layers)]
    return unary_union(o)
O={L:obst(L) for L in ('F.Cu','B.Cu')}
holes=unary_union([Point(x,y).buffer(s/2) for x,y,s,n in vias]+[Point(p.global_x,p.global_y).buffer(max(p.size_x,p.size_y)/2) for p in allp if p.drill])
# MAINS_ISO keepout polygon(s)
iso=[]
for m in re.finditer(r'\(zone[\s\S]*?\(name "MAINS_ISO[^"]*"\)[\s\S]*?\(pts([\s\S]*?)\)\s*\)\s*\)',t):
    from shapely.geometry import Polygon
    iso.append(Polygon([(float(a),float(b)) for a,b in re.findall(r'\(xy ([\d.-]+) ([\d.-]+)\)',m.group(1))]))
ISO=unary_union(iso).buffer(8.5) if iso else None
add='';CL=0.25
for ref,pad,L in want:
    p=[q for q in allp if q.component_ref==ref and q.pad_number==pad][0]
    x,y=p.global_x,p.global_y;done=False
    for ang in range(0,360,15):
        for ext in (0.65,0.9,1.2,1.5,1.9,2.4):
            a=math.radians(ang);ux,uy=math.cos(a),math.sin(a)
            # distance from centre to pad edge along direction
            e=min(abs(p.size_x/2/ux) if abs(ux)>1e-6 else 1e9,abs(p.size_y/2/uy) if abs(uy)>1e-6 else 1e9)
            vx,vy=x+ux*(e+ext),y+uy*(e+ext)
            V=Point(vx,vy).buffer(0.3);S=LineString([(x,y),(vx,vy)]).buffer(0.15)
            if any(V.buffer(CL).intersects(O[l]) for l in O) or S.buffer(CL).intersects(O[L]): continue
            if V.buffer(0.25).intersects(holes): continue
            if ISO is not None and V.intersects(ISO): continue
            others=unary_union([box(q.global_x-q.size_x/2,q.global_y-q.size_y/2,q.global_x+q.size_x/2,q.global_y+q.size_y/2) for q in allp if q is not p and q.net_name=='GND' and not q.drill])
            if V.intersects(others): continue
            vx,vy=round(vx,3),round(vy,3)
            add+='\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width 0.3)\n\t\t(layer "%s")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n'%(round(x,4),round(y,4),vx,vy,L,uuid.uuid4())
            add+='\t(via\n\t\t(at %g %g)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n'%(vx,vy,uuid.uuid4())
            vias.append((vx,vy,0.6,'GND'));holes=holes.union(Point(vx,vy).buffer(0.3))
            print(ref,pad,L,'via at',vx,vy,'ang',ang);done=True;break
        if done:break
    if not done: print(ref,pad,'NO SPACE')
t=t.rstrip();t=t[:-1]+add+')\n';open(dst,'w').write(t)
