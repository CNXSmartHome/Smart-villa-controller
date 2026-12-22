"""Negative mutation tests for test_bom_integrity.py (IR-BOM-01). Each mutation is applied to a temporary copy of the
main BOM, one of the two variant BOMs, or the identity table; the integrity test MUST report >= 1 failure for every
mutation and 0 for the unmodified baseline. Run: python3 test_bom_mutations.py (exit 0 = every mutation caught)."""
import csv, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_bom_integrity as T


def rows(p):
    with open(p) as f:
        r = csv.DictReader(f); return r.fieldnames, list(r)


def write(p, fields, data):
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(data)


def edit(target, board, ref, **chg):
    def f(fields, data):
        hit = [r for r in data if r.get('Board') == board and r.get('Ref') == ref] if board else [r for r in data if r.get('LCSC') == ref]
        assert hit, (target, board, ref)
        for r in hit: r.update(chg)
        return data
    return target, f


def dup(target, board, ref):
    return target, lambda fields, data: data + [dict(next(r for r in data if (r['Board'], r['Ref']) == (board, ref)))]


def drop(target, board, ref):
    return target, lambda fields, data: [r for r in data if (r['Board'], r['Ref']) != (board, ref)]


def both(*muts):   # same edit in main and both variant BOMs (a consistent but wrong change)
    return list(muts)


M = [
    ('reviewer case: main pwr C10 10uF -> C28234 2.2uF', [edit('bom', 'pwr', 'C10', MPN='CL21B225KOFNNNE', LCSC='C28234')]),
    ('reviewer case applied consistently to all three BOMs', [edit(t, 'pwr', 'C10', MPN='CL21B225KOFNNNE', LCSC='C28234') for t in ('bom', 'v100', 'v200')]),
    ('SVC-100 only: pwr C10 -> 2.2uF', [edit('v100', 'pwr', 'C10', MPN='CL21B225KOFNNNE', LCSC='C28234')]),
    ('SVC-200 only: cpu R13 100k -> 10k', [edit('v200', 'cpu', 'R13', MPN='0603WAF1002T5E', LCSC='C25804')]),
    ('tolerance: pwr R9 0.1% -> 1% part (all BOMs)', [edit(t, 'pwr', 'R9', MPN='0603WAF1002T5E', LCSC='C25804') for t in ('bom', 'v100', 'v200')]),
    ('package: pwr R12 0805 -> 0603 part (all BOMs)', [edit(t, 'pwr', 'R12', MPN='0603WAF4701T5E', LCSC='C23162') for t in ('bom', 'v100', 'v200')]),
    ('dielectric: pwr C10 X7R -> X5R C15850 (all BOMs)', [edit(t, 'pwr', 'C10', MPN='CL21A106KAYNNNE', LCSC='C15850') for t in ('bom', 'v100', 'v200')]),
    ('capacitor voltage: pwr C17 220nF (25 V part) requirement raised to 50V', [edit(t, 'pwr', 'C17', Value='220nF 50V') for t in ('bom', 'v100', 'v200')]),
    ('capacitor tolerance: requirement 5% on a 10% part', [edit(t, 'pwr', 'C10', Value='10uF 16V X7R 5%') for t in ('bom', 'v100', 'v200')]),
    ('resistor voltage: listing C25804 rated 25 V on a 30 V rail', [edit('identity', None, 'C25804', VoltV='25')]),
    ('identity: LCSC kept, MPN changed (all BOMs)', [edit(t, 'pwr', 'C10', MPN='GRM21BR71C106KE51L') for t in ('bom', 'v100', 'v200')]),
    ('identity: listing says other MPN for C49678', [edit('identity', None, 'C49678', MPN='CL21B104KBCNNNC')]),
    ('duplicate ref in SVC-200 BOM', [dup('v200', 'cpu', 'R1')]),
    ('duplicate ref in SVC-100 BOM', [dup('v100', 'pwr', 'C10')]),
    ('missing ref in SVC-100 BOM', [drop('v100', 'pwr', 'R12')]),
    ('missing ref in SVC-200 BOM', [drop('v200', 'cpu', 'U1')]),
    ('missing ref in main BOM', [drop('bom', 'pwr', 'F1')]),
    ('FIT/DNP parity: SVC-100 pwr F3 FIT -> DNP', [edit('v100', 'pwr', 'F3', Fit='DNP')]),
    ('FIT/DNP parity: SVC-200 pwr C40 FIT -> DNP', [edit('v200', 'pwr', 'C40', Fit='DNP')]),
    ('FIT/DNP parity: main says SVC-100 F6 FIT', [edit('bom', 'pwr', 'F6', **{'SVC-100': 'FIT'})]),
    ('unresolved: new UNASSIGNED FIT ref (all BOMs)', [edit(t, 'pwr', 'R7', MPN='UNASSIGNED', LCSC='') for t in ('bom', 'v100', 'v200')]),
    ('unresolved: C9 silently assigned a wrong part', [edit(t, 'pwr', 'C9', MPN='CL10C102JB8NNNC', LCSC='C163508') for t in ('bom', 'v100', 'v200')]),
    ('unresolved: RS-485 560R assigned (all BOMs)', [edit(t, 'cpu', 'R16', MPN='0603WAF5600T5E', LCSC='C23204') for t in ('bom', 'v100', 'v200')]),
    ('variant value drift: SVC-200 value text differs', [edit('v200', 'pwr', 'C8', Value='2.2uF 6.3V X7R')]),
]


def main():
    base_fails, _, _ = T.run()
    assert not base_fails, f'baseline must pass, got {len(base_fails)}: {base_fails[:3]}'
    missed = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, muts in M:
            paths = {}
            for k in ('bom', 'v100', 'v200', 'identity'):
                dst = os.path.join(tmp, k + '.csv'); shutil.copy(T.DEFAULT[k], dst); paths[k] = dst
            for target, fn in muts:
                fields, data = rows(paths[target]); write(paths[target], fields, fn(fields, data))
            fails, _, _ = T.run(paths)
            print(f"{'CAUGHT' if fails else 'MISSED'}  {name}  ({len(fails)} failure(s); first: {fails[0][:110] if fails else '-'})")
            if not fails: missed.append(name)
    print(f'\n{len(M)} mutations, {len(M) - len(missed)} caught, {len(missed)} missed; baseline 0 failures')
    sys.exit(1 if missed else 0)


if __name__ == '__main__':
    main()
