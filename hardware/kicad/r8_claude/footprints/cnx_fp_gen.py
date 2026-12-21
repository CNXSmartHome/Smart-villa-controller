"""CNX footprint generator. Output format: KiCad 7 footprint format (version 20221018) so it can be parsed independently by
kicad-cli 7 (fp upgrade / fp export svg) and is read by KiCad 8-10 (backward compatible).
 Every dimension comes from the cited manufacturer data; CNX land-design rules are stated separately.
Phoenix PST pin strips (THR/wave), data from phoenixcontact.com product PDFs retrieved 2026-12-21:
  PST 1,3/ 6-5,0 (1933228): pitch 5.0, width 29.6 (= n*p - 0.4), length 2.8, installed height 9.5, pin dia 1.3, PCB hole 1.5
  PST 1,0/ 8-3,5 (1945151): pitch 3.5, width 27.6 (= n*p - 0.4), length 2.8, installed height 9.2, pin dia 1.0, PCB hole 1.2
CNX land rule (not vendor data): pad dia = hole + 1.0 mm (0.5 mm annular ring, IPC-2221 class 2 design level B); courtyard = body + 0.5 mm,
plus the mated PTDA plug envelope as a separate F.Fab outline once the PTDA drawing is in hand [OPEN].
Pin position across the 2.8 mm body depth: centred [VERIFY against Phoenix dimensional drawing - not stated in the product data]."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CNX.pretty')
SERIES = {'5,0': dict(pst='PST 1,3', pitch=5.0, hole=1.5, pin=1.3, l=2.8, h=9.5, src='Phoenix 1933228 data (6-pos)'),
          '3,5': dict(pst='PST 1,0', pitch=3.5, hole=1.2, pin=1.0, l=2.8, h=9.2, src='Phoenix 1945151 data (8-pos)')}
def fp(series, n):
    s = SERIES[series]; p = s['pitch']; w = n * p - 0.4; pad = s['hole'] + 1.0
    name = f"{s['pst'].replace(' ', '_')}_{n}-{series}"
    x0 = -(n - 1) * p / 2
    L = [f'(footprint "{name}" (version 20221018) (generator pcbnew) (layer "F.Cu")',
         f'  (descr "{s["pst"]}/ {n}-{series.replace(",", ".")} pin strip for PTDA plug; {s["src"]}; pad = hole + 1.0 mm (CNX rule); pin row centred in body [VERIFY]")',
         '  (tags "Phoenix PST PTDA T6 CNX")', '  (attr through_hole)',
         f'  (fp_text reference "REF**" (at 0 {-s["l"]/2-1.6:.2f}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{name}" (at 0 {s["l"]/2+1.6:.2f}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    for (lay, d, wd) in (('F.Fab', 0.0, 0.1), ('F.SilkS', 0.12, 0.12), ('F.CrtYd', 0.5, 0.05)):
        a, b = w / 2 + d, s['l'] / 2 + d
        L.append(f'  (fp_rect (start {-a:.3f} {-b:.3f}) (end {a:.3f} {b:.3f}) (stroke (width {wd}) (type solid)) (fill none) (layer "{lay}"))')
    for i in range(n):
        shape = 'rect' if i == 0 else 'circle'
        L.append(f'  (pad "{i+1}" thru_hole {shape} (at {x0 + i*p:.3f} 0) (size {pad:.2f} {pad:.2f}) (drill {s["hole"]:.2f}) (layers "*.Cu" "*.Mask"))')
    L.append(')')
    open(os.path.join(OUT, name + '.kicad_mod'), 'w').write('\n'.join(L) + '\n')
    return name, w, pad
for series, ns in (('5,0', (2, 3, 6)), ('3,5', (3, 4))):
    for n in ns:
        name, w, pad = fp(series, n); print(f'{name}: width {w:.1f} mm, pad {pad:.2f} mm, gap {SERIES[series]["pitch"]-pad:.2f} mm')

# ---------------- KEFA KF2EDGRH two-level right-angle headers (A8, RD-A8-07) ----------------
# Source: KEFA drawings via LCSC (read 2026-12-22):
#  KF2EDGRH-5.08-2*nP (C577726 drawing): pitch 5.08+-0.03, two pin rows 10.00+-0.03 apart, PCB hole 1.60 (+0.10/-0),
#    rear row 1.90 from body rear, body length n*5.08+2.00, depth 22.00, height 28.40, pin 1.0 sq, pin length 4.30,
#    UL 300 V / 10 A, IEC 320 V / 15 A (group C), impulse 4.0 kV.
#  KF2EDGRH-3.81-2*nP (C577686 drawing): pitch 3.81+-0.03, rows 12.70+-0.03 apart, PCB hole 1.40 (+0.10/-0), rear row 1.15
#    from body rear (side view; PCB-layout view shows 1.20 - discrepancy noted), body length n*3.81+1.10, depth 21.80,
#    height 22.70, pin 0.8 sq, pin length 3.70, UL 300 V / 8 A, IEC 160 V / 7 A (group C).
# Pin numbering (CNX convention, matches Conn_02xNN_Top_Bottom): 1..n = front (lower, near wire entry) row, n+1..2n = rear row.
# Front row = row nearer the board edge / plug face. Body extends from rear (y = -rear_off) to front (y = depth - rear_off) in +Y.
KEFA = {'5.08': dict(p=5.08, rows=10.00, hole=1.60, rear=1.90, depth=22.00, end=2.00, h=28.40, src='KEFA KF2EDGRH-5.08 drawing (LCSC C577726)'),
        '3.81': dict(p=3.81, rows=12.70, hole=1.40, rear=1.15, depth=21.80, end=1.10, h=22.70, src='KEFA KF2EDGRH-3.81 drawing (LCSC C577686)')}
def kefa(series, n):
    k = KEFA[series]; p = k['p']; pad = k['hole'] + 1.0
    name = f'KF2EDGRH-{series}-2x{n}P'
    x0 = -(n - 1) * p / 2; L = n * p + k['end']
    # rear row at y=0, front row at y=+rows; body from y=-rear to y=depth-rear
    yb0, yb1 = -k['rear'], k['depth'] - k['rear']
    lines = [f'(footprint "{name}" (version 20221018) (generator pcbnew) (layer "F.Cu")',
             f'  (descr "KEFA {name} two-level pluggable header, right angle; {k["src"]}; pad = hole + 1.0 mm (CNX rule); pins 1..{n} front row, {n+1}..{2*n} rear row")',
             '  (tags "KEFA KF2EDGRH two-level CNX A8")', '  (attr through_hole)',
             f'  (fp_text reference "REF**" (at 0 {yb0-1.5:.2f}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
             f'  (fp_text value "{name}" (at 0 {yb1+1.5:.2f}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    for lay, d, wd in (('F.Fab', 0.0, 0.1), ('F.SilkS', 0.12, 0.12), ('F.CrtYd', 0.5, 0.05)):
        lines.append(f'  (fp_rect (start {-L/2-d:.3f} {yb0-d:.3f}) (end {L/2+d:.3f} {yb1+d:.3f}) (stroke (width {wd}) (type solid)) (fill none) (layer "{lay}"))')
    lines.append(f'  (fp_line (start {-L/2:.3f} {yb1-0.5:.3f}) (end {L/2:.3f} {yb1-0.5:.3f}) (stroke (width 0.1) (type solid)) (layer "F.Fab"))')
    for i in range(n):
        x = x0 + i * p
        lines.append(f'  (pad "{i+1}" thru_hole {"rect" if i == 0 else "circle"} (at {x:.3f} {k["rows"]:.3f}) (size {pad:.2f} {pad:.2f}) (drill {k["hole"]:.2f}) (layers "*.Cu" "*.Mask"))')
        lines.append(f'  (pad "{n+i+1}" thru_hole circle (at {x:.3f} 0) (size {pad:.2f} {pad:.2f}) (drill {k["hole"]:.2f}) (layers "*.Cu" "*.Mask"))')
    lines.append(')')
    open(os.path.join(OUT, name + '.kicad_mod'), 'w').write('\n'.join(lines) + '\n')
    return name, L, pad
if __name__ == '__main__' or True:
    for series, ns in (('5.08', (2, 3, 6)), ('3.81', (4,))):
        for n in ns:
            nm, L, pad = kefa(series, n); print(f'{nm}: body {L:.2f} mm, pad {pad:.2f}, gap {KEFA[series]["p"]-pad:.2f}')
