"""spot.py BOARD REF x0,y0,x1,y1 tx,ty [--side F|B|both] [--free NET,NET] [--n 10]
Candidate legal positions for footprint REF in a box: courtyard clear of other courtyards on that side (0.05),
pads clear of other-net pads/tracks/vias on the pad layer by 0.25 mm (THT on all), outside MAINS_ISO+1, holes+3.
Nets in --free (and REF's own nets) are ignored as obstacles (they will be rerouted). Ranked by distance to tx,ty."""
import sys, math, argparse; sys.path.insert(0, __import__('os').path.dirname(__file__)); import pcbgeom, courtyard
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.strtree import STRtree
ap=argparse.ArgumentParser(); ap.add_argument('board'); ap.add_argument('ref'); ap.add_argument('box'); ap.add_argument('target')
ap.add_argument('--side',default='both'); ap.add_argument('--free',default=''); ap.add_argument('--n',type=int,default=10); ap.add_argument('--step',type=float,default=0.25)
a=ap.parse_args()
t=open(a.board).read(); b=pcbgeom.load(a.board); fp={f['ref']:f for f in b.footprints}
f=fp[a.ref]; mypads=[p for p in b.pads if p.label.split('.')[0]==a.ref]
court={r:g for r,s,g in courtyard.all_courts(t)}; side0='F' if f['layer'].startswith('F') else 'B'
mynets={p.net for p in mypads}; free=set(x for x in a.free.split(',') if x)
iso=[Polygon(z['outline']) for z in b.zones if z['name']=='MAINS_ISO'][0].buffer(1.0)
holes=unary_union([Point(q['x'],q['y']).buffer(3.0) for q in b.footprints if q['ref'].startswith('H')]+list(b.npth))
x0,y0,x1,y1=map(float,a.box.split(',')); tx,ty=map(float,a.target.split(','))
sides=['F','B'] if a.side=='both' else [a.side]
c0=Point(f['x'],f['y'])
res=[]
for S in sides:
    L='F.Cu' if S=='F' else 'B.Cu'
    oc=[g for r,g in court.items() if r!=a.ref and fp.get(r) and fp[r]['layer'].startswith(S)]
    ocu=unary_union(oc) if oc else Polygon()
    obs=[x.geom for x in b.pads if x.label.split('.')[0]!=a.ref and L in x.layers]+[x.geom for x in b.tracks+b.vias if x.net not in free and x.net not in mynets and L in x.layers]
    tr=STRtree(obs)
    cg=court.get(a.ref); pg=[p.geom for p in mypads]
    if S!=side0:   # flip to other side: mirror x about footprint origin
        cg=affinity.scale(cg,-1,1,origin=c0); pg=[affinity.scale(g,-1,1,origin=c0) for g in pg]
    nx=int((x1-x0)/a.step)+1; ny=int((y1-y0)/a.step)+1
    for i in range(nx):
        for j in range(ny):
            P=(x0+i*a.step,y0+j*a.step)
            for rot in (0,90,180,270):
                tf=lambda g: affinity.translate(affinity.rotate(g,rot,origin=c0),P[0]-c0.x,P[1]-c0.y)
                C=tf(cg)
                if C.intersects(iso) or C.intersects(holes) or C.distance(ocu)<0.05: continue
                ok=True
                for g in pg:
                    G=tf(g)
                    for k in tr.query(G.buffer(0.25)):
                        if G.distance(obs[int(k)])<0.25: ok=False;break
                    if not ok: break
                if ok: res.append((math.hypot(P[0]-tx,P[1]-ty),S,round(P[0],3),round(P[1],3),rot))
res.sort()
seen=[]
for r in res:
    if all(math.hypot(r[2]-s[2],r[3]-s[3])>1.0 for s in seen): seen.append(r)
    if len(seen)>=a.n: break
for r in seen: print('%s side=%s at=(%.2f,%.2f) rot+%d dist=%.1f'%(a.ref,r[1],r[2],r[3],r[4],r[0]))
print('total legal', len(res))
