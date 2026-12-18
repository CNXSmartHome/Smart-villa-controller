#!/usr/bin/env python3
"""Offline selective routing trial. No zone refill or native DRC. Only selected SELV nets.
Uses conservative pad/track/via geometry from bundled pcbgeom; not a fabrication validator.
"""
import sys,math,heapq,uuid,re,collections
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from pcbgeom import load,connectivity,blocks
MAINS={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
LAYS=['F.Cu','B.Cu']; STEP=.05; WIDTH=.2; CL=.2

def add(t,s): return t.rstrip()[:-1]+'\n'+s+'\n)\n'
def remove(t,ids):
 for k in ['segment','via','arc']:
  for a,b,s in reversed(list(blocks(t,k))):
   if any(f'(uuid "{x}")' in s for x in ids): t=t[:a]+t[b:]
 return t

def route(b,net,source,goalcomp,margin=12,allowvia=True,via_cost=9,WIDTH=0.2):
 items,comp=connectivity(b); s=next(p for p in b.pads if p.label==source and p.net==net)
 targets=[p for i,p in enumerate(items) if comp[i]==goalcomp and p.net==net and p.kind in ('pad','track','via','arc')]
 start=s.geom.centroid; goals=unary_union([p.geom for p in targets]); q=goals.bounds
 x0=max(51,math.floor((min(start.x,q[0])-margin)*10)/10); x1=min(149,math.ceil((max(start.x,q[2])+margin)*10)/10)
 y0=max(41,math.floor((min(start.y,q[1])-margin)*10)/10); y1=min(124,math.ceil((max(start.y,q[3])+margin)*10)/10)
 rect=box(x0,y0,x1,y1); xs=np.arange(x0,x1+.001,STEP); ys=np.arange(y0,y1+.001,STEP); xx,yy=np.meshgrid(xs,ys); ny,nx=xx.shape
 allc=b.pads+b.tracks+b.vias
 iso=unary_union([Polygon(z['outline']).buffer(0) for z in b.zones if z['name']=='MAINS_ISO']+[p.geom.buffer(8.5) for p in allc if p.net in MAINS or p.label in ('J1.6','J1.8')]);
 # conservatively avoid mains map, mechanical holes and board boundary
 holes=[]
 for _,_,fp in blocks(b.text,'footprint'):
  m=re.search(r'\(property "Reference" "(H\d+)"',fp)
  if m:
   f=next(f for f in b.footprints if f['ref']==m.group(1)); holes.append(Point(f['x'],f['y']).buffer(2.5))
 forbidden=unary_union([iso]+holes)
 # reserve USB corridor in front layer and avoid front routing through its area
 corridor=Point(0,0).buffer(0.01)
 obs=[]; masks=[]; goalmask=[]; targetgeoms=[]
 for l in LAYS:
  o=unary_union([p.geom.buffer(.3 if p.net in {"485A","485B","RS_A","RS_B","PLS_T","DI1_T","DI2_T","DI3_T","DI4_T","+5V_FIELD"} else CL) for p in allc if l in p.layers and p.net!=net and p.geom.distance(rect)<2]+[forbidden]+([corridor] if l=='F.Cu' else [])); obs.append(o)
  masks.append(shapely.intersects_xy(o.buffer(WIDTH/2+.027),xx,yy))
  tg=unary_union([p.geom for p in targets if l in p.layers]);targetgeoms.append(tg)
  goalmask.append(shapely.intersects_xy(tg.buffer(-.015),xx,yy) & ~masks[-1])
 viaobs=unary_union([p.geom.buffer((.3 if p.net in {"485A","485B","RS_A","RS_B","PLS_T","DI1_T","DI2_T","DI3_T","DI4_T","+5V_FIELD"} else CL)+(.4 if WIDTH>=0.5 else .25)+.027) for p in allc if p.net!=net and p.geom.distance(rect)<2]+[p.geom.buffer(.30) for p in b.pads if p.geom.distance(rect)<2]+[p.geom.buffer(.4 + (0.15 if WIDTH>=0.5 else 0)) for p in b.vias if p.geom.distance(rect)<2]+[forbidden.buffer(.375),corridor.buffer(.375)])
 vm=shapely.intersects_xy(viaobs,xx,yy)
 # use exact pad center to start grid, only if segment is clear
 starts=[]
 for l in range(2):
  if LAYS[l] not in s.layers:continue
  xi=int(round((start.x-x0)/STEP));yi=int(round((start.y-y0)/STEP))
  for y in range(max(0,yi-2),min(ny,yi+3)):
   for x in range(max(0,xi-2),min(nx,xi+3)):
    if masks[l][y,x]:continue
    if LineString([start.coords[0],(xs[x],ys[y])]).buffer(WIDTH/2).intersects(obs[l]):continue
    starts.append((l,y,x))
 if not starts: print(net,source,'no escape');return None
 # heuristic Euclidean distance to target copper (lower bound)
 h=shapely.distance(shapely.points(xx,yy),goals); dist={}; prev={}; heap=[]
 for v in starts:dist[v]=0;heapq.heappush(heap,(h[v[1],v[2]],0,v))
 end=None; count=0
 while heap:
  _,g,v=heapq.heappop(heap)
  if g!=dist.get(v):continue
  l,y,x=v;count+=1
  if goalmask[l][y,x]:end=v;break
  if count>450000:break
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(0,0)]:
   if dx==dy==0:
    if not allowvia or vm[y,x] or masks[1-l][y,x]:continue
    u=(1-l,y,x);cost=via_cost
   else:
    X=x+dx;Y=y+dy
    if not (0<=X<nx and 0<=Y<ny) or masks[l][Y,X]:continue
    if dx and dy and (masks[l][y,X] or masks[l][Y,x]):continue
    u=(l,Y,X);cost=STEP*math.hypot(dx,dy)*(1 if l==0 else 1.15)
   ng=g+cost
   if ng+1e-9<dist.get(u,1e20):dist[u]=ng;prev[u]=v;heapq.heappush(heap,(ng+h[u[1],u[2]],ng,u))
 if end is None:print(net,source,'no route',count);return None
 path=[end]
 while path[-1] in prev:path.append(prev[path[-1]])
 path.reverse(); coords=lambda v:(round(float(xs[v[2]]),4),round(float(ys[v[1]]),4));
 # compress collinear, exact check every segment
 groups=[]; p=[start.coords[0],coords(path[0])]; ll=path[0][0]; vv=[]
 for a,c in zip(path,path[1:]):
  if c[0]!=a[0]:groups.append((ll,p));vv.append(coords(a));ll=c[0];p=[coords(c)]
  else:p.append(coords(c))
 groups.append((ll,p)); out=[]; length=0
 for l,pts in groups:
  # line-of-sight shortcut only with 45-degree/orthogonal geometry (except exact pad center escape)
  simp=[pts[0]]
  for i in range(1,len(pts)-1):
   a=simp[-1];c=pts[i];d=pts[i+1]
   if math.dist(a,c)<1e-7:continue
   cross=(c[0]-a[0])*(d[1]-c[1])-(c[1]-a[1])*(d[0]-c[0]);
   if abs(cross)>1e-7:simp.append(c)
  simp.append(pts[-1])
  for a,c in zip(simp,simp[1:]):
   if math.dist(a,c)<1e-7:continue
   g=LineString([a,c]).buffer(WIDTH/2)
   if g.intersects(obs[l]):print('exact clearance FAIL',net,a,c);return None
   length+=math.dist(a,c);out.append(f'\t(segment (start {a[0]:.6f} {a[1]:.6f}) (end {c[0]:.6f} {c[1]:.6f}) (width {WIDTH}) (layer "{LAYS[l]}") (net "{net}") (uuid "{uuid.uuid4()}"))')
 VS,VD=(0.8,0.4) if WIDTH>=0.5 else (0.5,0.25)
 for x,y in vv:out.append(f'\t(via (at {x} {y}) (size {VS}) (drill {VD}) (layers "F.Cu" "B.Cu") (net "{net}") (uuid "{uuid.uuid4()}"))')
 print(net,source,'added',len(out)-len(vv),'segments',len(vv),'vias',round(length,2),'mm',flush=True)
 return '\n'.join(out)

WIDE={'+5V':0.6,'+5V_PSU':0.6,'RLY_5V':0.6,'LAN_3V3':0.4,'VBUS':0.4}
def run(src,dst,maxrounds=3):
 t=Path(src).read_text(); temp=Path(dst);temp.write_text(t)
 for rnd in range(maxrounds):
  prog=0; b=load(temp); items,c=connectivity(b)
  bynet=collections.defaultdict(list)
  for i,p in enumerate(items):
   if p.kind=='pad' and p.net and p.net not in ('GND','+3V3') and p.net not in MAINS: bynet[p.net].append(i)
  todo=[]
  for net,idx in bynet.items():
   comps=collections.Counter(c[i] for i in idx)
   if len(comps)<2: continue
   main=comps.most_common(1)[0][0]
   for i in idx:
    if c[i]!=main: todo.append((net,items[i].label,main)); 
  seen=set()
  for net,src_label,main in todo:
   b=load(temp); items,c=connectivity(b)
   si=next((i for i,p in enumerate(items) if p.kind=='pad' and p.label==src_label and p.net==net),None)
   if si is None: continue
   comps=collections.Counter(c[i] for i,p in enumerate(items) if p.net==net and p.kind=='pad')
   if len(comps)<2: continue
   others=[k for k,_ in comps.most_common() if k!=c[si]]
   if not others: continue
   r=route(b,net,src_label,others[0],WIDTH=WIDE.get(net,0.2))
   if r: t=add(t,r);temp.write_text(t);prog+=1
  print('round',rnd,'progress',prog,flush=True)
  if not prog: break
if __name__=='__main__':run(*sys.argv[1:])
