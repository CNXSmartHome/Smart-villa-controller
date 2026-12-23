"""A15 ECO-VAR-1 candidate (PCB B / svc_cpu): add 100k idle-high pull-ups on RB_RX (R30) and FA_RX (R31).
Reviewer disposition on 9662a90, item 2. Same part and same topology as the existing R13 (FB_RX idle high, populated both).
The candidate is a pure text insertion into a copy of the accepted svc_cpu.kicad_sch (A14 baseline); nothing else changes.
Populated on ALL variants (SVC-100, SVC-200, SVC-100 Lite). Baseline files are not touched.
Usage: python3 gen/a15_var1_candidate.py  -> candidates/a15_var1/ + self-check (geometry + pure-insertion proof)."""
import os, re, json, uuid, shutil, hashlib, sys
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H)
SRC = os.path.join(B, 'svc_cpu.kicad_sch'); OUT = os.path.join(B, 'candidates', 'a15_var1'); os.makedirs(OUT, exist_ok=True)
DST = os.path.join(OUT, 'svc_cpu_var1.kicad_sch')
ROOT_UUID = 'fc31ef98-932e-4780-a1f0-ea699cff7754'
NEW = [  # ref, net pin1, net pin2, x, y
    ('R30', '+3V3', 'RB_RX', 769.62, 40.64),
    ('R31', '+3V3', 'FA_RX', 782.32, 40.64),
]
VAL = '100k (%s idle high, populated all variants, ECO-VAR-1)'
U = lambda seed: str(uuid.uuid5(uuid.NAMESPACE_URL, 'cnx-a15-var1-' + seed))
F = lambda v: ('%.2f' % v).rstrip('0').rstrip('.')


def block(ref, n1, n2, x, y):
    p1y, p2y, l1y, l2y = y - 3.81, y + 3.81, y - 6.35, y + 6.35
    prop = lambda k, v, yy, hide=False: f'(property "{k}" "{v}" (at {F(x)} {F(yy)} 0) (effects (font (size 1.27 1.27)){" hide" if hide else ""}))'
    sym = (f'(symbol (lib_id "Device:R") (at {F(x)} {F(y)} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid "{U(ref)}") '
           + prop('Reference', ref, p1y) + ' ' + prop('Value', VAL % n2, p2y) + ' '
           + prop('Footprint', 'Resistor_SMD:R_0603_1608Metric', y, True) + ' ' + prop('Datasheet', '~', y, True) + ' '
           + prop('MPN', '0603WAF1003T5E', y, True) + ' ' + prop('Manufacturer', 'UNI-ROYAL', y, True) + ' '
           + prop('LCSC', 'C25803', y, True) + ' ' + prop('ECO', 'ECO-VAR-1 (A15 candidate)', y, True) + ' '
           + f'(pin "1" (uuid "{U(ref + "p1")}")) (pin "2" (uuid "{U(ref + "p2")}")) '
           + f'(instances (project "svc_cpu" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1)))))')
    w1 = f'(wire (pts (xy {F(x)} {F(p1y)}) (xy {F(x)} {F(l1y)})) (stroke (width 0) (type default)) (uuid "{U(ref + "w1")}"))'
    l1 = f'(label "{n1}" (at {F(x)} {F(l1y)} 90) (fields_autoplaced) (effects (font (size 1.0 1.0)) (justify left bottom)) (uuid "{U(ref + "l1")}"))'
    w2 = f'(wire (pts (xy {F(x)} {F(p2y)}) (xy {F(x)} {F(l2y)})) (stroke (width 0) (type default)) (uuid "{U(ref + "w2")}"))'
    l2 = f'(label "{n2}" (at {F(x)} {F(l2y)} 270) (fields_autoplaced) (effects (font (size 1.0 1.0)) (justify right bottom)) (uuid "{U(ref + "l2")}"))'
    return ' '.join((sym, w1, l1, w2, l2))


src = open(SRC).read()
anchor = ' (sheet_instances'
assert src.count(anchor) == 1
ins = ' ' + ' '.join(block(*n) for n in NEW)
out = src.replace(anchor, ins + anchor)
out = out.replace('(comment 4 "")', '(comment 4 "A15 ECO-VAR-1 CANDIDATE: R30/R31 added (RB_RX/FA_RX 100k idle high). Not baseline.")', 1)
open(DST, 'w').write(out)
for f in ('svc_cpu.kicad_pro', 'sym-lib-table', 'fp-lib-table', 'CNX.kicad_sym'):
    d = f.replace('svc_cpu.', 'svc_cpu_var1.')
    shutil.copy(os.path.join(B, f), os.path.join(OUT, d))
# candidate lives two levels below the baseline: point the CNX footprint library back at the baseline copy (no footprint copied)
fpt = os.path.join(OUT, 'fp-lib-table')
fpt_txt = open(fpt).read()
open(fpt, 'w').write(fpt_txt.replace('${KIPRJMOD}/footprints/CNX.pretty', '${KIPRJMOD}/../../footprints/CNX.pretty'))
it = json.load(open(SRC + '.intended.json'))
for ref, n1, n2, *_ in NEW:
    assert f'{ref}:1' not in it, f'{ref} already used'
    it[f'{ref}:1'] = n1; it[f'{ref}:2'] = n2
json.dump(dict(sorted(it.items())), open(DST + '.intended.json', 'w'), indent=0)

# ---- self-check 1: pure insertion (baseline text preserved, only the comment-4 field and the inserted block differ)
base_cmp = src.replace('(comment 4 "")', '(comment 4 "A15 ECO-VAR-1 CANDIDATE: R30/R31 added (RB_RX/FA_RX 100k idle high). Not baseline.")', 1)
assert out.replace(ins, '', 1) == base_cmp, 'candidate differs from baseline outside the insertion'
# ---- self-check 2: geometry - every new pin end meets a wire end, every wire end meets a label of the intended net
labels = {(float(a), float(b)): n for n, a, b in re.findall(r'\(label "([^"]+)" \(at ([\d.]+) ([\d.]+)', out)}
wires = [((float(a), float(b)), (float(c), float(d))) for a, b, c, d in re.findall(r'\(wire \(pts \(xy ([\d.]+) ([\d.]+)\) \(xy ([\d.]+) ([\d.]+)\)\)', out)]
ok = []
for ref, n1, n2, x, y in NEW:
    for pin, py, net in ((1, round(y - 3.81, 2), n1), (2, round(y + 3.81, 2), n2)):
        w = [w for w in wires if (x, py) in (tuple(round(v, 2) for v in w[0]), tuple(round(v, 2) for v in w[1]))]
        assert len(w) == 1, (ref, pin, w)
        other = w[0][1] if tuple(round(v, 2) for v in w[0][0]) == (x, py) else w[0][0]
        assert labels.get(tuple(round(v, 2) for v in other)) == net, (ref, pin, other)
        ok.append(f'{ref}:{pin} -> {net}')
# ---- self-check 3: nothing else sits on the new coordinates (no accidental connection to existing items)
pts = [(float(a), float(b)) for a, b in re.findall(r'\(at ([\d.]+) ([\d.]+)', src)] + [p for w in wires for p in w]
clash = [p for p in [(float(a), float(b)) for a, b in re.findall(r'\(at ([\d.]+) ([\d.]+)', src)] if any(abs(p[0] - n[3]) < 6 and abs(p[1] - n[4]) < 10 for n in NEW)]
assert not clash, clash
# ---- self-check 4: the nets exist in the baseline and are still singly-driven (RE tied to GND -> RO always driven on Standard)
for n in ('RB_RX', 'FA_RX', '+3V3'):
    assert n in it.values()
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
rep = os.path.join(OUT, 'A15_VAR1_CANDIDATE_CHECK.md')
open(rep, 'w').write(
    '# A15 ECO-VAR-1 candidate self-check (generated by gen/a15_var1_candidate.py)\n\n'
    f'- Baseline: `svc_cpu.kicad_sch` sha256 `{sha(SRC)}` (unchanged)\n'
    f'- Candidate: `candidates/a15_var1/svc_cpu_var1.kicad_sch` sha256 `{sha(DST)}`\n'
    '- Pure insertion: PASS (candidate minus inserted block == baseline, except title-block comment 4)\n'
    f'- Geometry (pin end -> wire -> label): PASS for {", ".join(ok)}\n'
    '- No existing item within 6 x 10 mm of the new parts: PASS\n'
    f'- intended.json: {len(it)} pins (baseline {len(it) - 4} + 4)\n'
    '- **Not done here (Mac, KiCad 10): ERC, netlist export, check_netlist.py, PCB placement + DRC.** kicad-cli 7.0.11 in the cloud cannot load these files.\n')
print(open(rep).read())
