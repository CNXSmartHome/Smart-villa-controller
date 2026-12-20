"""spi_geo.py BOARD : RD-153 geometric facts for the Ethernet SPI nets: length per layer, vias, reference-plane
coverage under each track (adjacent plane fill within +/-0.5 mm of the centre line), and distance from each signal via
to the nearest GND via (return-current transition)."""
import sys, math
sys.path.insert(0, '../pipe')
import pcbgeom
from shapely.geometry import Point
from shapely.ops import unary_union
from collections import defaultdict
b = pcbgeom.load(sys.argv[1])
fill = defaultdict(list)
for z in b.zones:
    if z['keepout']: continue
    for L, g in z['fills']: fill[(L, z['net'])].append(g)
fill = {k: unary_union(v) for k, v in fill.items()}
REF = {'F.Cu': [('In1.Cu', 'GND')], 'In2.Cu': [('In1.Cu', 'GND'), ('In3.Cu', '+3V3')], 'B.Cu': [('In4.Cu', 'GND')]}
gndv = [v for v in b.vias if v.net == 'GND']
NETS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['ETH_SCLK', 'ETH_MOSI', 'ETH_MISO', 'ETH_CS', 'LAN_SCLK_B', 'LAN_MOSI_B', 'LAN_SCLK', 'LAN_MOSI', 'LAN_CS']
for n in NETS:
    tr = [t for t in b.tracks if t.net == n]; vs = [v for v in b.vias if v.net == n]
    per = defaultdict(float); cov = {}
    for t in tr:
        L = t.layers[0]; per[L] += t.geom.length / 1  # buffered polygon length ~ 2x; fix below
    lens = defaultdict(float); covered = defaultdict(float)
    for t in tr:
        L = t.layers[0]; cl = t.geom.minimum_rotated_rectangle
        # centre-line length from polygon: area / width
        w = t.raw and None
    # recompute from raw coordinates
    import re
    for t in tr:
        L = t.layers[0]
        m = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)', t.raw)
        if not m: continue
        x1, y1, x2, y2 = map(float, m.groups()); ln = math.dist((x1, y1), (x2, y2)); lens[L] += ln
        from shapely.geometry import LineString
        cl = LineString([(x1, y1), (x2, y2)])
        for RL, RN in REF.get(L, []):
            g = fill.get((RL, RN))
            band = cl.buffer(0.5, cap_style=2)
            if ln > 0 and g is not None: covered[(L, RL)] += ln * (band.intersection(g).area / band.area)
    print('== %s: total %.1f mm, %d vias' % (n, sum(lens.values()), len(vs)))
    for L in lens:
        refs = ', '.join('%s %s %.0f%%' % (RL, RN, 100 * covered[(L, RL)] / lens[L]) for RL, RN in REF.get(L, []))
        print('   %-7s %6.1f mm   reference plane coverage (+/-0.5 mm): %s' % (L, lens[L], refs))
    for v in vs:
        c = v.geom.centroid; d = min(c.distance(g.geom.centroid) for g in gndv)
        print('   via (%.2f, %.2f): nearest GND via %.2f mm' % (c.x, c.y, d))
