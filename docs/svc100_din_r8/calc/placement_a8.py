"""RD-A8-08 preliminary placement / enclosure stack check (dimension-based, NO vendor STEP).
Every housing dimension below is an [ASSUMPTION] carried from A6/A7 (PCB A 107.3 x 81.5 at Z=8, PCB B at Z=30) until the PO supplies the
Phoenix BC 107,6 U22 STEP. KEFA dimensions are from the KEFA drawings on LCSC (C577726 5.08 series, C577686 3.81 series).
Result is a feasibility screen; it does NOT claim mechanical fit."""
KEFA = {'5.08': dict(p=5.08, end=2.00, depth=22.00, h=28.40), '3.81': dict(p=3.81, end=1.10, depth=21.80, h=22.70)}
PCB_A = dict(w=107.3, d=81.5, z=8.0, t=1.6); PCB_B_Z = 30.0; CORNER = 4.0; GAP = 2.0; CLR = 1.0
def body(s, n): return n*KEFA[s]['p'] + KEFA[s]['end']
EDGE1 = [('J_PWR_AUX2', '5.08', 2, 'both'), ('J_OUT_DI', '5.08', 6, 'both'), ('J_OUT56_AUX3', '5.08', 3, 'SVC-200 (footprint kept on SVC-100, DNP)')]
EDGE2 = [('J_RB', '3.81', 4, 'both'), ('J_BUS2', '3.81', 4, 'both'), ('J_BUS3', '3.81', 4, 'SVC-200 (DNP on SVC-100)'), ('J_PULSE_IR', '3.81', 4, 'both')]
out = []; svg = []
def edge(name, items, y0, flip):
    x = CORNER; used = 0
    for ref, s, n, var in items:
        L = body(s, n); d = KEFA[s]['depth']
        svg.append((x, y0 if not flip else y0 - d, L, d, ref))
        out.append(f'  {ref:14s} KF2EDGRH-{s}-2x{n}P  x={x:6.2f}..{x+L:6.2f} mm  body depth {d} mm  height {KEFA[s]["h"]} mm  ({var})')
        x += L + GAP; used += L
    tot = x - GAP + CORNER
    out.append(f'  {name}: {tot:.1f} mm of {PCB_A["w"]} mm incl. {CORNER} mm corners and {GAP} mm gaps -> {"FITS (2D only)" if tot <= PCB_A["w"] else "DOES NOT FIT"}; spare {PCB_A["w"]-tot:.1f} mm')
    return tot
out.append('--- PCB A terminal edges (top view, 2D)')
edge('Edge 1 (24 V power / outputs / DI, 5.08 mm)', EDGE1, 0.0, False)
edge('Edge 2 (RoomBus / Field bus / pulse / IR, 3.81 mm)', EDGE2, PCB_A['d'], True)
d5, d3 = KEFA['5.08']['depth'], KEFA['3.81']['depth']
free = PCB_A['d'] - d5 - d3
out.append('--- vertical stack (side view)')
top5 = PCB_A['z'] + PCB_A['t'] + KEFA['5.08']['h']; top3 = PCB_A['z'] + PCB_A['t'] + KEFA['3.81']['h']
out.append(f'  PCB A top surface Z={PCB_A["z"]+PCB_A["t"]:.1f}; KEFA 5.08 top Z={top5:.1f}; KEFA 3.81 top Z={top3:.1f}; PCB B bottom Z={PCB_B_Z:.1f}')
out.append(f'  -> both terminal families rise ABOVE PCB B (5.08 by {top5-PCB_B_Z:.1f} mm, 3.81 by {top3-PCB_B_Z:.1f} mm): PCB B must sit between the terminal bodies')
out.append(f'  free depth between terminal bodies on PCB A: {PCB_A["d"]:.1f} - {d5} - {d3} = {free:.1f} mm; with {CLR} mm clearance each side PCB B depth <= {free-2*CLR:.1f} mm (A7 PCB B was 58 mm)')
aB_old = 107.3*58; aB_new = 107.3*(free-2*CLR)
out.append(f'  PCB B area {aB_old:.0f} -> {aB_new:.0f} mm2 ({aB_new/aB_old*100:.0f} %); ESP32-S3-WROOM-1 18 x 25.5 mm fits with its long axis across the 35.7 mm depth, antenna keep-out at the board end (X edge), not over PCB A copper [layout check]')
out.append('  B2B 2x36 2.54 mm: 91.4 mm long row -> must run along X (width) in the 35.7 mm band; stack 30 - 9.6 = 20.4 mm board gap needs a defined header/socket pair [VERIFY stack height part]')
out.append('--- items that need the housing STEP (cannot be closed from drawings)')
for s in ('screwdriver access to the upper (rear) row screws through the U22 terminal opening', 'wire bend radius 2.5 mm2 / 1.5 mm2 from plug face to cover', 'plug extraction path vs cover and PCB B edge', 'front-row vs rear-row label visibility', 'mounting bosses / snap positions vs PCB A and PCB B outline', 'heat path: TPS7B86 (<= 0.85 W at 500 mA), LMR51610, TPS4H160 x2 on PCB A, away from ESP32 on PCB B'):
    out.append('  [STEP] ' + s)
print('\n'.join(out))
# SVG top view
W, D, S = PCB_A['w'], PCB_A['d'], 5
el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(W+20)*S}" height="{(D+30)*S}" viewBox="-10 -15 {W+20} {D+30}" font-family="sans-serif">',
      f'<rect x="0" y="0" width="{W}" height="{D}" fill="#2e6b3e" stroke="#000" stroke-width="0.3"/>',
      f'<text x="0" y="-10" font-size="3">A8 preliminary placement - top view, dimension-based, NO STEP</text>',
      f'<text x="0" y="-5" font-size="2.6">PCB A {W} x {D} mm; dashed = PCB B {W} x {free-2*CLR:.1f} mm at Z={PCB_B_Z}</text>']
for x, y, L, d, ref in svg:
    el.append(f'<rect x="{x}" y="{y}" width="{L}" height="{d}" fill="#3a9d5d" stroke="#000" stroke-width="0.2"/><text x="{x+L/2}" y="{y+d/2}" font-size="2.2" text-anchor="middle">{ref}</text>')
el.append(f'<rect x="0.5" y="{d5+CLR}" width="{W-1}" height="{free-2*CLR}" fill="none" stroke="#ffd400" stroke-dasharray="1.5,1" stroke-width="0.5"/>')
el.append(f'<text x="3" y="{d5+CLR+4}" font-size="2.6" fill="#ffd400">PCB B band (ESP32 + B2B 2x36 along X)</text>')
el.append(f'<text x="0" y="{D+6}" font-size="2.4">Edge 1 (top): 5.08 mm power/output/DI. Edge 2 (bottom): 3.81 mm communication.</text><text x="0" y="{D+10}" font-size="2.4">Terminal heights 28.4 / 22.7 mm above PCB A: both rise above PCB B (Z=30).</text>')
el.append('</svg>'); open(__file__.replace('calc/placement_a8.py', 'a8/R8_A8_PLACEMENT_TOP.svg'), 'w').write('\n'.join(el))
