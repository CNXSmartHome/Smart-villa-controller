#!/usr/bin/env python3
"""Geometric R12 candidate screening, not native courtyard or DRC approval."""
import sys,json
from pathlib import Path
import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'hardware/kicad/svc100_din_main_evt/layout_scripts/audit'))
import pcbgeom
b=pcbgeom.load(sys.argv[1]); pads=[p for p in b.pads if p.label.startswith('R12.')]
items=[i for i in b.pads+b.tracks+b.vias if not i.label.startswith('R12.') and i.uuid!='492a6062-dded-45e0-9002-51fe4fd45faf']
obs=unary_union([i.geom for i in items if 'F.Cu' in i.layers]);allobs=unary_union([i.geom for i in items])
grid=np.array([(x,y) for x in np.arange(120,128,.1) for y in np.arange(107,116,.1)])
via_points=grid[shapely.distance(shapely.points(grid),allobs)>=.5]
result=[]
for angle in [0,90,180,270]:
 for x in np.arange(121,127.01,.25):
  for y in np.arange(108,115.01,.25):
   pp=[affinity.translate(affinity.rotate(p.geom,angle,origin=(123.25,110.95)),xoff=x-123.25,yoff=y-110.95) for p in pads]
   if any(p.distance(obs)<.25 for p in pp):continue
   routes=[]
   for j,p in enumerate(pp):
    candidates=sorted(via_points,key=lambda v:p.centroid.distance(Point(v)))
    for v in candidates:
     q=Point(v)
     if p.centroid.distance(q)>2:break
     if q.distance(unary_union(pp))<.35:continue
     line=LineString([p.centroid,q])
     if line.distance(obs)>=.375 and line.distance(pp[1-j])>=.375:
      routes.append(list(v));break
   if len(routes)==2 and Point(routes[0]).distance(Point(routes[1]))>=.75:
    result.append({'x':float(x),'y':float(y),'rotation_delta':angle,'vias':routes,'distance':round(Point(x,y).distance(Point(123.25,110.95)),3)})
print(json.dumps(sorted(result,key=lambda v:v['distance'])[:12],indent=2))
