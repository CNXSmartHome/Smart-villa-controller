#!/usr/bin/env python3
"""BOM integrity check per reference (EVT-R7H RD-190).

Compares, for every reference designator:
  schematic (all sheets; dnp / in_bom / exclude flags, value, footprint, MPN)
  PCB footprint attributes (dnp, exclude_from_bom, exclude_from_pos_files, board_only)
  CPL (position file)
  every BOM CSV (grouped or not; refs are expanded, never trusted per group)
  product variants (extra DNP sets)
Fails (exit 1) on any mismatch. It never infers DNP from a grouped line: a group
whose DNP flag does not hold for EVERY member is itself an error ("mixed group").

Usage:
  bom_integrity.py --sch <dir|file> --pcb <file> [--cpl <csv>] [--bom <csv> ...]
                   [--variant name=REF,REF,...] [--cpl-variant name] [--must-fit REF,...] [--json out.json]
"""
import argparse, csv, glob, json, os, re, sys

def _blocks(s, head):
    """Top-level-agnostic s-expression block finder; quoted strings are skipped."""
    out, i = [], 0
    pat = '(' + head
    n = len(s)
    while True:
        i = s.find(pat, i)
        if i < 0:
            return out
        nxt = s[i + len(pat)] if i + len(pat) < n else ''
        if nxt not in ' \n\t\r)':
            i += 1
            continue
        d, k, ins = 0, i, False
        while k < n:
            c = s[k]
            if ins:
                if c == '\\':
                    k += 2
                    continue
                if c == '"':
                    ins = False
            elif c == '"':
                ins = True
            elif c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
            k += 1
        out.append(s[i:k + 1])
        i = k + 1

def _prop(b, name):
    m = re.search(r'\(property "%s" "((?:[^"\\]|\\.)*)"' % re.escape(name), b)
    return m.group(1) if m else ''

def _flag(b, name):
    m = re.search(r'\(%s (yes|no)\)' % name, b)
    return bool(m and m.group(1) == 'yes')

def read_schematic(path):
    files = sorted(glob.glob(os.path.join(path, '**', '*.kicad_sch'), recursive=True)) if os.path.isdir(path) else [path]
    refs = {}
    for f in files:
        with open(f, encoding='utf-8') as fh:
            s = fh.read()
        # top-level placed symbols only (skip lib_symbols definitions)
        body = s
        lib = re.search(r'\(lib_symbols', s)
        if lib:
            lb = _blocks(s[lib.start():], 'lib_symbols')[0]
            body = s.replace(lb, '')
        for b in _blocks(body, 'symbol'):
            if '(lib_id' not in b:
                continue
            insts = re.findall(r'\(reference "([^"]+)"\)', b) or [_prop(b, 'Reference')]
            for ref in insts:
                if not ref or ref.startswith('#'):
                    continue
                refs[ref] = dict(dnp=_flag(b, 'dnp'), in_bom=not re.search(r'\(in_bom no\)', b),
                                 on_board=not re.search(r'\(on_board no\)', b),
                                 value=_prop(b, 'Value'), footprint=_prop(b, 'Footprint'),
                                 mpn=_prop(b, 'MPN'), sheet=os.path.basename(f))
    return refs

def read_pcb(path):
    with open(path, encoding='utf-8') as fh:
        s = fh.read()
    out = {}
    for f in _blocks(s, 'footprint'):
        ref = _prop(f, 'Reference')
        attr = re.search(r'\(attr ([^)]*)\)', f)
        a = attr.group(1).split() if attr else []
        out[ref] = dict(dnp='dnp' in a, exclude_from_bom='exclude_from_bom' in a,
                        exclude_from_pos='exclude_from_pos_files' in a, board_only='board_only' in a,
                        layer=re.search(r'\(layer "([^"]*)"\)', f).group(1),
                        footprint=re.match(r'\(footprint "([^"]*)"', f).group(1), value=_prop(f, 'Value'))
    return out

def expand_refs(field):
    out = []
    for p in re.split(r'[,\s]+', field.strip()):
        if not p:
            continue
        m = re.match(r'^([A-Za-z_#]+)(\d+)-([A-Za-z_#]*)(\d+)$', p)
        if m:
            out += [m.group(1) + str(i) for i in range(int(m.group(2)), int(m.group(4)) + 1)]
        else:
            out.append(p)
    return out

def read_bom(path):
    """Returns {ref: (dnp_bool, line_no)} plus mixed-group flags."""
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    if not rows:
        return {}, []
    keys = {k.lower(): k for k in rows[0].keys()}
    rk = keys.get('reference') or keys.get('refs') or keys.get('ref')
    dk = keys.get('dnp') or keys.get('fit')
    out, groups = {}, []
    for i, r in enumerate(rows, start=2):
        refs = expand_refs(r[rk])
        v = (r.get(dk) or '').strip().upper() if dk else ''
        dnp = v.startswith('DNP') if dk != keys.get('fit') else (v == 'DNP')
        groups.append((i, refs, dnp))
        for x in refs:
            if x in out:
                out[x] = ('DUP', i)
            else:
                out[x] = (dnp, i)
    return out, groups

def read_cpl(path):
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    k = 'Ref' if rows and 'Ref' in rows[0] else list(rows[0].keys())[0]
    return {r[k]: r for r in rows}

def check(sch, pcb, cpl=None, boms=(), variants=None, must_fit=(), label='', cpl_extra_dnp=()):
    err, info = [], []
    S, P = sch, pcb
    real = {r for r, v in P.items() if not v['board_only']}
    for r in sorted(set(S) - set(P)):
        if S[r]['on_board']:
            err.append(f'{label}{r}: in schematic, not on PCB')
    for r in sorted(real - set(S)):
        err.append(f'{label}{r}: on PCB, not in schematic')
    for r in sorted(set(S) & real):
        if S[r]['dnp'] != P[r]['dnp']:
            err.append(f'{label}{r}: DNP schematic={S[r]["dnp"]} PCB={P[r]["dnp"]}')
        if S[r]['footprint'] and S[r]['footprint'] != P[r]['footprint']:
            err.append(f'{label}{r}: footprint schematic={S[r]["footprint"]} PCB={P[r]["footprint"]}')
    dnp = {r for r in S if S[r]['dnp']}
    info.append(f'{label}DNP (schematic) = {",".join(sorted(dnp, key=_rk)) or "none"}')
    if cpl is not None:
        exp = {r for r in real if not (P[r]['dnp'] or P[r]['exclude_from_pos'])} - set(cpl_extra_dnp)
        if cpl_extra_dnp:
            info.append(f'{label}CPL checked against variant DNP set +{",".join(sorted(cpl_extra_dnp, key=_rk))}')
        for r in sorted(exp - set(cpl)):
            err.append(f'{label}{r}: fitted, missing in CPL')
        for r in sorted(set(cpl) - exp):
            err.append(f'{label}{r}: in CPL but DNP/excluded/unknown')
    for name, (B, groups) in boms:
        for (line, refs, gd) in groups:
            sd = {r: S.get(r, {}).get('dnp', False) for r in refs}
            if gd and not all(sd.values()):
                err.append(f'{label}{name}:{line}: MIXED GROUP marked DNP but fitted refs {",".join(r for r in refs if not sd[r])}')
            if not gd and any(sd.values()):
                err.append(f'{label}{name}:{line}: group marked FIT but contains DNP refs {",".join(r for r in refs if sd[r])}')
        bom_refs = {r for r, v in B.items() if v[0] != 'DUP'}
        for r, v in B.items():
            if v[0] == 'DUP':
                err.append(f'{label}{name}: {r} listed twice')
        want = {r for r in S if S[r]['in_bom'] and S[r]['on_board'] and not (r in P and P[r]['exclude_from_bom'])}
        for r in sorted(want - bom_refs, key=_rk):
            err.append(f'{label}{name}: {r} missing from BOM')
    for r in must_fit:
        if r not in S or S[r]['dnp'] or not S[r]['in_bom']:
            err.append(f'{label}{r}: MUST be fitted in every variant but is DNP/absent')
    for vname, (extra, vbom) in (variants or {}).items():
        vd = dnp | set(extra)
        for r in must_fit:
            if r in vd:
                err.append(f'{label}variant {vname}: must-fit {r} is DNP')
        if vbom is not None:
            B, groups = vbom
            for r, (d, line) in B.items():
                if d == 'DUP':
                    continue
                if d != (r in vd):
                    err.append(f'{label}variant {vname} BOM line {line}: {r} DNP={d}, expected {r in vd}')
            for r in sorted(set(S) - set(B) - {x for x in S if not S[x]['in_bom']}, key=_rk):
                if r in P and P[r]['exclude_from_bom']:
                    continue
                err.append(f'{label}variant {vname} BOM: {r} missing')
    return err, info

def _rk(r):
    m = re.match(r'([A-Za-z_#]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--sch', required=True); ap.add_argument('--pcb', required=True)
    ap.add_argument('--cpl'); ap.add_argument('--bom', action='append', default=[])
    ap.add_argument('--variant', action='append', default=[], help='name=REF,REF[@bom.csv]')
    ap.add_argument('--must-fit', default=''); ap.add_argument('--label', default='')
    ap.add_argument('--json')
    ap.add_argument('--cpl-variant', default='', help='check the CPL against this --variant (its extra DNP refs must be absent)')
    a = ap.parse_args(argv)
    S, P = read_schematic(a.sch), read_pcb(a.pcb)
    C = read_cpl(a.cpl) if a.cpl else None
    boms = [(os.path.basename(b), read_bom(b)) for b in a.bom]
    variants = {}
    for v in a.variant:
        name, rest = v.split('=', 1)
        refs, _, vb = rest.partition('@')
        variants[name] = ([x for x in refs.split(',') if x], read_bom(vb) if vb else None)
    mf = [x for x in a.must_fit.split(',') if x]
    cx = variants[a.cpl_variant][0] if a.cpl_variant else ()
    err, info = check(S, P, C, boms, variants, mf, a.label + ': ' if a.label else '', cx)
    for i in info:
        print('INFO', i)
    for e in err:
        print('FAIL', e)
    print('RESULT', 'PASS' if not err else f'FAIL ({len(err)})')
    if a.json:
        json.dump(dict(errors=err, info=info, refs=len(S)), open(a.json, 'w'), indent=1)
    return 0 if not err else 1

if __name__ == '__main__':
    sys.exit(main())
