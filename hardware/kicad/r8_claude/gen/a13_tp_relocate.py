"""RD-A13-04: free B.Cu space under the 74LVC logic cluster for decoupling by moving EVT test points (TP*, B.Cu, no electrical function besides
probing) out of a keep-free zone = 3.0 mm around every +3V3 VCC pad of the ICs whose ECO-DEC-1 loop exceeds 6 mm. Each TP moves to the nearest
spot outside the zone with a 0.15 mm courtyard margin (same side + THT), side and rotation kept. Usage: <pcb> <plan.json>"""
import sys, math, json
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import pcbparse as P
pcb, planf = sys.argv[1:3]; t = open(pcb).read(); plan = json.load(open(planf))
F = P.footprints(t); tht = {k for k, v in F.items() if 'thru_hole' in t[v['span'][0]:v['span'][1]]}
zone = []
for c, p in plan.items():
    if p['loop_mm'] > 6:
        v = [q for q in F[p['ic']]['pads'] if q[3] == '+3V3'][0]; zone.append((v[1], v[2]))
M = 0.15; X0, X1, Y0, Y1 = 100.5, 199.5, 100.0, 181.5
import re
HOLES = [(float(a), float(b), math.hypot(float(c) - float(a), float(d) - float(b))) for a, b, c, d in re.findall(r'\(gr_circle\s*\(center ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)[^\n]*?(?:\n[^\n]*?){0,6}Edge\.Cuts', t)]
def nearhole(b): return any(max(b[0] - x, 0, x - b[2]) ** 2 + max(b[1] - y, 0, y - b[3]) ** 2 < (r + 0.8) ** 2 for x, y, r in HOLES)   # A13 fix: mounting-hole edge clearance
def ov(a, b): return not (a[2] + M <= b[0] or b[2] + M <= a[0] or a[3] + M <= b[1] or b[3] + M <= a[1])
def inzone(b): return any(max(b[0] - x, 0, x - b[2]) ** 2 + max(b[1] - y, 0, y - b[3]) ** 2 < 9.0 for x, y in zone)
moved = []
for k in sorted(F):
    if not k.startswith('TP') or F[k]['layer'] != 'B.Cu': continue
    F = P.footprints(t); cb = P.courtyard(t, F[k])
    if not inzone(cb) and not nearhole(cb): continue
    others = {j: P.courtyard(t, f) for j, f in F.items() if j != k and (f['layer'] == 'B.Cu' or j in tht)}
    x0, y0 = F[k]['x'], F[k]['y']; best = None
    for r in range(1, 200):
        for a in range(0, 360, 10):
            dx = r * 0.25 * math.cos(math.radians(a)); dy = r * 0.25 * math.sin(math.radians(a))
            b = (cb[0] + dx, cb[1] + dy, cb[2] + dx, cb[3] + dy)
            if b[0] < X0 + 0.5 or b[2] > X1 - 0.5 or b[1] < Y0 + 0.5 or b[3] > Y1 - 0.5 or inzone(b) or nearhole(b): continue
            if any(ov(b, o) for o in others.values()): continue
            best = (r * 0.25, x0 + dx, y0 + dy); break
        if best: break
    t = P.move(t, k, round(best[1], 3), round(best[2], 3)); moved.append((k, round(best[0], 2)))
open(pcb, 'w').write(t); print('moved test points:', moved)
