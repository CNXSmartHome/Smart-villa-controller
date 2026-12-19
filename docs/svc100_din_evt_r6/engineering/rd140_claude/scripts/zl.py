"""zl.py BOARD OUT x0,y0,x1,y1 LAYER[,LAYER] ... : per-layer zoom with net labels (one panel per layer arg)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pcbgeom, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import box
b=pcbgeom.load(sys.argv[1]); out=sys.argv[2]; x0,y0,x1,y1=map(float,sys.argv[3].split(',')); Ls=sys.argv[4:]
R=box(x0,y0,x1,y1)
fig,axs=plt.subplots(1,len(Ls),figsize=(10*len(Ls),10*(y1-y0)/(x1-x0)+0.5))
if len(Ls)==1: axs=[axs]
col={'F.Cu':'#d62828','B.Cu':'#1d6fd6','In2.Cu':'#e07b00','In1.Cu':'#2a9d2a','In3.Cu':'#7a3db8','In4.Cu':'#2a9d2a'}
def draw(ax,g,**k):
  for x in (g.geoms if hasattr(g,'geoms') else [g]):
    if x.geom_type=='Polygon': ax.fill(*x.exterior.xy,**k)
for ax,Lspec in zip(axs,Ls):
  lays=Lspec.split(',')
  for t in b.tracks:
    if t.layers[0] in lays and t.geom.intersects(R):
      draw(ax,t.geom,color=col.get(t.layers[0],'#999'),alpha=.55,lw=0)
  done=set()
  for t in b.tracks:
    if t.layers[0] in lays and t.geom.intersects(R) and t.geom.length>0.8 and (t.net,round(t.geom.centroid.x),round(t.geom.centroid.y)) not in done:
      done.add((t.net,round(t.geom.centroid.x),round(t.geom.centroid.y))); c=t.geom.centroid; ax.text(c.x,c.y,t.net[:10],fontsize=6,color='k')
  for p in b.pads:
    if p.geom.intersects(R) and set(p.layers)&set(lays+['*.Cu']):
      draw(ax,p.geom,color='#c9a227',alpha=.8,lw=0); c=p.geom.centroid; ax.text(c.x,c.y,p.label+'\n'+(p.net or '')[:9],fontsize=5.5,ha='center',va='center')
  for v in b.vias:
    if v.geom.intersects(R):
      draw(ax,v.geom,color='#2a9d2a',alpha=.9,lw=0); c=v.geom.centroid; ax.text(c.x,c.y,v.net[:8],fontsize=5,color='g')
  ax.set_title(Lspec); ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.minorticks_on(); ax.grid(which='minor',alpha=.1)
plt.tight_layout(); plt.savefig(out,dpi=80)
