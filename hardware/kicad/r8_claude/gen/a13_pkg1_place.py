"""RD-A13-03: re-place the 5 SSOP-8 latches after ECO-PKG-1 (larger courtyard 5.5 x 3.3 mm) at the nearest spot with a 0.25 mm courtyard
margin to same-side parts and all THT parts, rotation kept (0), side kept (F.Cu). Minimises displacement. Usage: <pcb>"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import pcbparse as P
f = sys.argv[1]; t = open(f).read(); F = P.footprints(t)
tht = {k for k, v in F.items() if 'thru_hole' in t[v['span'][0]:v['span'][1]]}
M = 0.25; X0, X1, Y0, Y1 = 100.5, 199.5, 100.0, 181.5
def ov(a, b): return not (a[2] + M <= b[0] or b[2] + M <= a[0] or a[3] + M <= b[1] or b[3] + M <= a[1])
movers = ['U5', 'U15', 'U19', 'U22', 'U25']
for ref in movers:
    F = P.footprints(t); c0 = P.courtyard(t, F[ref]); x0, y0 = F[ref]['x'], F[ref]['y']
    dx0, dy0 = c0[0] - x0, c0[1] - y0; w, h = c0[2] - c0[0], c0[3] - c0[1]
    others = {k: P.courtyard(t, v) for k, v in F.items() if k != ref and (v['layer'] == 'F.Cu' or k in tht)}
    best = None
    for r in range(0, 120):
        for a in range(0, 360, 10):
            x = x0 + r * 0.25 * math.cos(math.radians(a)); y = y0 + r * 0.25 * math.sin(math.radians(a))
            box = (x + dx0, y + dy0, x + dx0 + w, y + dy0 + h)
            if box[0] < X0 + 0.5 or box[2] > X1 - 0.5 or box[1] < Y0 + 0.5 or box[3] > Y1 - 0.5: continue
            if any(ov(box, b) for b in others.values()): continue
            best = (r * 0.25, x, y); break
        if best: break
    d, x, y = best; t = P.move(t, ref, round(x, 3), round(y, 3))
    print(ref, f'moved {d:.2f} mm to ({x:.2f}, {y:.2f})')
open(f, 'w').write(t)
