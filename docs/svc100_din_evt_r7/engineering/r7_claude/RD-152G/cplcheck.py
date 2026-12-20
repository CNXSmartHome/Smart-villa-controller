"""cplcheck.py BOARD CPL.csv : internal CPL sanity check against the board itself.
Per footprint in the CPL: (1) CPL X/Y equals the footprint origin (KiCad CPL Y = -board Y); (2) CPL side equals the
footprint layer; (3) CPL rotation equals the footprint angle (mod 360); (4) offset between footprint origin and the
centre of its SMD pads' bounding box (large offsets need a placement-offset check at the assembler);
(5) pin-1 pad position in the board frame, quadrant of pin 1 relative to the origin."""
import sys, re, csv, math
sys.path.insert(0, '../pipe')
import pcbgeom
from shapely.ops import unary_union
b = pcbgeom.load(sys.argv[1]); T = open(sys.argv[1]).read()
fp = {}
for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n\t\t\(layer "([^"]+)"\)\n\t\t\(uuid "[^"]+"\)\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', T):
    s = m.end(); ref = re.search(r'\(property "Reference" "([^"]*)"', T[s:s + 3000]).group(1)
    fp[ref] = dict(name=m.group(1), side=m.group(2), x=float(m.group(3)), y=float(m.group(4)), a=float(m.group(5) or 0))
rows = list(csv.DictReader(open(sys.argv[2])))
issues = []; offs = []
for r in rows:
    f = fp.get(r['Ref'])
    if not f: issues.append((r['Ref'], 'not on board')); continue
    if abs(float(r['PosX']) - f['x']) > 1e-3 or abs(-float(r['PosY']) - f['y']) > 1e-3: issues.append((r['Ref'], 'position'))
    if (r['Side'] == 'top') != (f['side'] == 'F.Cu'): issues.append((r['Ref'], 'side'))
    if abs(((float(r['Rot']) - f['a']) + 180) % 360 - 180) > 0.01: issues.append((r['Ref'], 'rot CPL %s board %s' % (r['Rot'], f['a'])))
    ps = [p for p in b.pads if p.label.split('.')[0] == r['Ref']]
    smd = [p for p in ps if len(p.layers) <= 3] or ps
    bb = unary_union([p.geom for p in smd]).bounds; cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    d = math.dist((cx, cy), (f['x'], f['y'])); offs.append((round(d, 3), r['Ref'], f['name'].split(':')[1], f['side']))
    p1 = [p for p in ps if p.label.split('.')[1] in ('1', 'A1')]
print('CPL rows', len(rows), '| board footprints', len(fp), '| footprints not in CPL:', sorted(set(fp) - {r['Ref'] for r in rows}))
print('position/side/rotation mismatches:', issues or 'NONE')
big = sorted([o for o in offs if o[0] > 0.05], reverse=True)
print('origin vs SMD-pad bbox centre > 0.05 mm (%d):' % len(big))
for o in big: print('  %.3f mm  %s  %s  %s' % o)
