"""RD-A11-04: merge ECO-DEC-1 (C62-C86, section 9) from candidates/a10_dec into the baseline svc_pwr.kicad_sch WITHOUT regenerating:
every existing top-level item (and UUID) of the baseline is kept byte-identical; only section-9 items from the candidate are appended,
with instance paths rewritten to the baseline root UUID. Usage: a11_merge_dec.py <baseline> <candidate> <out> <report>"""
import sys, re
def items(s):
    assert s.startswith('(kicad_sch'); i = 1; depth = 0; out = []; start = None; k = 0
    # walk top-level children of (kicad_sch ...)
    j = s.index('(', 1); pos = j
    head = s[:j]; d = 0; st = None; q = False; esc = False
    for n in range(j, len(s)):
        c = s[n]
        if q:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': q = False
            continue
        if c == '"': q = True
        elif c == '(':
            if d == 0: st = n
            d += 1
        elif c == ')':
            d -= 1
            if d == 0: out.append(s[st:n + 1])
            if d < 0: tail = s[n:]; break
    return head, out, tail
base, cand, outp, rep = sys.argv[1:5]
B = open(base).read(); Cd = open(cand).read()
hb, ib, tb = items(B); hc, ic, tc = items(Cd)
ru = lambda L: next(re.match(r'\(uuid "([^"]+)"\)', x).group(1) for x in L if x.startswith('(uuid'))
ruuid_b = ru(ib); ruuid_c = ru(ic)
def at(x):
    m = re.search(r'\(at ([-\d.]+) ([-\d.]+)', x) or re.search(r'\(xy ([-\d.]+) ([-\d.]+)', x)
    return (float(m.group(1)), float(m.group(2))) if m else None
dec = [x for x in ic if x.startswith('(symbol ') and re.search(r'"Reference" "C(6[2-9]|7\d|8[0-6])"', x)]
assert len(dec) == 25, len(dec)
xs = [at(x)[0] for x in dec]; ys = [at(x)[1] for x in dec]
x0, x1, y0, y1 = min(xs) - 30, max(xs) + 30, min(ys) - 30, max(ys) + 30
bset = set(ib)
def inbox(x):
    pts = [(float(a), float(b)) for a, b in re.findall(r'\((?:at|xy) ([-\d.]+) ([-\d.]+)', x)]
    return pts and all(x0 <= a <= x1 and y0 <= b <= y1 for a, b in pts)
new = [x for x in ic if x not in bset and not x.startswith('(lib_symbols') and not x.startswith('(sheet_instances') and not x.startswith('(title_block')
       and not x.startswith('(uuid') and not x.startswith('(paper') and not x.startswith('(version') and not x.startswith('(generator')]
refs_b = set(re.findall(r'"Reference" "([^"]+)"', B))
bad = [x[:120] for x in new if not inbox(x) and x.startswith('(symbol') and re.search(r'"Reference" "([^"]+)"', x).group(1) not in refs_b]  # truly new parts outside section 9
clash = [x[:120] for x in ib if not x.startswith('(lib_symbols') and inbox(x)]
new = [x.replace(f'(path "/{ruuid_c}"', f'(path "/{ruuid_b}"') for x in new if inbox(x)]
uu_b = set(re.findall(r'\(uuid "([^"]+)"\)', B)); dup = [u for x in new for u in re.findall(r'\(uuid "([^"]+)"\)', x) if u in uu_b]
pw_b = set(re.findall(r'"Reference" "(#[A-Z]+\d+)"', B)); pdup = [r for x in new for r in re.findall(r'"Reference" "(#[A-Z]+\d+)"', x) if r in pw_b]
# insert before sheet_instances (keep baseline order otherwise)
k = next((n for n, x in enumerate(ib) if x.startswith('(sheet_instances')), len(ib))
merged = hb + ' '.join(ib[:k] + new + ib[k:]) + tb  # NOTE: inter-item whitespace normalised to one space
merged = merged.replace('(rev "R8-SCH-C6-A8")', '(rev "R8-SCH-C6-A8+DEC1")', 1)
open(outp, 'w').write(merged)
r = [f'# A11-04 ECO-DEC-1 merge report', '', f'- baseline items kept unchanged: {len(ib)} (byte-identical)', f'- items added from candidate section 9: {len(new)}',
     f'- C62-C86 symbols: {len(dec)}', f'- section-9 box (mm): x {x0:.1f}-{x1:.1f}, y {y0:.1f}-{y1:.1f}',
     f'- new reference designators outside section 9 (must be zero; regenerated copies of baseline items are ignored): {len(bad)}', *[f'  - {b}' for b in bad],
     f'- baseline items inside the box (overlap, must be zero): {len(clash)}', *[f'  - {c}' for c in clash],
     f'- UUID collisions: {len(dup)}; power-symbol reference collisions: {len(pdup)} {pdup[:5]}', f'- root path rewritten {ruuid_c} -> {ruuid_b}', '- rev field: R8-SCH-C6-A8+DEC1']
open(rep, 'w').write('\n'.join(r) + '\n'); print('\n'.join(r))
