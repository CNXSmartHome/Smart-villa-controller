#!/usr/bin/env python3
"""EVT-R6: add short stub + through via (0.6/0.3) from listed SMD pads of NET to its inner plane.
usage: plane_taps.py in.kicad_pcb out.kicad_pcb NET [--w 0.4] REF.PAD[:nvias] ...
Checks per via: clear (>=0.25 mm) of every other-net copper on F.Cu/B.Cu (tracks, vias, pads),
not touching any SMD pad (no via-in-pad), >=0.25 mm from any hole, outside MAINS_ISO."""
import sys,re,math,uuid
sys.path.insert(0,'/tmp/krt/py_router')
from kicad_parser import parse_kicad_pcb
from shapely.geometry import LineString,box,Point,Polygon
from shapely.ops import unary_union
a=sys.argv[1:];src,dst,NET=a[:3];rest=a[3:];W=0.4
if '--w' in rest: i=rest.index('--w');W=float(rest[i+1]);del rest[i:i+2]
d=parse_kicad_pcb(src);t=open(src).read()
segs=re.findall(r'\(segment\s+\(start ([\d.-]+) ([\d.-]+)\)\s+\(end ([\d.-]+) ([\d.-]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net "([^"]+)"\)',t)
vias=[(float(x),float(y),float(s),n) for x,y,s,n in re.findall(r'\(via\s+\(at ([\d.-]+) ([\d.-]+)\)\s+\(size ([\d.]+)\)[\s\S]*?\(net "([^"]+)"\)',t)]
allp=[p for ps in d.pads_by_net.values() for p in ps]
def pbox(p): return box(p.global_x-p.size_x/2,p.global_y-p.size_y/2,p.global_x+p.size_x/2,p.global_y+p.size_y/2)
def obst(L):
    o=[LineString([(float(a),float(b)),(float(c),float(e))]).buffer(float(w)/2) for a,b,c,e,w,l,n in segs if l==L and n!=NET]
    o+=[Point(x,y).buffer(s/2) for x,y,s,n in vias if n!=NET]
    o+=[pbox(p) for p in allp if p.net_name!=NET and (L in p.layers or '*.Cu' in p.layers)]
    return unary_union(o)
O={L:obst(L) for L in ('F.Cu','B.Cu')}
smd=unary_union([pbox(p) for p in allp if not p.drill])
holes=unary_union([Point(x,y).buffer(s/2) for x,y,s,n in vias]+[Point(p.global_x,p.global_y).buffer(max(p.size_x,p.size_y)/2) for p in allp if p.drill])
iso=[]
for z in re.finditer(r'\(zone\b[\s\S]*?\n\t\)',t):
    if '(name "MAINS_ISO' in z.group(0):
        iso.append(Polygon([(float(x),float(y)) for x,y in re.findall(r'\(xy ([\d.-]+) ([\d.-]+)\)',z.group(0))]).buffer(0))
ISO=unary_union(iso); print('MAINS_ISO polys',len(iso))
add='';CL=float(__import__('os').environ.get('CL','0.25'));log=[]
for spec in rest:
    rp,_,nv=spec.partition(':');nv=int(nv or 1);ref,pad=rp.split('.',1)
    p=[q for q in allp if q.component_ref==ref and q.pad_number==pad][0]
    L='F.Cu' if 'F.Cu' in p.layers else 'B.Cu'
    x,y=p.global_x,p.global_y;got=0
    for ext in (0.55,0.8,1.1,1.5,2.0,2.6,3.2,4.0):
        for ang in range(0,360,15):
            if got>=nv: break
            r=math.radians(ang);ux,uy=math.cos(r),math.sin(r)
            e=min(abs(p.size_x/2/ux) if abs(ux)>1e-6 else 1e9,abs(p.size_y/2/uy) if abs(uy)>1e-6 else 1e9)
            vx,vy=round(x+ux*(e+ext),3),round(y+uy*(e+ext),3)
            V=Point(vx,vy).buffer(0.3);S=LineString([(x,y),(vx,vy)]).buffer(W/2)
            if any(V.buffer(CL).intersects(O[l]) for l in O) or S.buffer(CL).intersects(O[L]): continue
            if V.buffer(0.25).intersects(holes) or V.intersects(smd.difference(pbox(p).buffer(-0.0))) and not V.intersects(pbox(p)) : continue
            if V.intersects(smd): continue
            if V.buffer(0.5).intersects(ISO): continue
            add+='\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'%(round(x,4),round(y,4),vx,vy,W,L,NET,uuid.uuid4())
            add+='\t(via\n\t\t(at %g %g)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'%(vx,vy,NET,uuid.uuid4())
            vias.append((vx,vy,0.6,NET));holes=holes.union(Point(vx,vy).buffer(0.3))
            O={LL:unary_union([O[LL],S]) if LL!=L else O[LL] for LL in O}  # own stub blocks other-layer? no: keep
            log.append((ref,pad,L,vx,vy,round(ext,2)));got+=1
    if got<nv: log.append((ref,pad,L,'ONLY %d/%d'%(got,nv)))
for l in log: print(*l)
t=t.rstrip();t=t[:-1]+add+')\n';open(dst,'w').write(t)
