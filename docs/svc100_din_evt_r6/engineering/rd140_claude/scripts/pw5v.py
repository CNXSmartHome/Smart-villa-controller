import sys; sys.path.insert(0,'/home/claude/rd97/pipe'); import ed, pcbgeom
from shapely.geometry import LineString
from shapely.strtree import STRtree
def conflicts(path, C, w=1.2):
    b=pcbgeom.load(path)
    g=LineString(C).buffer(w/2,join_style=2,mitre_limit=2)
    others=[x for x in b.pads+b.tracks+b.vias if x.net!='+5V' and 'In2.Cu' in x.layers]
    out=[]
    for x in others:
        d=x.geom.distance(g)
        if d<0.2: out.append((x.kind,x.net,x.label,round(d,3),[round(v,2) for v in x.geom.bounds]))
    return out
