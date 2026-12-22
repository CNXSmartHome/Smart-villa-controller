"""RD-A13-03 ECO-PKG-1 PCB: swap U5/U15/U19/U22/U25 footprints VSSOP-8 (DCU) -> SSOP-8_2.95x2.8mm_P0.65mm (DCT) in place.
Kept from the old footprint: uuid, position/rotation/layer, all properties (Reference, Value, fields), path/sheet info, attributes.
Taken from an existing same-side SSOP-8 footprint on this board (U42, KiCad library, rot 0): descr, tags, fp_* graphics (courtyard,
fab, silk), pads (geometry), 3D model. Pad nets are copied from the old footprint by pad number (same TI pinout for DCU and DCT:
1 CLK, 2 D, 3 /Q, 4 GND, 5 Q, 6 /CLR, 7 /PRE, 8 VCC). New pad / graphic UUIDs are generated. Usage: a13_pkg1_swap.py <pcb>"""
import sys, re, uuid
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import pcbparse as P
def children(b):
    out = []; d = 0; st = None; q = False; esc = False
    for i, c in enumerate(b):
        if q:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': q = False
            continue
        if c == '"': q = True
        elif c == '(':
            d += 1
            if d == 2: st = i
        elif c == ')':
            if d == 2: out.append(b[st:i + 1])
            d -= 1
    return out
f = sys.argv[1]; t = open(f).read(); F = P.footprints(t)
tmpl = t[F['U42']['span'][0]:F['U42']['span'][1]]; assert F['U42']['layer'] == 'F.Cu' and F['U42']['rot'] == 0
tc = children(tmpl)
GRAPH = lambda c: c.startswith(('(fp_line', '(fp_rect', '(fp_circle', '(fp_arc', '(fp_poly', '(fp_text'))
new_uuid = lambda s: re.sub(r'\(uuid "[^"]+"\)', lambda m: f'(uuid "{uuid.uuid4()}")', s)
for ref in ('U5', 'U15', 'U19', 'U22', 'U25'):
    F = P.footprints(t); s, e = F[ref]['span']; old = t[s:e]
    assert F[ref]['layer'] == 'F.Cu' and F[ref]['rot'] == 0, ref
    oc = children(old)
    nets = {re.match(r'\(pad "([^"]*)"', c).group(1): re.search(r"\(net (?:\d+ )?\"[^\"]*\"\)", c).group(0) for c in oc if c.startswith('(pad') and re.search(r'\(net ', c)}
    keep = [c for c in oc if not (GRAPH(c) or c.startswith(('(pad', '(model', '(descr', '(tags', '(embedded_fonts')))]
    head = [c for c in keep if c.startswith(('(layer', '(uuid', '(at'))]
    rest = [c for c in keep if c not in head]
    newpads = []
    for c in tc:
        if not c.startswith('(pad'): continue
        num = re.match(r'\(pad "([^"]*)"', c).group(1)
        c2 = re.sub(r"\(net (?:\d+ )?\"[^\"]*\"\)", lambda m: nets[num], c) if re.search(r'\(net ', c) else c.replace('(uuid', nets[num] + '\n\t\t\t(uuid', 1)
        newpads.append(new_uuid(c2))
    parts = head + [c for c in tc if c.startswith(('(descr', '(tags'))] + rest + [new_uuid(c) for c in tc if GRAPH(c)] + newpads + [c for c in tc if c.startswith(('(embedded_fonts', '(model'))]
    blk = '(footprint "Package_SO:SSOP-8_2.95x2.8mm_P0.65mm"\n\t\t' + '\n\t\t'.join(parts) + '\n\t)'
    t = t[:s] + blk + t[e:]
    print(ref, 'swapped; pads', len(newpads), 'nets', {k: v.split('"')[1] for k, v in sorted(nets.items())})
open(f, 'w').write(t)
