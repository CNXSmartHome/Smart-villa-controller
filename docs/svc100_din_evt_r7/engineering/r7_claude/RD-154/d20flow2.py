"""RD-154 trial, copper-continuous flow-through: D20 at (113.5,123,0) on B.Cu; P row pad1-pad6 and N row pad3-pad4 joined
by B.Cu copper under the package (no reliance on the internal connection); east and west halves of the pair are routed
to the D20 rows only; VBUS pin 5 leaves west to a via and is routed to the VBUS net (U0RXD may be re-routed)."""
import sys; sys.path.insert(0, '../pipe')
_a = sys.argv[:]; sys.argv = ['neglib', 'x', 'y']
import neglib as N
sys.argv = _a
from ed import Ed
from shapely.geometry import Point, box
IN, OUT = sys.argv[1], sys.argv[2]
E = Ed(IN)
E.delete(segs=lambda d: d['net']=='USB_N' and d['layer']=='In2.Cu' and abs(d['p'][1]-122.024)<0.01 and abs(d['q'][1]-122.024)<0.01 and max(d['p'][0],d['q'][0])<=118.81)
E.delete(segs=lambda d: d['layer']=='In2.Cu' and d['net'] in ('USB_P','USB_N') and abs(d['p'][0]-d['q'][0])<0.01 and abs(d['p'][0]-(112.63 if d['net']=='USB_P' else 112.27))<0.01 and min(d['p'][1],d['q'][1])>118.4)
E.seg('USB_P', 'B.Cu', 0.16, [(114.6375, 122.05), (112.3625, 122.05)])
E.seg('USB_N', 'B.Cu', 0.16, [(114.6375, 123.95), (112.3625, 123.95)])
E.seg('VBUS', 'B.Cu', 0.25, [(112.3625, 123.0), (110.9, 123.0)]); E.via('VBUS', 110.9, 123.0)
E.save(OUT + '.s2'); T = open(OUT + '.s2').read()
N.a.soft = 200; N.override['VBUS'] = 0.25
D = box(111.6, 121.6, 115.4, 124.4)
def ind20(x): return x.geom.centroid.within(D) and x.kind != 'via'
def link(T, net, a_sel, b_sel):
    b = N.load(T); cs = N.comps(b, net)
    A = [x for c in cs for x in c if a_sel(x)]; B = [x for c in cs for x in c if b_sel(x)]
    assert A and B, (net, len(A), len(B))
    for m in (4, 8, 14):
        N.a.margin = m; r = N.route(b, net, A, B, {})
        if r is not None and not r[2]: return N.apply(T, net, *r[:2], r[2], *r[3:]), (len(r[0]), len(r[1]))
        if r is not None: print(net, 'needs rip', sorted({x.net for x in b.tracks + b.vias if x.uuid in r[2]}))
    return None, None
east = lambda x: x.geom.centroid.x > 115.5 and x.geom.centroid.y > 116.0 and not ind20(x)
west = lambda x: x.geom.centroid.x < 113.5 and x.geom.centroid.y < 119.0 and not ind20(x)
log = []
for net, a, bsel in [('USB_P', east, ind20), ('USB_N', east, ind20), ('USB_N', west, ind20), ('USB_P', west, ind20)]:
    T2, r = link(T, net, a, bsel)
    if T2 is None: open(OUT + '.partial', 'w').write(T); raise SystemExit('FAIL ' + net)
    T = T2; log.append((net, r)); print(net, r, flush=True)
# VBUS: via -> rest, allowing U0RXD to be re-routed
isvia = lambda x: x.kind == 'via' and x.geom.centroid.distance(Point(110.9, 123.0)) < 0.01
T2, r = link(T, 'VBUS', isvia, lambda x: x.net == 'VBUS' and not ind20(x) and not isvia(x) and x.geom.centroid.distance(Point(112.36, 123.0)) > 1.6)
if T2 is None:
    b = N.load(T); T = N.apply(T, '', [], [], {x.uuid for x in b.tracks + b.vias if x.net == 'U0RXD'}, 0, 0, 0); print('U0RXD ripped')
    T2, r = link(T, 'VBUS', isvia, lambda x: x.net == 'VBUS' and not ind20(x) and not isvia(x) and x.geom.centroid.distance(Point(112.36, 123.0)) > 1.6)
    if T2 is None: open(OUT + '.partial', 'w').write(T); raise SystemExit('FAIL VBUS')
    T = T2; print('VBUS', r)
    for _ in range(8):
        b = N.load(T); cs = N.comps(b, 'U0RXD')
        if len(cs) < 2: break
        cs.sort(key=len); A = cs[0]; B = [x for c in cs[1:] for x in c]; ok = False
        for m in (4, 8, 14, 20):
            N.a.margin = m; rr = N.route(b, 'U0RXD', A, B, {})
            if rr is not None and not rr[2]: T = N.apply(T, 'U0RXD', *rr[:2], rr[2], *rr[3:]); ok = True; print('U0RXD', len(rr[0]), len(rr[1])); break
        if not ok: open(OUT + '.partial', 'w').write(T); raise SystemExit('FAIL U0RXD')
else:
    T = T2; print('VBUS', r)
open(OUT, 'w').write(N.prune_dangling(T)); print('OK')
