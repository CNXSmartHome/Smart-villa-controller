"""R8-SCH-C6-A4 common-platform concept placement + 6M mock-up evidence (NOT a PCB layout, NOT vendor CAD).
Inputs: KiCad 10 netlists of svc_pwr / svc_cpu (A4), Variant fields. Housing envelope: Phoenix BC 107,6 class
(W 107.6 x H 89.7 x D 60.7, PCB 107.3 x 81.54, one connection level per end) - rib/latch/holder positions NOT modelled.
Outputs: placement_A4_{PCB_A,PCB_B}_{SVC100,SVC200}.png, mockup_a4_svc200.stl/.json, mockup_a4_iso.png, placement_mockup_a4_out.txt"""
import os, json, collections, xml.etree.ElementTree as ET, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); RPT = os.path.join(HERE, '../../../hardware/kicad/r8_claude/reports/a4')
LOG = []
def log(*a): s = ' '.join(str(x) for x in a); print(s); LOG.append(s)
# courtyard areas mm2 (IPC nominal courtyard incl. 0.25 mm excess, from KiCad footprints) [ESTIMATE for custom ones]
AREA = {'R_0603': 3.6, 'C_0603': 3.6, 'LED_0603': 3.6, 'R_0805': 5.4, 'C_0805': 5.4, 'C_1206': 9.2, 'Fuse_1206': 9.2, 'D_SMA': 22.0, 'D_SMB': 30.0,
        'D_SOD-323': 5.5, 'SOT-23-5': 10.0, 'SOT-23-6': 10.0, 'SOT-23': 9.0, 'SSOP-8': 12.0, 'VSSOP-8': 8.0, 'TSSOP-8': 16.0, 'SOIC-8': 36.0,
        'TSSOP-14': 38.0, 'TSSOP-24': 58.0, 'HTSSOP-28': 75.0, 'HTSSOP-16': 42.0, 'CP_Elec_10x10': 121.0, 'L_Changjiang_FNR6045S': 49.0,
        'SW_DIP': 120.0, 'TestPoint': 3.0, 'PinSocket_2x20': 5.6 * 51.6, 'PinHeader_2x20': 5.6 * 51.6, 'ESP32-S3-WROOM-1': 18.5 * 26.0 + 18 * 6,
        'USB_C': 9.5 * 8.0, 'SW_Push': 30.0, 'CP_Radial_D6.3': 45.0, 'Crystal_SMD_2012': 5.0}
def area(fp):
    for k, v in AREA.items():
        if fp.startswith(k): return v
    return None
def board(b):
    r = ET.parse(os.path.join(RPT, f'svc_{b}_net.xml')).getroot()
    for c in r.iter('comp'):
        if c.get('ref').startswith('#'): continue
        f = {x.get('name'): (x.text or '') for x in c.iter('field')}
        yield c.get('ref'), (c.findtext('footprint') or '').split(':')[-1], f.get('Variant', ''), c.find('property[@name="dnp"]') is not None
log('## 1. Placement area need per board and variant (SMD + B2B; terminals handled in §2)')
need = {}
for b, usable in (('pwr', 107.3 * 81.54 - 2 * 107.3 * 9.5), ('cpu', 107.3 * 58.0)):   # A: minus terminal strips (9.5 mm deep) both ends
    for var in ('SVC-100', 'SVC-200'):
        a = 0; unk = set()
        for ref, fp, v, dnp in board(b):
            if fp.startswith(('PhoenixContact', 'TerminalBlock')): continue
            if dnp or (var == 'SVC-100' and 'SVC-200 only' in v) or (var == 'SVC-200' and 'SVC-100 only' in v): continue
            x = area(fp)
            if x is None: unk.add(fp); continue
            a += x
        routed = a * 1.8            # routing / via / clearance factor 1.8 for 4-layer mixed-signal [ASSUMPTION, A3 used same]
        need[(b, var)] = (a, routed, usable)
        log(f'  PCB {"A" if b=="pwr" else "B"} {var}: courtyard {a:6.0f} mm2, x1.8 = {routed:6.0f} of usable single-side {usable:6.0f} mm2 '
            f'-> {100*routed/usable:4.0f} %  {"unmodelled:"+str(sorted(unk)) if unk else ""}')
log('  Note: PCB A > ~85 % single-side means bottom-side passives (assembly double-side) - decided at layout, not here.')
log('\n## 2. Terminal fit at the two 107.3 mm ends (one connection level, 1.0 mm end margin each side, 1.0 mm between blocks)')
# block = (name, positions, pitch, variant)
T_IND = [('J_PWR', 4, 5.08, ''), ('J_RB1', 4, 5.08, ''), ('J_RB2 daisy', 4, 5.08, ''), ('J_AUX2', 2, 5.08, ''), ('J_AUX3', 2, 5.08, '200'),
         ('J_OUT1-4', 6, 5.08, ''), ('J_DI', 6, 5.08, ''), ('J_BUS2A', 4, 3.81, ''), ('J_BUS2B daisy', 4, 3.81, ''), ('J_BUS3A', 4, 3.81, '200'),
         ('J_BUS3B daisy', 4, 3.81, '200'), ('J_OUT56', 4, 3.81, '200'), ('J_PULSE', 3, 3.81, ''), ('J_IR', 4, 3.81, '200')]
def fit(blocks, var, label):
    bl = [t for t in blocks if var == '200' or t[3] != '200']
    L = sum(n * p + 0.9 for _, n, p, _ in bl) + 1.0 * (len(bl) - 2)
    avail = 2 * (107.3 - 2.0)
    log(f'  {label:58s} SVC-{var}: {sum(n for _,n,_,_ in bl):2d} pos, length {L:6.1f} / {avail:.1f} mm -> {"FITS" if L <= avail else "NO FIT"} (margin {avail-L:+.1f})')
    return L <= avail
for var in ('100', '200'):
    fit(T_IND, var, 'T1 A4 schematic as drawn (independent, 5.08 + 3.81)')
    fit([(n, k, 3.81 if p == 5.08 and not n.startswith(('J_PWR', 'J_OUT', 'J_DI')) else p, v) for n, k, p, v in T_IND], var, 'T2 independent; RB/AUX to 3.81, PWR/OUT/DI stay 5.08')
    fit([t for t in T_IND if 'daisy' not in t[0]], var, 'T3 twin-ferrule daisy (RB, Field A/B), pitches as drawn')
    fit([(n, k, 3.5, v) for n, k, p, v in T_IND], var, 'T4 independent, all 3.5 mm (rating check needed)')
log('  T2/T4 change terminal size: allowed only if rating, wire range and retention are kept (4M rule) - needs exact MPN data.')
log('  T5 two-level (stacked) terminal housing: not available in BC 107,6 (one level); needs another housing family - not modelled.')
# ---------- 3D mock-up SVC-200 with T2 arrangement
W, H, D = 107.6, 89.7, 60.7; PX, PY, PYB, T = 107.3, 81.54, 58.0, 1.6   # PCB B shortened 64 -> 58 mm: first A4 run showed -0.73 mm plug-path overlap at 64 mm
ZA, ZB = 8.0, 30.0
boxes = []
def box(n, g, x, y, z, dx, dy, dz, c): boxes.append(dict(name=n, group=g, x=x, y=y, z=z, dx=dx, dy=dy, dz=dz, color=c))
box('housing base', 'housing', -W/2, -H/2, 0, W, H, 44.0, '#9aa5b1'); box('housing front 45 mm', 'housing', -W/2, -22.5, 44.0, W, 45.0, D - 44.0, '#9aa5b1')
box('PCB A Power/Output/Safety', 'pcbA', -PX/2, -PY/2, ZA, PX, PY, T, '#1f6f3f'); box('PCB B CPU/Comm', 'pcbB', -PX/2, -PYB/2, ZB, PX, PYB, T, '#1f4f8f')
T2 = [(n, k, 3.81 if p == 5.08 and not n.startswith(('J_PWR', 'J_OUT', 'J_DI')) else p) for n, k, p, v in T_IND]
ends = {+1: ['J_PWR', 'J_RB1', 'J_RB2 daisy', 'J_BUS2A', 'J_BUS2B daisy', 'J_BUS3A', 'J_BUS3B daisy', 'J_AUX2'],
        -1: ['J_OUT1-4', 'J_OUT56', 'J_DI', 'J_PULSE', 'J_IR', 'J_AUX3']}
access = []
for e, names in ends.items():
    x = -PX/2 + 1.0
    for nm in names:
        _, k, p = next(t for t in T2 if t[0] == nm); L = k * p + 0.9
        y = PY/2 - 9.5 if e > 0 else -PY/2
        box(nm, 'term', x, y, ZA + T, L, 9.5, 9.2, '#2e8b57'); box(nm + ' plug', 'plug', x, y, ZA + T + 9.2, L, 9.5, 10.0, '#3cb371')
        access.append((nm, e, x, L)); x += L + 1.0
A = [('Power in, buck, supervisors', -38, 20, 30, 20, 10.5), ('Safety logic SFL/KA/CPU_PRESENT', -8, 22, 26, 14, 1.2),
     ('TPS26600 + RB line prot + DIP', 22, 22, 28, 14, 7.0), ('Rail sw A + TPS4H160 #1 + SS110 x4', -32, -20, 34, 18, 2.3),
     ('[200] Rail sw B + TPS4H160 #2 + SS110 x2', 8, -20, 26, 18, 2.3), ('TCA9555 x2, DI/water conditioning', 38, -20, 24, 18, 1.2),
     ('Field A/B line prot + 2 DIP', 38, 4, 26, 16, 7.0), ('B2B socket 2x20', -25.8, 2.8 - 2.8, 51.6, 5.6, 8.5)]
for n, cx, cy, dx, dy, dz in A: box(n, 'compA', cx - dx/2, cy - dy/2, ZA + T, dx, dy, dz, '#c0392b' if 'Safety' in n or 'Rail' in n else '#7f8c8d')
B = [('ESP32-S3-WROOM-1 (antenna +X edge, overhang)', 40, 10, 18, 25.5, 3.1), ('THVD2410 x3', -30, 15, 22, 10, 1.75), ('RTC + crystal', -30, 0, 12, 8, 1.2),
     ('USB-C + SW x3 + LEDs (front window)', 0, 14, 30, 9, 3.5), ('B2B header 2x20', -25.8, -2.8, 51.6, 5.6, 0)]
for n, cx, cy, dx, dy, dz in B: box(n, 'compB', cx - dx/2, cy - dy/2, ZB + T, dx, dy, max(dz, 0.5), '#8e44ad' if 'ESP32' in n else '#5d6d7e')
box('B2B mated stack', 'compB', -25.8, -2.8, ZA + T + 8.5, 51.6, 5.6, ZB - (ZA + T + 8.5), '#e67e22')
log('\n## 3. 6M mock-up access evidence (SVC-200, terminal arrangement T2; geometry = envelope boxes)')
plug_top = ZA + T + 9.2 + 10.0
log(f'  Plug top Z = {plug_top:.1f} mm; PCB B bottom Z = {ZB:.1f} mm; PCB B ends at |Y| = {PYB/2:.1f} mm, terminal strips start at |Y| = {PY/2-9.5:.2f} mm')
log(f'  -> vertical plug withdrawal path above each terminal is clear of PCB B by {PY/2-9.5-PYB/2:.2f} mm in Y (must be >= plug overhang; VERIFY with plug MPN).')
log(f'  Housing front block |Y| <= 22.5 mm: terminal zones at |Y| >= {PY/2-9.5:.1f} mm lie under the shoulder -> screw/release access from the shoulder face. Screwdriver path, wire bend radius and label space: NOT proven (needs vendor STEP + plug drawing).')
log('  DIP switches (RB, FA, FB termination/bias) are on PCB A under PCB B in the A4 schematic: not reachable after assembly.')
log('  -> LC-1 (open): move the 3 DIP switches + their 120R/604R/560R networks to PCB B front, or make them reachable through a cover slot. Partition change for A5, not done in A4.')
log('  ESP32 antenna: module edge at board +X edge with keep-out in both boards; metal-free housing area - LC-2 (open, needs RF check in housing).')
json.dump(boxes, open(os.path.join(HERE, 'mockup_a4_svc200_boxes.json'), 'w'), indent=1)
def faces(b):
    x, y, z, dx, dy, dz = b['x'], b['y'], b['z'], b['dx'], b['dy'], b['dz']
    p = np.array([[x, y, z], [x+dx, y, z], [x+dx, y+dy, z], [x, y+dy, z], [x, y, z+dz], [x+dx, y, z+dz], [x+dx, y+dy, z+dz], [x, y+dy, z+dz]])
    return p, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
with open(os.path.join(HERE, 'mockup_a4_svc200.stl'), 'w') as f:
    f.write('solid svc200_r8_a4_6m_concept\n')
    for b in boxes:
        p, q = faces(b)
        for a, b2, c, d in q:
            for tri in ((a, b2, c), (a, c, d)):
                v = p[list(tri)]; n = np.cross(v[1]-v[0], v[2]-v[0]); n = n / (np.linalg.norm(n) or 1)
                f.write(f' facet normal {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n  outer loop\n' + ''.join(f'   vertex {w[0]:.3f} {w[1]:.3f} {w[2]:.3f}\n' for w in v) + '  endloop\n endfacet\n')
    f.write('endsolid\n')
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig = plt.figure(figsize=(9, 7)); ax = fig.add_subplot(projection='3d')
for b in boxes:
    p, q = faces(b); ax.add_collection3d(Poly3DCollection([p[list(f)] for f in q], fc=b['color'], ec='k', lw=0.2, alpha=0.08 if b['group'] == 'housing' else 0.75))
ax.set_xlim(-60, 60); ax.set_ylim(-50, 50); ax.set_zlim(0, 65); ax.set_box_aspect((120, 100, 65)); ax.view_init(28, -55)
ax.set_title('SVC-200 R8 A4 — DIN 6M concept mock-up (envelope boxes, not CAD)'); plt.savefig(os.path.join(HERE, 'mockup_a4_iso.png'), dpi=110); plt.close()
for var in ('SVC100', 'SVC200'):
    for grp, nm, ly in (('compA', 'PCB_A', PY), ('compB', 'PCB_B', PYB)):
        fig, ax = plt.subplots(figsize=(8.5, 7)); ax.add_patch(plt.Rectangle((-PX/2, -ly/2), PX, ly, fc='#eef6ee', ec='k'))
        for b in boxes:
            if b['group'] in (grp,) + (('term',) if nm == 'PCB_A' else ()):
                dnp = var == 'SVC100' and (b['name'].startswith('[200]') or b['name'] in ('J_BUS3A', 'J_BUS3B daisy', 'J_OUT56', 'J_IR', 'J_AUX3'))
                ax.add_patch(plt.Rectangle((b['x'], b['y']), b['dx'], b['dy'], fc='white' if dnp else b['color'], ec='k', ls='--' if dnp else '-', alpha=0.6, lw=0.6))
                ax.text(b['x'] + b['dx']/2, b['y'] + b['dy']/2, ('DNP ' if dnp else '') + b['name'], fontsize=5.5, ha='center', va='center')
        ax.set_xlim(-58, 58); ax.set_ylim(-46, 46); ax.set_aspect('equal')
        ax.set_title(f'{var} {nm} concept placement (A4, common layout; dashed = DNP)' + ('\nTERMINALS DO NOT FIT one level (overflow shown) - open item T-FIT' if var == 'SVC200' and nm == 'PCB_A' else ''), fontsize=9)
        plt.savefig(os.path.join(HERE, f'placement_A4_{nm}_{var}.png'), dpi=120); plt.close()
open(os.path.join(HERE, 'placement_mockup_a4_out.txt'), 'w').write('\n'.join(LOG) + '\n')
