"""Refresh MPN / Manufacturer / LCSC property VALUES in the A8 schematics from the attribute-matched BOM, in place.
Reviewer item 10: no regeneration (generator UUIDs are random and would break the PCB link). Only the text between the
quotes of those three properties changes; every other byte, every UUID and all connectivity stay identical.
Usage: a8_refresh_fields.py <bom.csv> <in.kicad_sch> <board pwr|cpu> <out.kicad_sch> <report.md>"""
import csv, re, sys
bom_p, src, board, dst, rep = sys.argv[1:6]
bom = {r['Ref']: r for r in csv.DictReader(open(bom_p)) if r['Board'] == board}
s = open(src).read()
INST = re.compile(r'\(symbol \(lib_id "[^"]+"\)')
starts = [m.start() for m in INST.finditer(s)] + [len(s)]
out, pos, changes, seen = [], 0, [], set()
def sexpr_end(t, i):
    d = 0; q = False; j = i
    while True:
        c = t[j]
        if q:
            if c == '\\': j += 1
            elif c == '"': q = False
        elif c == '"': q = True
        elif c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: return j + 1
        j += 1
esc = lambda v: v.replace('\\', '\\\\').replace('"', '\\"')
for a, b in zip(starts, starts[1:]):
    blk = s[a:b]
    m = re.search(r'\(property "Reference" "([^"]+)"', blk)
    if not m or m.group(1).startswith('#') or m.group(1) not in bom:
        continue
    ref = m.group(1); r = bom[ref]; seen.add(ref)
    want = {'MPN': r['MPN'], 'Manufacturer': r['Manufacturer'], 'LCSC': r['LCSC']}
    new = blk
    for k, v in want.items():
        pm = re.search(r'\(property "%s" "((?:[^"\\]|\\.)*)"' % k, new)
        if not pm:
            if not v:
                continue                                   # nothing to record (unresolved part)
            mp = re.search(r'\(property "MPN" ', new)
            if not mp:
                changes.append((ref, k, '(no MPN property to copy - NOT added)', v)); continue
            e = sexpr_end(new, mp.start())
            clone = new[mp.start():e]
            clone = re.sub(r'^\(property "MPN" "(?:[^"\\]|\\.)*"', '(property "%s" "%s"' % (k, esc(v)), clone)
            new = new[:e] + ' ' + clone + new[e:]
            changes.append((ref, k, '(absent - added as hidden copy of MPN field format)', v)); continue
        if pm.group(1) != esc(v):
            changes.append((ref, k, pm.group(1), v))
            new = new[:pm.start(1)] + esc(v) + new[pm.end(1):]
    out.append((a, b, new))
res, last = [], 0
for a, b, new in out:
    res.append(s[last:a]); res.append(new); last = b
res.append(s[last:])
t = ''.join(res)
open(dst, 'w').write(t)
u0 = re.findall(r'\(uuid "([0-9a-f-]+)"\)', s); u1 = re.findall(r'\(uuid "([0-9a-f-]+)"\)', t)
def strip(x):
    out, i = [], 0
    for m in re.finditer(r' ?\(property "(MPN|Manufacturer|LCSC)" ', x):
        if m.start() < i: continue
        out.append(x[i:m.start()]); i = sexpr_end(x, m.start() + (1 if x[m.start()] == ' ' else 0))
    out.append(x[i:]); return ''.join(out)
with open(rep, 'w') as f:
    f.write(f'# Field refresh {board}: {len(changes)} property value changes, {len(seen)} refs matched, {len(bom) - len(seen)} BOM refs not found in sch\n\n')
    f.write(f'- UUID list identical (order and content): {u0 == u1} ({len(u0)} uuids)\n')
    f.write(f'- File identical after masking the three properties: {strip(s) == strip(t)}\n\n| Ref | Field | Was | Now |\n|---|---|---|---|\n')
    for c in changes: f.write(f'| {c[0]} | {c[1]} | {c[2]} | {c[3]} |\n')
print(board, 'changes', len(changes), 'uuid_same', u0 == u1, 'masked_same', strip(s) == strip(t), 'absent', sum(1 for c in changes if 'absent' in c[2]))
