import sys, re, math
sys.path.insert(0, '../pipe')
import pcbgeom, courtyard
from shapely.geometry import box, Point
from shapely import affinity
from shapely.ops import unary_union
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
T = open(sys.argv[1]).read(); b = pcbgeom.load(sys.argv[1])
loc = [(1.1375,-0.95,'USB_P'),(1.1375,0,'GND'),(1.1375,0.95,'USB_N'),(-1.1375,0.95,'USB_N'),(-1.1375,0,'VBUS'),(-1.1375,-0.95,'USB_P')]
def rot(x,y,a):
    r=math.radians(a); return (x*math.cos(r)+y*math.sin(r), -x*math.sin(r)+y*math.cos(r))
court = {r:g for r,s,g in courtyard.all_courts(T)}
fps = {f['ref']:f for f in b.footprints}
oc = unary_union([g for r,g in court.items() if r!='D20' and fps.get(r) and fps[r]['layer'].startswith('B')])
myc = court['D20']; f = fps['D20']
others = [o for o in b.pads+b.tracks+b.vias if not o.label.startswith('D20.') and ('B.Cu' in o.layers or o.kind=='via' or (o.kind=='pad' and len(o.layers)>3))]
edge = box(50,40,150,125).exterior
from shapely.geometry import Polygon as _P
KO = unary_union([_P(z['outline']) for z in b.zones if z['name']=='ENCL_BOTTOM_SUPPORTS'])
def pads_at(cx,cy,a):
    out=[]
    for x,y,n in loc:
        dx,dy=rot(x,y,a); X,Y=cx+dx,cy+dy
        g=affinity.rotate(box(-0.6625,-0.3,0.6625,0.3),-a,origin=(0,0)); g=affinity.translate(g,X,Y)
        out.append((g,n,X,Y))
    return out
def legal(cx,cy,a, removed=set()):
    ps=pads_at(cx,cy,a)
    c=affinity.translate(affinity.rotate(myc,-(a-f['rot']),origin=(f['x'],f['y'])),cx-f['x'],cy-f['y'])
    if c.intersects(oc): return 'courtyard'
    if c.intersects(KO): return 'keepout'
    for g,n,X,Y in ps:
        if g.distance(edge)<0.3: return 'edge'
        for o in others:
            if o.net==n or o.net in removed: continue
            cl=0.3 if (o.net in FIELD) else 0.2
            if o.geom.distance(g)<cl: return 'clr %s %s'%(o.net,o.kind)
    return 'OK'
if __name__=='__main__':
    rem=set(sys.argv[2].split(',')) if len(sys.argv)>2 else set()
    res=[]
    for a in (0,):
        for i in range(0,81):
            for j in range(0,41):
                cx=100+0.25*i; cy=112.0+0.25*j
                r=legal(cx,cy,a,rem)
                if r=='OK': res.append((abs(cy-118.0)+0.2*abs(cx-110),cx,cy,a))
    res.sort(); print(len(res)); print(res[:20])
