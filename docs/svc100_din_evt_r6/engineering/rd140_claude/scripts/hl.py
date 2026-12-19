"""hl.py BOARD OUT x0,y0,x1,y1 NET[,NET..] : all copper faint (F red,B blue,In2 orange), chosen nets bold with labels."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pcbgeom, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import box
b=pcbgeom.load(sys.argv[1]); out=sys.argv[2]; x0,y0,x1,y1=map(float,sys.argv[3].split(',')); N=set(sys.argv[4].split(','))
R=box(x0,y0,x1,y1); col={'F.Cu':'#d62828','B.Cu':'#1d6fd6','In2.Cu':'#e07b00'}
fig,ax=plt.subplots(figsize=(18,18*(y1-y0)/(x1-x0)))
def draw(g,**k):
  for x in (g.geoms if hasattr(g,'geoms') else [g]):
    if x.geom_type=='Polygon': ax.fill(*x.exterior.xy,**k)
for t in b.tracks:
  if t.geom.intersects(R) and t.layers[0] in col: draw(t.geom,color=col[t.layers[0]],alpha=.9 if t.net in N else .15,lw=0)
for p in b.pads:
  if p.geom.intersects(R): draw(p.geom,color='#c9a227',alpha=.9 if p.net in N else .35,lw=0)
for v in b.vias:
  if v.geom.intersects(R): draw(v.geom,color='#2a9d2a',alpha=.9 if v.net in N else .3,lw=0)
for t in b.pads+b.tracks:
  if t.net in N and t.geom.intersects(R): c=t.geom.centroid; ax.text(c.x,c.y,t.net+('' if t.kind!='pad' else ' '+t.label),fontsize=6)
ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_aspect('equal'); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(out,dpi=70)
