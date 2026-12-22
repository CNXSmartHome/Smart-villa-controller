"""R8-A8 preliminary placement (no routing). Edits footprint (at x y rot) in a KiCad 10 .kicad_pcb produced by
'Update PCB from Schematic' on the Mac. Passives follow the IC they share most local nets with; clusters are shelf-packed
into functional zones. Output is a starting point for manual refinement in KiCad, NOT a released layout.
usage: a8_place.py pwr|cpu in.kicad_pcb out.kicad_pcb report.md"""
import re, sys, math, collections
BOARD, SRC, DST, REP = sys.argv[1:5]
O = (100.0, 100.0)
t = open(SRC).read()

def blocks(t):  # top-level footprint blocks -> (start, end)
    out = []; i = 0
    while True:
        i = t.find('\n\t(footprint "', i)
        if i < 0: return out
        s = i + 2; d = 0; j = s
        while True:
            c = t[j]
            if c == '(': d += 1
            elif c == ')':
                d -= 1
                if d == 0: break
            elif c == '"':
                j += 1
                while t[j] != '"':
                    j += 2 if t[j] == '\\' else 1
            j += 1
        out.append((s, j + 1)); i = j

FP = {}
for s, e in blocks(t):
    b = t[s:e]
    ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
    val = re.search(r'\(property "Value" "([^"]*)"', b).group(1)
    lib = re.match(r'\(footprint "([^"]+)"', b).group(1)
    xs, ys = [], []
    for ch in b.split('\n\t\t('):
        if '(layer "F.CrtYd")' not in ch or not ch.startswith('fp_'): continue
        if ch.startswith('fp_circle'):
            c = re.search(r'\(center (-?[\d.]+) (-?[\d.]+)\)\s*\(end (-?[\d.]+) (-?[\d.]+)\)', ch)
            cx_, cy_, ex, ey = map(float, c.groups()); rr = math.hypot(ex - cx_, ey - cy_)
            xs += [cx_ - rr, cx_ + rr]; ys += [cy_ - rr, cy_ + rr]; continue
        for p in re.finditer(r'\((?:start|end|xy|center|mid) (-?[\d.]+) (-?[\d.]+)\)', ch):
            xs.append(float(p.group(1))); ys.append(float(p.group(2)))
    if not xs:
        for p in re.finditer(r'\(pad "[^"]*" \w+ \w+\s*\(at (-?[\d.]+) (-?[\d.]+)', b):
            xs.append(float(p.group(1))); ys.append(float(p.group(2)))
        xs = [min(xs) - 1, max(xs) + 1]; ys = [min(ys) - 1, max(ys) + 1]
    fx, fy = [], []
    for ch in b.split('\n\t\t('):
        if '(layer "F.Fab")' not in ch or not ch.startswith(('fp_line', 'fp_rect', 'fp_poly')): continue
        for p in re.finditer(r'\((?:start|end|xy) (-?[\d.]+) (-?[\d.]+)\)', ch):
            fx.append(float(p.group(1))); fy.append(float(p.group(2)))
    fab = (min(fx), min(fy), max(fx), max(fy)) if fx else None
    nets = set(re.findall(r'\(net (?:\d+ )?"([^"]*)"\)', b))
    FP[ref] = dict(fab=fab, val=val, lib=lib, bb=(min(xs), min(ys), max(xs), max(ys)), nets=nets, pos=None)

B_Y0 = 23.0
STAND_B = [(3.5, 3.5), (68.0, 3.5), (3.5, 24.0), (96.5, 24.0)]   # PCB B coords: shared stack (insert <- PCB A <- 11 mm standoff <- PCB B <- M3 screw)
EXTRA_A = [(95.0, 5.0), (95.0, 76.5)]
HOLES = [(x, y) for x, y in STAND_B] if BOARD == 'cpu' else [(x, B_Y0 + y) for x, y in STAND_B] + EXTRA_A
KEEP_R = 3.6
def hits_hole(x0, y0, x1, y1):
    for hx, hy in HOLES:
        cx = min(max(hx, x0), x1); cy = min(max(hy, y0), y1)
        if (cx - hx) ** 2 + (cy - hy) ** 2 < KEEP_R ** 2: return True
    return False
def redo_holes(t):
    t = re.sub(r'\n\t\(gr_circle\n\t\t\(center [^)]*\)\n\t\t\(end [^)]*\)(?:.|\n)*?\n\t\)', '', t)
    add = ''
    for x, y in HOLES:
        for lay, r in (('Edge.Cuts', 1.6), ('Cmts.User', 3.5)):
            add += (f'\n\t(gr_circle\n\t\t(center {O[0]+x:.3f} {O[1]+y:.3f})\n\t\t(end {O[0]+x+r:.3f} {O[1]+y:.3f})\n\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type default)\n\t\t)\n\t\t(fill no)\n\t\t(layer "{lay}")\n\t)')
    i = t.rfind(')'); return t[:i].rstrip('\n') + add + '\n)\n'
fan = collections.Counter(n for f in FP.values() for n in f['nets'])
GLOBAL = {n for n, c in fan.items() if c > 8 or n in ('GND', '+3V3', '+5V_BUCK', '+5V_LATCH', '24V_RAIL', '24V_BUCK', '24V_IN')}
def is_anchor(r): return re.match(r'(U|Q|L|F|J|SW|Y)\d', r) is not None
anchors = [r for r in FP if is_anchor(r)]
owner = {}
for r, f in FP.items():
    if is_anchor(r): continue
    best, bs = None, 0
    for a in anchors:
        sc = len((f['nets'] & FP[a]['nets']) - GLOBAL)
        if sc > bs: best, bs = a, sc
    owner[r] = best
# second pass: passives with no anchor follow a passive that has one
for r in list(owner):
    if owner[r] is None:
        for q, a in owner.items():
            if a and (FP[r]['nets'] & FP[q]['nets']) - GLOBAL: owner[r] = a; break

SMALL = re.compile(r'(R_0603|R_0805|R_1206|C_0603|C_0805|C_1206|D_SOD-323|TestPoint|LED_0603)')
def is_small(r): return not is_anchor(r) and SMALL.search(FP[r]['lib']) is not None
OCC = {'F': [], 'B': []}
def occ_rect(ref):
    x, y, rot = FP[ref]['pos']; x0, y0, x1, y1 = bb_rot(FP[ref]['bb'], rot)
    if FP[ref]['side'] == 'B': y0, y1 = -y1, -y0
    return (x + x0, y + y0, x + x1, y + y1)
def place(ref, x, y, rot=0, side='F'):
    FP[ref]['pos'] = (x, y, rot); FP[ref]['side'] = side
    r = occ_rect(ref); OCC[side].append(r)
    if re.match(r'J\d', ref) or 'THT' in FP[ref]['lib'] or 'KF2EDGRH' in FP[ref]['lib']:   # through-hole parts block both sides
        OCC['B' if side == 'F' else 'F'].append(r)
def busy(side, x0, y0, x1, y1):
    return any(not (x1 <= a0 or x0 >= a1 or y1 <= b0 or y0 >= b1) for a0, b0, a1, b1 in OCC[side])

def bb_rot(bb, rot):
    x0, y0, x1, y1 = bb
    if rot == 180: return (-x1, -y1, -x0, -y0)
    if rot == 90: return (y0, -x1, y1, -x0)        # KiCad +90 (CCW on screen, y down): (x, y) -> (y, -x)
    if rot == 270: return (-y1, x0, -y0, x1)       # (x, y) -> (-y, x)
    return bb

def put_bbox(ref, bx0, by0, rot=0, side='F'):   # place so that the (rotated, mirrored if bottom) courtyard's top-left = (bx0, by0)
    x0, y0, x1, y1 = bb_rot(FP[ref]['bb'], rot)
    if side == 'B': y0, y1 = -y1, -y0
    place(ref, bx0 - x0, by0 - y0, rot, side)

def pack(zone_name, rect, refs, rep, gap=0.35, side='F'):
    x0, y0, x1, y1 = rect; cx, cy, rowh = x0, y0, 0; placed = []; over = []
    if side == 'F': refs = sorted(refs, key=lambda r: -(FP[r]['bb'][3] - FP[r]['bb'][1]))   # shelf packing: tallest first
    for r in refs:
        bx0, by0, bx1, by1 = FP[r]['bb']; w, h = bx1 - bx0 + gap, by1 - by0 + gap
        if cx + w > x1: cx, cy, rowh = x0, cy + rowh, 0
        tries = 0
        while cy + h <= y1 and (hits_hole(cx, cy, cx + w, cy + h) or busy(side, cx - 0.05, cy - 0.05, cx + w - 0.25, cy + h - 0.25)) and tries < 20000:
            cx += 0.5; tries += 1
            if cx + w > x1: cx, cy, rowh = x0, cy + 0.5, 0
        if cy + h > y1 or tries >= 20000: over.append(r); continue
        put_bbox(r, cx, cy, 0, side); placed.append(r); cx += w; rowh = max(rowh, h)
    area = sum((FP[r]['bb'][2]-FP[r]['bb'][0]) * (FP[r]['bb'][3]-FP[r]['bb'][1]) for r in placed)
    za = (x1 - x0) * (y1 - y0)
    rep.append(f'| {side}: {zone_name} | {x0:.1f},{y0:.1f} – {x1:.1f},{y1:.1f} | {len(placed)} | {area/za*100:.0f} % | {", ".join(over) if over else "-"} |')
    return over

def cluster(anchor_list):
    out = []
    for a in anchor_list:
        out.append(a); out += sorted([r for r, o in owner.items() if o == a], key=lambda r: (r[0], int(re.sub(r'\D', '', r) or 0)))
    return out

rep = ['| Zone | rect (mm, board coords) | parts | courtyard fill | did not fit |', '|---|---|---|---|---|']
if BOARD == 'pwr':
    # Edge 1 (y=0, wire entry outward, rot 180): J3 OUT56_AUX3, J2 OUT_DI, J1 PWR_AUX2 (power next to the power corner)
    x = 8.0
    for r in ('J3', 'J2', 'J1'):
        bb = bb_rot(FP[r]['bb'], 180); put_bbox(r, x, -0.5, 180); x += bb[2] - bb[0] + 1.5
    # Edge 2 (y=81.5, rot 0): J4 PULSE_IR, J7 BUS3, J6 BUS2, J5 RB (RoomBus next to the eFuse corner)
    x = 8.0
    for r in ('J4', 'J7', 'J6', 'J5'):
        bb = FP[r]['bb']; put_bbox(r, x, 81.5 + 0.5 - (bb[3] - bb[1]), 0); x += bb[2] - bb[0] + 1.5
    # J8 socket centred in the PCB B band (band y 23.0..58.7), x centre 50
    # J8 pad 1 at x 5.55, first row at y = 23.0 + 29.6 (PCB B lower part, under-module area of PCB B stays free of THT pins)
    bb = bb_rot(FP['J8']['bb'], 90); cxp = 4.05; cyp = B_Y0 + 29.6; place('J8', cxp, cyp, 90)   # pad 1 x 4.05 -> pad 72 x 92.95, as far from the ESP32 antenna end as the standoff allows
    j8y0 = cyp + bb[1]; j8y1 = cyp + bb[3]
    import json; json.dump({'J8_at': [cxp, cyp]}, open(DST + '.b2b.json', 'w'))   # pad 1 is the footprint origin
    G = {
     'PWR': ['F1', 'Q1', 'F2', 'U1', 'L1', 'U2', 'U3', 'Q2', 'U4', 'U5', 'Q3', 'Q4', 'U6', 'U7'],
     'OUT': ['U41', 'Q5', 'U36', 'U32', 'U21', 'U45', 'Q7', 'U42', 'U33', 'U24'],
     'SAFE': ['U8', 'U9', 'U10', 'U11', 'U12', 'U13', 'U14', 'U15', 'U16', 'U17', 'U18', 'U19', 'U20', 'U22', 'U23', 'U25', 'U26', 'U27', 'U28', 'U29', 'U30', 'U31', 'U34', 'U35', 'U37', 'U38', 'U39', 'U40', 'U43', 'U44'],
     'IO': ['U46', 'U47', 'Q9', 'F5', 'F8', 'F9'],
     'BUS': ['U48', 'F3', 'F4', 'F6', 'F7'],
    }
    used = {'J1','J2','J3','J4','J5','J6','J7','J8'}
    left = []
    # C1 10x10 (tall) must be outside the PCB B band: Edge-1 corner
    c1 = ['C1'] if 'C1' in FP else []
    for r in c1: owner.pop(r, None)
    Z = [
     ('E1 corner: power in/buck/LDO/OVP', (76.5, 0.5, 99.5, 21.5), c1 + cluster(G['PWR'])),
     ('Band right: power overflow (next to E1 corner)', (78.0, 23.5, 99.5, j8y0 - 0.3), cluster(G['PWR'])),
     ('Band left: outputs (HSD, rail switches, filters)', (7.5, 23.5, 38.0, j8y0 - 0.3), cluster(G['OUT'])),
     ('Band middle: I/O expanders, DI/IR', (38.0, 23.5, 56.0, j8y0 - 0.3), cluster(G['IO'])),
     ('Band right: safety logic', (56.0, 23.5, 78.0, j8y0 - 0.3), cluster(G['SAFE'])),
     ('E2 corner: RoomBus eFuse / field protection', (81.0, 59.0, 99.5, 81.0), cluster(G['BUS'])),
    ]
    over, overb = [], []
    for name, rect, refs in Z:
        if name.startswith('Band right: power overflow'):
            refs, over, overb = over + overb, [], []
        else:
            refs = [r for r in refs if r in FP and r not in used]; used |= set(refs)
        over += pack(name, rect, [r for r in refs if not is_small(r)], rep)
        overb += pack(name, rect, [r for r in refs if is_small(r)], rep, side='B')
    rest = [r for r in FP if FP[r]['pos'] is None and r not in used]
    SP = [('Spill: band (any)', (0.5, 23.5, 99.5, j8y0 - 0.3)), ('Spill: below J8', (0.5, j8y1 + 0.3, 99.5, 58.9)), ('Spill: E2 corner', (81.0, 59.0, 99.5, 81.0)), ('Spill: E1 corner', (76.5, 0.5, 99.5, 21.5))]
    top = over + [r for r in rest if not is_small(r)]; bot = overb + [r for r in rest if is_small(r)]
    for name, rect in SP:
        if top: top = pack(name, rect, top, rep)
        if bot: bot = pack(name, rect, bot, rep, side='B')
    # last resort: low-profile packages (SOT/VSSOP/SMA/SMB) that found no top-side room go to the bottom side
    LOW = re.compile(r'(SOT-23|SOT-353|SOT-363|VSSOP|SSOP-8|D_SMA|D_SMB)')
    lowb = [r for r in top if LOW.search(FP[r]['lib'])]; top = [r for r in top if r not in lowb]
    for name, rect in [('Last resort (low profile)', (0.5, 23.5, 99.5, j8y0 - 0.3)), ('Last resort 2', (81.0, 59.0, 99.5, 81.0))]:
        if lowb: lowb = pack(name, rect, lowb, rep, side='B')
    unplaced = top + bot + lowb
else:
    # PCB B 100 x 35.7: J2 header on B.Cu mirrored under J8 (x centre 50, y 40.85-23.0 = 17.85 from PCB B edge)
    # J2 on B.Cu, rot 270: flipped PinHeader pattern == PinSocket pattern rotated 180 (KiCad socket pads are mirrored), so
    # rot 270 here matches J8 rot 90 on PCB A pad-for-pad; pad 1 (footprint origin) sits exactly over J8 pad 1 (PCB B y offset 23.0)
    import json; j8 = json.load(open(sys.argv[5]))['J8_at']
    place('J2', j8[0], j8[1] - 23.0, 270, 'B')
    j2y0 = j8[1] - 23.0 - 1.6; j2y1 = j8[1] - 23.0 + 2.54 + 1.6   # keep-out band around the 2-row header
    # ESP32 module at the right end, antenna overhang at the board edge (x=100): module long axis across the 35.7 mm depth
    G = {'CPU': ['U1', 'Y1', 'U2', 'U3'], 'BUS': ['U4', 'U5', 'U6'], 'UI': ['J1', 'SW1', 'SW2', 'SW3', 'SW4', 'SW5', 'SW6']}
    used = {'J2'}
    # rotate 270 so the antenna end points to +X; module body (F.Fab) flush with the board edge at x = 100, centred in depth
    fb = bb_rot(FP['U1']['fab'], 270); place('U1', 100.0 - fb[2], 1.5 - fb[1], 270); used.add('U1')
    u1x0 = FP['U1']['pos'][0] + fb[0]
    Z = [('Upper-left: CPU support, USB, buttons, DIP', (0.3, 0.3, 40.0, j2y0 - 0.3), cluster(['Y1', 'U2', 'U3']) + cluster(G['UI'])),
         ('Upper-middle: field-bus transceivers', (40.0, 0.3, u1x0 - 0.3, j2y0 - 0.3), cluster(G['BUS']))]
    over, overb = [], []
    for name, rect, refs in Z:
        refs = [r for r in refs if r in FP and r not in used]; used |= set(refs)
        over += pack(name, rect, [r for r in refs if not is_small(r)], rep)
        overb += pack(name, rect, [r for r in refs if is_small(r)], rep, side='B')
    rest = [r for r in FP if FP[r]['pos'] is None and r not in used]
    top = over + [r for r in rest if not is_small(r)]; bot = overb + [r for r in rest if is_small(r)]
    for name, rect in [('Spill: upper band', (0.3, 0.3, u1x0 - 0.3, j2y0 - 0.3)), ('Spill: right of module foot', (u1x0, 19.5, 99.7, j2y0 - 0.3)), ('Spill: under module (bottom only, not under antenna)', (u1x0, 0.3, 93.0, j2y0 - 0.3))]:
        if top and 'bottom only' not in name: top = pack(name, rect, top, rep)
        if bot: bot = pack(name, rect, bot, rep, side='B')
    unplaced = top + bot

def flip(b):
    # mirror a top-side footprint to the bottom (KiCad top/bottom flip about the X axis): local y -> -y, angles -> -a, F.* <-> B.*
    head, body = b.split('\n', 1)
    body = re.sub(r'\((at|start|end|xy|center|mid) (-?[\d.]+) (-?[\d.]+)( -?[\d.]+)?\)',
                  lambda m: f'({m.group(1)} {m.group(2)} {-float(m.group(3)):g}' + (f' {-float(m.group(4)):g}' if m.group(4) else '') + ')' if not m.group(0).startswith('(at ') or True else m.group(0), body)
    body = re.sub(r'"F\.(Cu|SilkS|Fab|CrtYd|Paste|Mask|Adhes)"', lambda m: f'"B.{m.group(1)}"', body)
    if '(justify' not in body: body = body.replace('(effects', '(effects (justify mirror)')   # back-side text reads mirrored
    return head + '\n' + body.replace('(layer "B.Cu")', '(layer "B.Cu")', 1)
# write back
out = []; last = 0
for s, e in blocks(t):
    b = t[s:e]; ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1); p = FP[ref]['pos']
    if p:
        x, y, rot = p
        if FP[ref].get('side') == 'B': b = flip(b)
        b = re.sub(r'\n\t\t\(at [^)]*\)', f'\n\t\t(at {O[0]+x:.3f} {O[1]+y:.3f}' + (f' {rot}' if rot else '') + ')', b, count=1)
        if rot:   # rotate absolute pad/text angles with the footprint
            b = re.sub(r'(\(pad "[^"]*" \w+ \w+\s*\(at -?[\d.]+ -?[\d.]+)( -?[\d.]+)?\)', lambda m: f'{m.group(1)} {((float(m.group(2) or 0) + rot) % 360):g})', b)
    out.append(t[last:s]); out.append(b); last = e
out.append(t[last:]); open(DST, 'w').write(redo_holes(''.join(out)))
nplaced = sum(1 for f in FP.values() if f['pos'])
rep.insert(0, f'# A8 preliminary placement report — {"PCB A svc_pwr" if BOARD=="pwr" else "PCB B svc_cpu"}\n\n{nplaced}/{len(FP)} footprints placed by script; not placed: {", ".join(unplaced) if unplaced else "none"}.\n')
open(REP, 'w').write('\n'.join(rep) + '\n')
print('\n'.join(rep))
