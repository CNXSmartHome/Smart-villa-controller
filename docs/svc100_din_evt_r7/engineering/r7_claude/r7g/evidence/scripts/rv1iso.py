import re,sys,math
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../r7f/evidence/scripts'))
from chk import blocks,netof
P=sys.argv[1];s=open(P).read()
MAINS={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
fp=[b for b in blocks(s,'footprint') if '"Reference" "RV1"' in b][0]
ox,oy=map(float,re.search(r'\(at ([-\d.]+) ([-\d.]+)',fp).groups())
pads=[]
for p in blocks(fp,'pad'):
    x,y=map(float,re.search(r'\(at ([-\d.]+) ([-\d.]+)',p).groups()); d=float(re.search(r'\(drill ([\d.]+)',p).group(1))
    pads.append((ox+x,oy+y,netof(p),d))
print('RV1 pads',pads)
layers=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
res={}
for L in layers:
    geoms=[]
    for z in blocks(s,'zone'):
        n=netof(z)
        for fpoly in blocks(z,'filled_polygon'):
            if f'(layer "{L}")' not in fpoly: continue
            pts=[tuple(map(float,m)) for m in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)',fpoly)]
            if len(pts)>2: geoms.append((n,Polygon(pts).buffer(0)))
    for t in blocks(s,'segment'):
        if f'(layer "{L}")' not in t: continue
        a=tuple(map(float,re.search(r'\(start ([-\d.]+) ([-\d.]+)',t).groups()));b=tuple(map(float,re.search(r'\(end ([-\d.]+) ([-\d.]+)',t).groups()))
        w=float(re.search(r'\(width ([\d.]+)',t).group(1)); geoms.append((netof(t),LineString([a,b]).buffer(w/2)))
    for f in blocks(s,'footprint'):
        fx,fy,*r=map(float,re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?',f).group(0)[4:].split()) if True else 0
        ang=math.radians(r[0]) if r else 0
        for p in blocks(f,'pad'):
            ls=re.search(r'\(layers ([^)]*)\)',p).group(1)
            if not ('*.Cu' in ls or f'"{L}"' in ls): continue
            m=re.search(r'\(at ([-\d.]+) ([-\d.]+)',p); px,py=map(float,m.groups())
            sz=list(map(float,re.search(r'\(size ([\d.]+) ([\d.]+)',p).groups()))
            X=fx+px*math.cos(ang)+py*math.sin(ang); Y=fy-px*math.sin(ang)+py*math.cos(ang)
            geoms.append((netof(p),Point(X,Y).buffer(max(sz)/2)))
    for (x,y,n,d) in pads:
        me=Point(x,y).buffer(0.9)
        best={}
        for gn,g in geoms:
            if gn==n: continue
            cls='MAINS' if gn in MAINS else 'SELV/other'
            dd=me.distance(g)
            if cls not in best or dd<best[cls][0]: best[cls]=(dd,gn)
        res[(L,n)]=best
for k,v in res.items(): print(k,{c:(round(a,3),b) for c,(a,b) in v.items()})
