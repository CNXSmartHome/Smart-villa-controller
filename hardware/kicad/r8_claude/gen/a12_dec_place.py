"""RD-A12-06: re-place the 25 ECO-DEC-1 caps (C62-C86) for zero courtyard conflict with a 0.15 mm margin (same-side parts and all
THT parts) and the shortest decoupling loop: score = |cap +3V3 pad - IC VCC pad| + |cap GND pad - nearest IC GND pad|
(+1.0 mm penalty per via pair when the cap sits on the opposite side under the IC).
Writes a placement plan (JSON) that is applied with KiCad move_component (rotation/flip handled by KiCad)."""
import sys, math, json, re
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import pcbparse as P
t = open(sys.argv[1]).read(); F = P.footprints(t)
X0, X1, Y0, Y1 = 100.5, 199.5, 100.0, 181.5
tht = {k for k, v in F.items() if 'thru_hole' in t[v['span'][0]:v['span'][1]]}
dec = [f'C{i}' for i in range(62, 87)]
import xml.etree.ElementTree as ET
ic_of = {c.get('ref'): re.search(r'decoupling (U\d+)', c.findtext('value')).group(1)
         for c in ET.parse(sys.argv[2]).getroot().iter('comp') if c.get('ref') in dec}
M = 0.15; HW, HH = 1.48, 0.73   # 0603 courtyard half sizes (KiCad C_0603_1608Metric)
fixed = {k: P.courtyard(t, v) for k, v in F.items() if k not in dec}
def ov(a, b): return not (a[2] + M <= b[0] or b[2] + M <= a[0] or a[3] + M <= b[1] or b[3] + M <= a[1])
placed = {}; plan = {}
def pads(x, y, rot, side, pin1_is_vcc):
    a = math.radians(-rot); s = -1 if side == 'B.Cu' else 1
    pts = []
    for dx in (-0.775, 0.775):
        dx *= s; pts.append((x + dx * math.cos(a), y + dx * math.sin(a)))
    return (pts[0], pts[1]) if pin1_is_vcc else (pts[1], pts[0])
order = sorted(dec, key=lambda c: int(c[1:]))
for c in order:
    u = F[ic_of[c]]
    vcc = [p for p in u['pads'] if p[3] == '+3V3'][0]; gnds = [p for p in u['pads'] if p[3] == 'GND']
    p1 = next(p for p in F[c]['pads'] if p[0] == '1'); pin1_vcc = p1[3] == '+3V3'
    best = None
    for ix in range(-36, 37):
        for iy in range(-36, 37):
            x = vcc[1] + ix * 0.25; y = vcc[2] + iy * 0.25
            for side, pen in ((u['layer'], 0.0), ('B.Cu' if u['layer'] == 'F.Cu' else 'F.Cu', 1.0)):
             for rot in (0, 90, 180, 270):
                hw, hh = (HW, HH) if rot in (0, 180) else (HH, HW)
                box = (x - hw, y - hh, x + hw, y + hh)
                if box[0] < X0 + 0.5 or box[2] > X1 - 0.5 or box[1] < Y0 + 0.5 or box[3] > Y1 - 0.5: continue
                if any(ov(box, b) for k, b in fixed.items() if F[k]['layer'] == side or k in tht): continue
                if any(ov(box, b) for k, (b, s2) in placed.items() if s2 == side): continue
                pv, pg = pads(x, y, rot, side, pin1_vcc)
                d = pen + math.hypot(pv[0] - vcc[1], pv[1] - vcc[2]) + min(math.hypot(pg[0] - g[1], pg[1] - g[2]) for g in gnds)
                if best is None or d < best[0]: best = (d, x, y, rot, box, math.hypot(pv[0] - vcc[1], pv[1] - vcc[2]), side)
    d, x, y, rot, box, dv, side = best
    placed[c] = (box, side)
    plan[c] = dict(ic=ic_of[c], layer=side, x=round(x, 3), y=round(y, 3), rot=rot, loop_mm=round(d, 2), vcc_mm=round(dv, 2))
    print(c, plan[c])
json.dump(plan, open(sys.argv[3], 'w'), indent=1)
