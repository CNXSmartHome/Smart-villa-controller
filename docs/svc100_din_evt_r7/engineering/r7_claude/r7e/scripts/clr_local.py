import sys; sys.path.insert(0,'pipe'); import pcbgeom as P
from shapely.geometry import box
B=P.load(sys.argv[1]); X0,Y0,X1,Y1=map(float,sys.argv[2:6])
reg=box(X0,Y0,X1,Y1)
items=[x for x in B.pads+B.tracks+B.vias if x.geom.intersects(reg)]
bad=[]
for i,a in enumerate(items):
    for b in items[i+1:]:
        if a.net==b.net and a.net: continue
        if not set(a.layers)&set(b.layers): continue
        d=a.geom.distance(b.geom)
        if d<0.2-1e-6: bad.append((round(d,3),a.label,a.net,b.label,b.net,sorted(set(a.layers)&set(b.layers))[:2]))
for x in sorted(bad)[:40]: print(x)
print('violations <0.2:',len(bad),'items',len(items))
