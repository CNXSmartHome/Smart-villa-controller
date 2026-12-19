import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pcbgeom, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
b=pcbgeom.load(sys.argv[1]); out=sys.argv[2]; boxes=[tuple(map(float,x.split(','))) for x in sys.argv[3:]]
fig,axs=plt.subplots(1,len(boxes),figsize=(9*len(boxes),9))
if len(boxes)==1: axs=[axs]
def draw(ax,g,**k):
  for x in (g.geoms if hasattr(g,'geoms') else [g]):
    if x.geom_type=='Polygon': ax.fill(*x.exterior.xy,**k)
for ax,(x0,y0,x1,y1) in zip(axs,boxes):
  from shapely.geometry import box; R=box(x0,y0,x1,y1)
  for t in b.tracks:
    if t.geom.intersects(R): draw(ax,t.geom,color={'F.Cu':'#d62828','B.Cu':'#1d6fd6'}.get(t.layers[0],'#999'),alpha=.5,lw=0)
  for p in b.pads:
    if p.geom.intersects(R):
      draw(ax,p.geom,color='#c9a227',alpha=.85,lw=0); c=p.geom.centroid; ax.text(c.x,c.y,p.label+'\n'+(p.net or '')[:9],fontsize=5.5,ha='center',va='center')
  for v in b.vias:
    if v.geom.intersects(R): draw(ax,v.geom,color='#2a9d2a',alpha=.9,lw=0)
  for t in b.tracks:
    if t.geom.intersects(R) and t.net not in ('GND','+3V3'):
      c=t.geom.centroid
  ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_aspect('equal'); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(out,dpi=95)
