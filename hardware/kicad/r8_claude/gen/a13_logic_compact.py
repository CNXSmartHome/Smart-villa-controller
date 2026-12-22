"""RD-A13-04: joint IC + decoupling-cap move for caps whose loop > 6 mm (A12 plan). For each pair the IC may move up to 2.0 mm (rotation and side
kept) and the cap is re-placed (any side/rotation, 1 mm via penalty on the opposite side) - both collision-free with a 0.15 mm courtyard margin to
same-side parts and all THT parts. Accept only if the loop drops by >= 1 mm. Writes a plan JSON; IC moves are applied with pcbparse.move
(rotation unchanged), caps with KiCad move_component. Usage: <pcb> <netlist> <old_plan.json> <out_plan.json>"""
import sys, math, json, re
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import pcbparse as P
pcb, net, oldp, outp = sys.argv[1:5]
t = open(pcb).read(); F = P.footprints(t); plan = json.load(open(oldp))
tht = {k for k, v in F.items() if 'thru_hole' in t[v['span'][0]:v['span'][1]]}
M = 0.15; HW, HH = 1.48, 0.73; X0, X1, Y0, Y1 = 100.5, 199.5, 100.0, 181.5
def ov(a, b): return not (a[2] + M <= b[0] or b[2] + M <= a[0] or a[3] + M <= b[1] or b[3] + M <= a[1])
def inside(b): return b[0] >= X0 + 0.5 and b[2] <= X1 - 0.5 and b[1] >= Y0 + 0.5 and b[3] <= Y1 - 0.5
CY = {k: P.courtyard(t, v) for k, v in F.items()}
out = {}
for c, p in sorted(plan.items(), key=lambda kv: -kv[1]['loop_mm']):
    if p['loop_mm'] <= 6: continue
    u = p['ic']; U = F[u]; cu = CY[u]
    vcc0 = [q for q in U['pads'] if q[3] == '+3V3'][0]; gnd0 = [q for q in U['pads'] if q[3] == 'GND']
    pin1_vcc = next(q for q in F[c]['pads'] if q[0] == '1')[3] == '+3V3'
    obst = {k: b for k, b in CY.items() if k not in (u, c)}
    best = (p['loop_mm'], None)
    for ix in range(-8, 9):
        for iy in range(-8, 9):
            dx, dy = ix * 0.25, iy * 0.25
            if math.hypot(dx, dy) > 2.0: continue
            ub = (cu[0] + dx, cu[1] + dy, cu[2] + dx, cu[3] + dy)
            if not inside(ub) or any(ov(ub, b) for k, b in obst.items() if F[k]['layer'] == U['layer'] or k in tht): continue
            vx, vy = vcc0[1] + dx, vcc0[2] + dy
            for jx in range(-14, 15):
                for jy in range(-14, 15):
                    x, y = vx + jx * 0.25, vy + jy * 0.25
                    for side, pen in ((U['layer'], 0.0), ('B.Cu' if U['layer'] == 'F.Cu' else 'F.Cu', 1.0)):
                        for rot in (0, 90, 180, 270):
                            hw, hh = (HW, HH) if rot in (0, 180) else (HH, HW)
                            cb = (x - hw, y - hh, x + hw, y + hh)
                            if not inside(cb): continue
                            if side == U['layer'] and ov(cb, ub): continue
                            if any(ov(cb, b) for k, b in obst.items() if F[k]['layer'] == side or k in tht): continue
                            a = math.radians(-rot); sg = -1 if side == 'B.Cu' else 1
                            pp = [(x + sg * d * math.cos(a), y + sg * d * math.sin(a)) for d in (-0.775, 0.775)]
                            pv, pg = (pp[0], pp[1]) if pin1_vcc else (pp[1], pp[0])
                            L = pen + math.hypot(pv[0] - vx, pv[1] - vy) + min(math.hypot(pg[0] - g[1] - dx, pg[1] - g[2] - dy) for g in gnd0)
                            if L < best[0] - 1e-9: best = (L, (dx, dy, x, y, rot, side, cb, ub))
    if best[1] and best[0] <= p['loop_mm'] - 1.0:
        dx, dy, x, y, rot, side, cb, ub = best[1]
        out[c] = dict(ic=u, ic_dx=dx, ic_dy=dy, ic_x=round(U['x'] + dx, 3), ic_y=round(U['y'] + dy, 3), x=round(x, 3), y=round(y, 3), rot=rot, layer=side,
                      loop_before=p['loop_mm'], loop_after=round(best[0], 2))
        CY[u] = ub; CY[c] = cb; F[c] = dict(F[c], layer=side)
        print(c, u, f"loop {p['loop_mm']} -> {best[0]:.2f} mm, IC moved ({dx:+.2f},{dy:+.2f}), cap {side} r{rot}")
    else:
        print(c, u, f"loop {p['loop_mm']} - no >=1 mm improvement within 2 mm IC move")
json.dump(out, open(outp, 'w'), indent=1)
