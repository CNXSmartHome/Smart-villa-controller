#!/usr/bin/env python3
"""Bounded F.Cu escape search. Proposal only; native DRC remains authoritative.
No edits; excludes filled pours which native refill regenerates.
"""
import collections
import json
from pathlib import Path
import sys
import numpy as np
import shapely
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'hardware/kicad/svc100_din_main_evt/layout_scripts/audit'))
import pcbgeom
b=pcbgeom.load(sys.argv[1])
p=next(p for p in b.pads if p.label==(sys.argv[2] if len(sys.argv)>2 else 'R12.1'))
net=p.net
step=.05
xs=np.arange(119,128.001,step); ys=np.arange(108,115.001,step)
xx,yy=np.meshgrid(xs,ys)
points=shapely.points(xx.ravel(),yy.ravel())
other=[i for i in b.pads+b.tracks+b.vias if i.net!=net]
obs=unary_union([i.geom for i in other if 'F.Cu' in i.layers])
allobs=unary_union([i.geom for i in other])
free=(shapely.distance(points,obs)>=.375).reshape(xx.shape)
via=(shapely.distance(points,allobs)>=.5)&(shapely.distance(points,unary_union([i.geom for i in b.pads]))>=.35)
via=via.reshape(xx.shape)
start=(int(round((p.geom.centroid.y-108)/step)),int(round((p.geom.centroid.x-119)/step)))
q=collections.deque([start]); prev={start:None}; found=None
while q:
    u=q.popleft()
    if via[u]: found=u;break
    for dy,dx in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
        v=(u[0]+dy,u[1]+dx)
        if v in prev or not(0<=v[0]<len(ys) and 0<=v[1]<len(xs)) or not free[v]:continue
        a=(xs[u[1]],ys[u[0]]);c=(xs[v[1]],ys[v[0]])
        if LineString([a,c]).distance(obs)<.375:continue
        prev[v]=u;q.append(v)
path=[]
while found is not None:
    path.append([round(xs[found[1]],4),round(ys[found[0]],4)])
    found=prev[found]
path.reverse()
print(json.dumps({'visited':len(prev),'via_sites':int(via.sum()),'path':path,'clearance':.25,'width':.25,'via_diameter':.5},indent=2))
