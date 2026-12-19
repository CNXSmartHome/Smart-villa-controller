"""vspot.py BOARD NET x0,y0,x1,y1 [--ignore NET,NET] : legal through-via (0.6) centres for NET in box (all copper layers)."""
import sys, argparse; sys.path.insert(0, __import__('os').path.dirname(__file__)); import pcbgeom, numpy as np
from shapely.geometry import Point
from shapely.strtree import STRtree
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
ap=argparse.ArgumentParser(); ap.add_argument('b'); ap.add_argument('net'); ap.add_argument('box'); ap.add_argument('--ignore',default=''); ap.add_argument('--step',type=float,default=0.05); ap.add_argument('--d',type=float,default=0.6)
a=ap.parse_args(); b=pcbgeom.load(a.b); ig=set(x for x in a.ignore.split(',') if x)
its=[x for x in b.pads+b.tracks+b.vias if x.net!=a.net and x.net not in ig]
tr=STRtree([x.geom for x in its]); x0,y0,x1,y1=map(float,a.box.split(','))
out=[]
for x in np.arange(x0,x1+1e-9,a.step):
  for y in np.arange(y0,y1+1e-9,a.step):
    c=Point(x,y).buffer(a.d/2,16); ok=True
    for j in tr.query(c.buffer(0.3)):
      o=its[int(j)]; cl=0.3 if o.net in FIELD else 0.2
      if o.geom.distance(c)<cl: ok=False; break
    if ok and all(h.distance(c)>=0.25 for h in b.npth): out.append((round(x,3),round(y,3)))
print(len(out)); print(out[:400])
