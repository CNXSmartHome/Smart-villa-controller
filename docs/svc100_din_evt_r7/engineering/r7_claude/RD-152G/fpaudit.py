"""fpaudit.py BOARD LIBDIR : for every footprint, compare each board pad (number, shape, size, relative position,
pad angle relative to footprint, layers) with the library footprint of the same name. Reports per-footprint findings."""
import re, sys, os, math, json
from collections import defaultdict
def blocks(t, key, depth_tab=None):
    i = 0
    while True:
        i = t.find('(' + key, i)
        if i < 0: return
        d = 0; j = i
        while True:
            c = t[j]
            if c == '(': d += 1
            elif c == ')':
                d -= 1
                if d == 0: break
            elif c == '"':
                j = t.find('"', j + 1)
            j += 1
        yield i, j + 1, t[i:j + 1]; i = j + 1
def pads(blk):
    out = []
    for _, _, p in blocks(blk, 'pad '):
        m = re.match(r'\(pad "([^"]*)" (\w+) (\w+)', p)
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', p)
        sz = re.search(r'\(size ([-\d.]+) ([-\d.]+)\)', p)
        lay = re.search(r'\(layers ([^)]*)\)', p)
        dr = re.search(r'\(drill ([^)]*)\)', p)
        rr = re.search(r'\(roundrect_rratio ([\d.]+)\)', p)
        out.append(dict(num=m.group(1), kind=m.group(2), shape=m.group(3), x=float(at.group(1)), y=float(at.group(2)), a=float(at.group(3) or 0),
                        w=float(sz.group(1)), h=float(sz.group(2)), layers=lay.group(1).replace('"', '').split() if lay else [], drill=dr.group(1) if dr else None))
    return out
B = open(sys.argv[1]).read(); LIB = sys.argv[2]
res = []
for s, e, f in blocks(B, 'footprint "'):
    if f.count('\n\t(footprint') : pass
    name = re.match(r'\(footprint "([^"]+)"', f).group(1)
    ref = re.search(r'\(property "Reference" "([^"]*)"', f).group(1)
    side = re.search(r'\(layer "([^"]+)"\)', f).group(1)
    fat = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', f)
    fa = float(fat.group(3) or 0)
    lib = os.path.join(LIB, name.split(':')[1] + '.kicad_mod')
    if not os.path.exists(lib): res.append((ref, name, side, fa, 'NO LIB FILE', [])); continue
    lp = {p['num'] + '#' + str(i): p for i, p in enumerate(pads(open(lib).read()))}
    bp = pads(f)
    issues = []
    L = pads(open(lib).read())
    if len(L) != len(bp): issues.append('pad count lib %d board %d' % (len(L), len(bp)))
    for i, (p, q) in enumerate(zip(L, bp)):
        # board pad stored: position relative to footprint (local, unrotated? KiCad stores local coords), angle absolute
        rel = (q['a'] - fa) % 360
        if side == 'B.Cu': pass
        if p['num'] != q['num']: issues.append('pad %d number lib %s board %s' % (i, p['num'], q['num']))
        if abs(p['x'] - q['x']) > 1e-3 or abs(p['y'] - q['y']) > 1e-3: issues.append('pad %s pos lib (%.3f,%.3f) board (%.3f,%.3f)' % (p['num'], p['x'], p['y'], q['x'], q['y']))
        if abs(p['w'] - q['w']) > 1e-3 or abs(p['h'] - q['h']) > 1e-3: issues.append('pad %s size lib %.3fx%.3f board %.3fx%.3f' % (p['num'], p['w'], p['h'], q['w'], q['h']))
        if abs(((rel - p['a']) + 180) % 360 - 180) > 0.01:
            d = (rel - p['a']) % 360
            sym = 'geometric no-op' if (d % 180 == 0 and p['shape'] in ('rect', 'roundrect', 'oval', 'circle')) or p['shape'] == 'circle' else 'GEOMETRY ROTATED'
            issues.append('pad %s angle rel-to-fp %.1f vs lib %.1f (%s)' % (p['num'], rel, p['a'], sym))
        if p['shape'] != q['shape']: issues.append('pad %s shape lib %s board %s' % (p['num'], p['shape'], q['shape']))
        if sorted(p['layers']) != sorted(q['layers']) and not (side == 'B.Cu'): issues.append('pad %s layers lib %s board %s' % (p['num'], p['layers'], q['layers']))
    res.append((ref, name, side, fa, 'OK' if not issues else 'DIFF', issues))
json.dump(res, open('fpaudit.json', 'w'), indent=1)
from collections import Counter
print('footprints', len(res), Counter(r[4] for r in res))
print('B.Cu at 180:', sum(1 for r in res if r[2] == 'B.Cu' and abs(r[3] % 360 - 180) < 0.01), ' all B.Cu:', sum(1 for r in res if r[2] == 'B.Cu'))
rot = [r for r in res if any('GEOMETRY ROTATED' in i for i in r[5])]
print('pads with true geometric rotation vs library:', [(r[0], r[1].split(':')[1], r[2], r[3]) for r in rot])
kinds = Counter()
for r in res:
    for i in r[5]: kinds[re.sub(r'pad \S+ ', 'pad * ', re.sub(r'[-\d.]+', '#', i))] += 1
print(kinds.most_common(20))
