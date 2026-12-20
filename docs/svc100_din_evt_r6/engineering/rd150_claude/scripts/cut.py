"""cut.py BOARD X y0 y1 : free intervals along vertical line x=X on F/In2/B for a 0.2 mm track (clearance 0.2), listing blockers."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pcbgeom
from shapely.geometry import LineString
b=pcbgeom.load(sys.argv[1]); X=float(sys.argv[2]); y0,y1=float(sys.argv[3]),float(sys.argv[4])
L=LineString([(X,y0),(X,y1)])
for lay in ['F.Cu','In2.Cu','B.Cu']:
    iv=[]
    for it in b.pads+b.tracks+b.vias:
        if lay not in it.layers and not (it.kind=='pad' and len(it.layers)>1 and any('*' in l for l in it.layers)): continue
        g=it.geom.buffer(0.3)
        x=g.intersection(L)
        if x.is_empty: continue
        lo,hi=x.bounds[1],x.bounds[3]; iv.append((lo,hi,it.net,getattr(it,'label','')))
    iv.sort()
    # free gaps
    cur=y0; gaps=[]; blk=[]
    for lo,hi,n,l in iv:
        if lo>cur+1e-6: gaps.append((round(cur,2),round(lo,2)))
        cur=max(cur,hi)
    if cur<y1: gaps.append((round(cur,2),y1))
    print(lay,'free centre-line intervals:',gaps)
    print('   blockers:',[ (round(lo,1),n) for lo,hi,n,l in iv])
