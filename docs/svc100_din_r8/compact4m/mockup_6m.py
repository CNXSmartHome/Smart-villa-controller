"""Concept 3D mock-up (not a CAD model) of SVC-100 R8 Core in a DIN 43880 6-module housing (SVC-200 = Core + 2-channel Expansion).
Housing envelope from Phoenix Contact BC 71,6 data (width 71.6, height 89.7, depth 60.7 mm, PCB 81.54 x 67 mm);
shoulder / front-window profile per DIN 43880 (front width 45 mm) — exact rib, latch and PCB-holder positions are
NOT modelled and must be taken from the vendor STEP before any layout.
Axes: X = across the DIN rail (housing width 71.6), Y = along the 89.7 mm height (terminal ends at +-Y),
Z = depth away from the rail (front at Z = 60.7). Units mm.
Outputs: mockup_6m.stl (ASCII, all boxes), mockup_6m_boxes.json, placement6_PWR.png, placement6_CPU.png, mockup_6m_iso.png."""
import json, os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
OUT = os.path.dirname(os.path.abspath(__file__))
W, H, D = 107.6, 89.7, 60.7
PCB_X, PCB_Y, T = 107.3, 81.54, 1.6   # Phoenix BC 107,6: PCB 81.54 x 107.3 mm
ZA, ZB = 8.0, 30.0                     # board A (PWR) and board B (CPU) bottom faces [ASSUMPTION: two of the 9 holders]
boxes = []                             # (name, group, x0, y0, z0, dx, dy, dz, color)
def box(name, grp, x, y, z, dx, dy, dz, col): boxes.append((name, grp, x, y, z, dx, dy, dz, col))
# housing (transparent): base block to shoulder + front block 45 mm
box('housing base (DIN 43880 envelope)', 'housing', -W/2, -H/2, 0, W, H, 44.0, '#9aa5b1')
box('housing front (45 mm window)', 'housing', -W/2, -22.5, 44.0, W, 45.0, D-44.0, '#9aa5b1')
# PCBs
box('PCB A Power/Output/Safety 4L', 'pcbA', -PCB_X/2, -PCB_Y/2, ZA, PCB_X, PCB_Y, T, '#1f6f3f')
PCB_YB = 64.0   # shortened to clear the terminal + plug zones at both ends
box('PCB B CPU/Comms/HMI 4L (67 x 64)', 'pcbB', -PCB_X/2, -PCB_YB/2, ZB, PCB_X, PCB_YB, T, '#1f4f8f')
zA, zB = ZA + T, ZB + T
# --- terminals on A, both Y ends, 3.81 mm pluggable headers (7.25 deep, 9.2 high, Kangnex WJ15EDGRC drawing)
def term(name, n, x0, end):
    L = n * 3.81 + 0.88
    y = PCB_Y/2 - 7.25 if end > 0 else -PCB_Y/2
    box(name, 'term', x0, y, zA, L, 7.25, 9.2, '#2e8b57')
    # pluggable part inserted along Z (vertical header), wire entry toward the housing end opening
    box(name + ' plug', 'plug', x0, y - 0.5, zA + 9.2, L, 8.25, 10.0, '#3cb371')
x = -PCB_X/2 + 1.0
for nm, n in (('J1 PWR 4P', 4), ('J6 RoomBus 4P (twin)', 4), ('J8 Field A 4P (twin)', 4), ('J10 AUX2 2P', 2), ('X4 Field B 4P (twin)', 4), ('X6 AUX3 2P', 2)):
    term(nm, n, x, +1); x += n * 3.81 + 0.88 + 0.6
x = -PCB_X/2 + 1.0
for nm, n in (('J2 OUT1-4 6P', 6), ('J4 DI 6P', 6), ('J5 Water 3P', 3), ('X3 OUT5-6 4P', 4), ('X7 IR head 4P', 4)):
    term(nm, n, x, -1); x += n * 3.81 + 0.88 + 0.6
# --- board A top components (concept positions)
A = [('F1 fuse 1206', -28, 27, 3.2, 1.6, 0.9), ('D1 SMBJ33CA', -23, 27, 5.4, 3.6, 2.3), ('Q1 DMPH6050 SO-8', -15, 27, 5.0, 6.0, 1.75),
     ('C1 bulk 220uF 10x10', -26, 12, 10.3, 10.3, 10.5), ('U1 LMR51610 + L1 6x6', -12, 13, 12, 9, 4.5), ('D3 SMBJ3V3', -3, 13, 5.4, 3.6, 2.3),
     ('U20 TPS26600 + RB protection', 10, 26, 14, 8, 1.2), ('Safety logic SFL/KA/AND (12 SOT/SSOP)', 6, 6, 22, 12, 1.2),
     ('Q2 rail switch SO-8', 23, 8, 5, 6, 1.75), ('U14 TPS4H160 HTSSOP-28 + vias', 0, -14, 10, 6.5, 1.2),
     ('D9-D12 SS110 freewheel', -22, -24, 22, 4, 2.3), ('Readback dividers', 18, -14, 12, 8, 0.6), ('U17 TCA9555 TSSOP-24 (all field I/O local)', 22, -2, 8, 10, 1.2), ('B2B 2x17 socket', -15.24, -3, 43.2, 5.1, 7.0), ('X: TPS4H160 (2 of 4 ch used) + SS110 x2', 38, -14, 14, 9, 2.3), ('X: rail switch + ECO-5/6/7 + UV latch', 38, 6, 16, 14, 1.75), ('X: readback, AND, TCA6416A', 38, 24, 14, 10, 1.2)]
for nm, cx, cy, dx, dy, dz in A: box(nm, 'compA', cx - dx/2, cy - dy/2, zA, dx, dy, dz, '#c0392b' if 'Safety' in nm or 'Q2' in nm else '#7f8c8d')
box('bottom-side passives zone (Option C)', 'botA', -PCB_X/2 + 4, -25, ZA - 1.0, PCB_X - 8, 50, 1.0, '#d4ac0d')
# --- board B top components
B = [('U15 ESP32-S3-WROOM-1 (antenna at +Y edge)', -5, 19.25, 18, 25.5, 3.1), ('RF keep-out (no copper, both boards)', -5, 29.0, 30, 6.0, 0.05),
     ('U19/U21/X8 THVD2410 x3', 22, 15, 20, 18, 2.3), ('X: IR TX/RX driver, curtain I/O', 40, -8, 14, 12, 1.2), ('U18 RTC + Y1 + I2C pull-ups', 20, -8, 12, 10, 1.2),
     ('J3 USB-C service (front)', -20, -6, 9, 7.4, 3.3), ('SW1-SW3, LEDs (front light-pipes)', -2, -14, 24, 6, 3.5),
     ('J11 J_EXP 2x9 / HBUS option', 0, -27, 23, 5.1, 8.5)]
for nm, cx, cy, dx, dy, dz in B: box(nm, 'compB', cx - dx/2, cy - dy/2, zB, dx, dy, dz, '#8e44ad' if 'ESP32' in nm else ('#f1c40f' if 'keep' in nm else '#5d6d7e'))
box('B2B 2x17 header (stack ~20 mm)', 'compB', -15.24 - 21.6, -3 - 2.55, ZA + T + 7.0, 43.2, 5.1, ZB - (ZA + T + 7.0), '#e67e22')
json.dump([dict(name=b[0], group=b[1], x=b[2], y=b[3], z=b[4], dx=b[5], dy=b[6], dz=b[7], color=b[8]) for b in boxes],
          open(f'{OUT}/mockup_6m_boxes.json', 'w'), indent=1)
# STL
def faces(b):
    _, _, x, y, z, dx, dy, dz, _ = b
    p = np.array([[x, y, z], [x+dx, y, z], [x+dx, y+dy, z], [x, y+dy, z], [x, y, z+dz], [x+dx, y, z+dz], [x+dx, y+dy, z+dz], [x, y+dy, z+dz]])
    q = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return p, q
with open(f'{OUT}/mockup_6m.stl', 'w') as f:
    f.write('solid svc100_r8_4m_concept\n')
    for b in boxes:
        p, q = faces(b)
        for a, b2, c, d in q:
            for tri in ((a, b2, c), (a, c, d)):
                v = p[list(tri)]; nrm = np.cross(v[1]-v[0], v[2]-v[0]); nrm = nrm / (np.linalg.norm(nrm) or 1)
                f.write(f' facet normal {nrm[0]:.4f} {nrm[1]:.4f} {nrm[2]:.4f}\n  outer loop\n')
                for vv in v: f.write(f'   vertex {vv[0]:.3f} {vv[1]:.3f} {vv[2]:.3f}\n')
                f.write('  endloop\n endfacet\n')
    f.write('endsolid svc100_r8_4m_concept\n')
# placement drawings
def plan(groups, title, fname, z_hint):
    fig, ax = plt.subplots(figsize=(8.2, 7.2))
    ly = PCB_Y if 'PWR' in fname else PCB_YB
    ax.add_patch(plt.Rectangle((-PCB_X/2, -ly/2), PCB_X, ly, fc='#e8f5e9' if 'PWR' in fname else '#e8eaf6', ec='k'))
    ax.add_patch(plt.Rectangle((-W/2, -H/2), W, H, fc='none', ec='#555', ls='--'))
    for b in boxes:
        if b[1] in groups:
            ax.add_patch(plt.Rectangle((b[2], b[3]), b[5], b[6], fc=b[8], ec='k', alpha=0.55 if b[1] != 'botA' else 0.15, lw=0.6))
            ax.text(b[2] + b[5]/2, b[3] + b[6]/2, b[0], ha='center', va='center', fontsize=5.2, wrap=True)
    ax.set_xlim(-W/2 - 3, W/2 + 3); ax.set_ylim(-H/2 - 16, H/2 + 16); ax.set_aspect('equal')
    ax.set_xlabel('X (mm, across rail)'); ax.set_ylabel('Y (mm, terminal ends at ±Y)'); ax.set_title(title, fontsize=9)
    fig.tight_layout(); fig.savefig(f'{OUT}/{fname}', dpi=150); plt.close(fig)
plan({'pcbA', 'term', 'plug', 'compA', 'botA'}, '6M PCB A — Power / Output / Safety, Core + Expansion\ndashed = housing 107.6 x 89.7', 'placement6_PWR.png', zA)
plan({'pcbB', 'compB'}, '6M PCB B — CPU / Communication / HMI', 'placement6_CPU.png', zB)
# isometric
fig = plt.figure(figsize=(8, 7)); ax = fig.add_subplot(111, projection='3d')
for b in boxes:
    p, q = faces(b)
    alpha = 0.06 if b[1] == 'housing' else 0.85
    ax.add_collection3d(Poly3DCollection([[p[i] for i in qq] for qq in q], facecolors=b[8], edgecolors='k' if b[1] != 'housing' else '#999',
                                         linewidths=0.2, alpha=alpha))
ax.set_xlim(-60, 60); ax.set_ylim(-60, 60); ax.set_zlim(0, 65); ax.set_box_aspect((120, 120, 65)); ax.view_init(24, -58)
ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z (depth from rail)')
ax.set_title('SVC-200 R8 (Core + 2-ch Expansion) — DIN 6M concept, Option C', fontsize=9)
fig.tight_layout(); fig.savefig(f'{OUT}/mockup_6m_iso.png', dpi=140); plt.close(fig)
# clearance checks
tallA = max(b[7] for b in boxes if b[1] == 'compA' and 'B2B' not in b[0]) + zA
plugtop = max(b[4] + b[7] for b in boxes if b[1] == 'plug'); print(f'plug top Z = {plugtop:.1f} (must stay outside the B outline: B ends at Y = +-{PCB_YB/2:.1f}, terminal zone starts at Y = +-{PCB_Y/2-7.75:.1f})')
print(f'tallest part on A top reaches Z = {tallA:.1f}; board B bottom at Z = {ZB:.1f}; bottom-side parts on B <= 1.0 mm -> gap {ZB - 1.0 - tallA:.1f} mm')
tallB = max(b[7] for b in boxes if b[1] == 'compB' and 'B2B' not in b[0]) + zB
print(f'tallest part on B top reaches Z = {tallB:.1f}; shoulder at 44.0 -> margin {44.0 - tallB:.1f} mm (front window region may allow up to {D - 2:.1f})')
print('terminals per end: +Y uses %.1f of %.1f mm; -Y uses %.1f mm' % (sum(b[5] for b in boxes if b[1]=='term' and b[3] > 0) + 0.6*5, PCB_X, sum(b[5] for b in boxes if b[1]=='term' and b[3] < 0) + 0.6*4))
