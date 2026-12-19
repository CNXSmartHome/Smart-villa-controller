"""courtyard.py : footprint courtyard polygons (F.CrtYd/B.CrtYd) from a .kicad_pcb, with rotation; overlap checker."""
import re, math, sys
from shapely.geometry import Polygon, LineString, MultiPoint
from shapely.ops import unary_union
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
def footprints(t):
    out = []
    for m in re.finditer(r'\n\t\(footprint ', t):
        a = m.start() + 2; e = bal(t, a); out.append((a, e, t[a:e]))
    return out
def court(blk):
    ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
    at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
    fx, fy, fr = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
    side = re.search(r'\n\t\t\(layer "([^"]+)"\)', blk).group(1)
    pts = []
    for g in re.finditer(r'\n\t\t\((fp_line|fp_rect|fp_poly|fp_circle)\b', blk):
        a = g.start() + 3; e = bal(blk, a); gb = blk[a:e]
        if 'CrtYd' not in gb: continue
        xy = [(float(x), float(y)) for x, y in re.findall(r'\((?:start|end|xy|center) ([-\d.]+) ([-\d.]+)\)', gb)]
        if gb.startswith('(fp_rect') and len(xy) == 2:
            (x0, y0), (x1, y1) = xy; xy = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        pts += xy
    if len(pts) < 3: return ref, side, None
    c, s = math.cos(math.radians(fr)), math.sin(math.radians(fr))
    P = [(fx + x * c + y * s, fy - x * s + y * c) for x, y in pts]
    return ref, side, MultiPoint(P).convex_hull
def all_courts(t):
    return [court(b) for _, _, b in footprints(t)]
def overlaps(t, refs=None):
    cs = [c for c in all_courts(t) if c[2] is not None]
    bad = []
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            a, b_ = cs[i], cs[j]
            if a[1] != b_[1]: continue
            if refs and a[0] not in refs and b_[0] not in refs: continue
            if a[2].intersection(b_[2]).area > 0.001: bad.append((a[0], b_[0], round(a[2].intersection(b_[2]).area, 3)))
    return bad
if __name__ == '__main__':
    t = open(sys.argv[1]).read(); print(overlaps(t, set(sys.argv[2:]) or None))
