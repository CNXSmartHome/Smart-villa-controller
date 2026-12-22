"""BOM integrity regression test, rev 2 (RD-A8-BOM-REVIEW / IR-BOM-01, IR-BOM-02).
Run: python3 test_bom_integrity.py            -> checks the committed BOMs, exit 0 = pass
     python3 test_bom_mutations.py            -> proves every mutation class is caught (main + both variant BOMs)

Sources are kept independent on purpose:
  requirement  = schematic value text + footprint + netlist rail      (R8_SCH_A8_BOM.csv columns Value/Footprint/RailV)
  identity     = gen/lcsc_identity.csv: LCSC -> MPN + attributes, copied from the JLC/LCSC listing (not from the catalog)
  code decode  = gen/mpn_decode.py: attributes the maker encodes in the MPN (not from the catalog or the listing)
A passive BOM line passes only if BOTH the listing record and (where the series is decodable) the MPN decode meet the
requirement, and the LCSC code resolves to the same MPN. passive_match.CAT is checked separately against both.
Checks: capacitance/resistance value, tolerance, package, MLCC voltage (stated, else >= 2x rail, unknown rail 50 V),
dielectric, resistor voltage >= rail, resistor power >= stated, LCSC<->MPN identity, duplicate refs, missing/extra refs vs
the KiCad netlists, FIT/DNP + MPN/LCSC/value parity between the main BOM and both variant BOMs, unresolved-FIT allowlist.
A pass is data consistency only - not a component qualification or a safety approval."""
import csv, os, sys, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import partdb, passive_match as pm, mpn_decode
ROOT = os.path.abspath(os.path.join(HERE, '../../../..'))
DOC = os.path.join(ROOT, 'docs/svc100_din_r8')
DEFAULT = dict(bom=os.path.join(DOC, 'R8_SCH_A8_BOM.csv'), v100=os.path.join(DOC, 'R8_BOM_SVC-100.csv'),
               v200=os.path.join(DOC, 'R8_BOM_SVC-200.csv'), netdir=os.path.join(ROOT, 'hardware/kicad/r8_claude/reports/a8'),
               identity=os.path.join(HERE, 'lcsc_identity.csv'))
# IR-BOM-02: FIT references that are knowingly unresolved, with the reason. Any other unresolved FIT ref fails;
# a listed ref that becomes resolved also fails until this list is updated (forces a review of the change).
OPEN_REFS = {
    **{('cpu', f'R{n}'): 'RS-485 TERM/BIAS network, ECO-9R / V-7' for n in range(14, 26)},
    ('pwr', 'C9'): 'C9/C7 focused power review (TPS7B86 COUT)',
    **{('pwr', r): 'V-7 series protection TBD' for r in ('F3', 'F4', 'F6', 'F7')},
}
EXPECT_OPEN = {'SVC-100': 11, 'SVC-200': 17}
UNRESOLVED = ('UNASSIGNED', 'TBD')


def unresolved(mpn):
    return (not mpn) or mpn.startswith(UNRESOLVED)


def load(paths):
    rd = lambda p: list(csv.DictReader(open(p)))
    ident = {}
    for r in rd(paths['identity']):
        ident.setdefault(r['LCSC'], []).append(r)
    net = {}
    for b in ('pwr', 'cpu'):
        root = ET.parse(os.path.join(paths['netdir'], f'a8_svc_{b}_net.xml')).getroot()
        # parts only: test points carry no BOM line (bom_a8.py skips TestPoint footprints) - excluded explicitly here
        net[b] = [c.get('ref') for c in root.iter('comp') if not (c.findtext('footprint') or '').split(':')[-1].startswith('TestPoint')]
    return rd(paths['bom']), rd(paths['v100']), rd(paths['v200']), ident, net


def meets(req_kind, val, fp, attrs, rail, label, fail):
    """attrs: dict(value, pkg, tol, volt?, diel?, power?) from the listing record or the MPN decode."""
    pk = pm.PKG.search(fp); ce = pm.CPEL.search(fp)
    pkg = pk.group(1) if pk else (ce.group(1) if ce else None)
    if attrs.get('pkg') and pkg and attrs['pkg'] != pkg:
        fail(f'{label}: package {attrs["pkg"]} != footprint {pkg}')
    if req_kind == 'R':
        q = pm.parse_r(val)
        if not q: return fail(f'{label}: resistor value "{val}" not parseable')
        if abs(attrs['value'] - q['val']) > 1e-6 * max(1.0, q['val']): fail(f'{label}: resistance {attrs["value"]:g} != {q["val"]:g}')
        if attrs['tol'] > q['tol']: fail(f'{label}: tolerance {attrs["tol"]}% > required {q["tol"]}%')
        if q['power'] and attrs.get('power') is not None and attrs['power'] < q['power']: fail(f'{label}: power {attrs["power"]} W < {q["power"]} W')
        if rail and attrs.get('volt') is not None and attrs['volt'] < rail: fail(f'{label}: resistor rating {attrs["volt"]} V < rail {rail} V')
    else:
        q = pm.parse_c(val)
        if not q: return fail(f'{label}: capacitor value "{val}" not parseable')
        if abs(attrs['value'] - q['val']) > q['val'] * 1e-6: fail(f'{label}: capacitance {attrs["value"]:g} F != {q["val"]:g} F')
        if q['tol'] is not None and attrs['tol'] > q['tol']: fail(f'{label}: tolerance {attrs["tol"]}% > required {q["tol"]}%')
        need = q['volt'] if q['volt'] is not None else pm.required_v_from_rail(rail)
        if attrs.get('volt') is not None and attrs['volt'] < need: fail(f'{label}: {attrs["volt"]} V < required {need:g} V')
        d = attrs.get('diel')
        if d:
            if q['poly'] and d != 'POLY': fail(f'{label}: polymer required, got {d}')
            elif q['diel'] and d != q['diel']: fail(f'{label}: dielectric {d} != {q["diel"]}')
            elif not q['diel'] and not q['poly'] and d not in ('X7R', 'X7S', 'C0G', 'ALU'): fail(f'{label}: unstated dielectric resolved to {d}')


def listing_attrs(r):
    f = lambda k: float(r[k]) if r[k] not in ('', None) else None
    return dict(value=f('Value'), pkg=r['Package'] or None, tol=f('TolPct'), volt=f('VoltV'), diel=r['Dielectric'] or None, power=f('PowerW'))


def check_line(row, rail, ident, label, fail, opens):
    mpn, lcsc, fp, val = row['MPN'], row['LCSC'], row['Footprint'], row['Value']
    if unresolved(mpn) or mpn.startswith('DNP'):
        return
    if not lcsc:
        opens.append(f'{label}: {mpn} has no LCSC code'); return
    recs = ident.get(lcsc)
    if not recs:
        return fail(f'{label}: LCSC {lcsc} has no identity record (lcsc_identity.csv)')
    rec = recs[0]
    if rec['MPN'] != mpn.split(' (')[0]:
        fail(f'{label}: LCSC {lcsc} is {rec["MPN"]} per listing, BOM says {mpn}')
    if not fp.startswith(('R_', 'C_', 'CP_Elec')):
        return
    kind = 'R' if fp.startswith('R_') else 'C'
    if not rec['Kind']:
        return fail(f'{label}: passive {lcsc} has no listing attributes')
    meets(kind, val, fp, listing_attrs(rec), rail, f'{label} [listing {lcsc}]', fail)
    dec = mpn_decode.decode(mpn)
    if dec:
        meets(kind, val, fp, dec, rail, f'{label} [MPN decode {mpn}]', fail)
    else:
        opens.append(f'{label}: {mpn} not decodable - identity rests on the listing record only')


def run(paths=None):
    paths = {**DEFAULT, **(paths or {})}
    fails, opens = [], []
    fail = fails.append
    bom, v100, v200, ident, net = load(paths)
    key = lambda r: (r['Board'], r['Ref'])
    # --- refs: duplicates, missing/extra vs the KiCad 10 netlists
    for name, rows in (('main', bom), ('SVC-100', v100), ('SVC-200', v200)):
        seen = set()
        for r in rows:
            if key(r) in seen: fail(f'{name}: duplicate reference {key(r)}')
            seen.add(key(r))
        for b in ('pwr', 'cpu'):
            nb = set(net[b]); rb = {ref for (bb, ref) in seen if bb == b}
            for x in sorted(nb - rb): fail(f'{name}: netlist ref {b}:{x} missing from BOM')
            for x in sorted(rb - nb): fail(f'{name}: BOM ref {b}:{x} not in netlist')
    main = {key(r): r for r in bom}
    # --- variant parity with the main BOM
    for name, rows in (('SVC-100', v100), ('SVC-200', v200)):
        for r in rows:
            m = main.get(key(r))
            if not m: continue
            if r['Fit'] != m[name]: fail(f'{name}: {key(r)} Fit {r["Fit"]} != main BOM {m[name]}')
            for c in ('MPN', 'LCSC', 'Value', 'Footprint'):
                if r[c] != m[c]: fail(f'{name}: {key(r)} {c} "{r[c]}" != main BOM "{m[c]}"')
    # --- every line meets its requirement (main: all lines; variants: FIT lines, own columns)
    rail = {key(r): (float(r['RailV']) if r.get('RailV') else None) for r in bom}
    for r in bom:
        check_line(r, rail[key(r)], ident, f'main {key(r)}', fail, opens)
    counts = {}
    for name, rows in (('SVC-100', v100), ('SVC-200', v200)):
        un = []
        for r in rows:
            if r['Fit'] != 'FIT': continue
            check_line(r, rail.get(key(r)), ident, f'{name} {key(r)}', fail, opens)
            if unresolved(r['MPN']): un.append(key(r))
        counts[name] = len(un)
        for k in un:
            if k not in OPEN_REFS: fail(f'{name}: unresolved FIT ref {k} is not on the OPEN_REFS allowlist')
        for k in OPEN_REFS:
            if any(key(r) == k and r['Fit'] == 'FIT' for r in rows) and k not in un:
                fail(f'{name}: {k} is on OPEN_REFS but now resolved - review and update the allowlist')
        if len(un) != EXPECT_OPEN[name]: fail(f'{name}: {len(un)} unresolved FIT refs, expected {EXPECT_OPEN[name]}')
    # --- catalog vs listing vs decode
    for row in pm.CAT:
        k, val, pkg, tol, volt, diel, pw, mpn, mfr, lcsc, price, src, ver, ev = row
        if not lcsc or not ver: continue
        recs = ident.get(lcsc)
        if not recs: fail(f'catalog {mpn} ({lcsc}): no identity record'); continue
        rec = recs[0]; la = listing_attrs(rec)
        if rec['MPN'] != mpn: fail(f'catalog {lcsc}: MPN {mpn} != listing {rec["MPN"]}')
        for a, b, n in ((val, la['value'], 'value'), (tol, la['tol'], 'tol'), (volt, la['volt'], 'volt')):
            if b is not None and abs(a - b) > 1e-9 * max(1, abs(a)): fail(f'catalog {lcsc}: {n} {a} != listing {b}')
        if pkg != la['pkg']: fail(f'catalog {lcsc}: package {pkg} != listing {la["pkg"]}')
        if diel and la['diel'] and diel != la['diel']: fail(f'catalog {lcsc}: dielectric {diel} != listing {la["diel"]}')
        dec = mpn_decode.decode(mpn)
        if dec and (abs(dec['value'] - val) > 1e-9 * max(1, val) or dec['pkg'] != pkg or dec['tol'] != tol):
            fail(f'catalog {lcsc}: MPN decode {dec} disagrees with catalog')
    # --- matcher unit cases (known-bad history)
    mp = lambda v, fp, rail=None: (partdb.lookup(v, fp, rail) or {}).get('MPN')
    unit = [
        (mp('10k 0.1%', 'R_0603_1608Metric') != '0603WAF1002T5E', '10k 0.1% must not resolve to a 1 % part'),
        (mp('4.7k 0805', 'R_0805_2012Metric') == '0805W8F4701T5E', '4.7k 0805 must be an 0805 part'),
        (mp('10uF 16V X7R', 'C_0805_2012Metric') not in (None, 'CL21A106KAYNNNE'), '10uF X7R must not be X5R'),
        (mp('10uF', 'C_0805_2012Metric') is None, 'unstated voltage + unknown rail must stay UNASSIGNED'),
        (mp('100nF 100V', 'C_0603_1608Metric') is None, 'voltage above catalog must stay UNASSIGNED'),
        (mp('1nF X7R', 'C_0603_1608Metric') is None, 'C0G part must not fill an X7R requirement'),
        (mp('13k 0.1%', 'R_0603_1608Metric') is None, '1 % part must not fill 0.1 %'),
        (mp('560R 0805', 'R_0805_2012Metric') is None, 'RS-485 bias stays blocked'),
        (mp('220uF 6.3V polymer', 'CP_Elec_6.3x7.7') is None, 'C9 stays unassigned'),
        (not partdb._pkg_ok('74LVC1G02GW,125', 'SOT-23-5') and not partdb._pkg_ok('SN74LVC2G14DCKR', 'SOT-23-6'), 'package-code rule'),
    ]
    for ok, msg in unit:
        if not ok: fail('unit: ' + msg)
    return fails, opens, dict(main=len(bom), v100=len(v100), v200=len(v200), open100=counts.get('SVC-100'), open200=counts.get('SVC-200'))


if __name__ == '__main__':
    fails, opens, st = run()
    print(f"BOM integrity rev 2: main {st['main']} lines, SVC-100 {st['v100']}, SVC-200 {st['v200']}; "
          f"unresolved FIT refs SVC-100 {st['open100']} / SVC-200 {st['open200']}; {len(set(opens))} OPEN notes; {len(fails)} failure(s)")
    for o in sorted(set(opens)): print('OPEN', o)
    for f in fails: print('FAIL', f)
    sys.exit(1 if fails else 0)
