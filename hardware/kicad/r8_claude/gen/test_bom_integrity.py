"""BOM integrity regression test, rev 6 (RD-A12-01: AVL duplicate/status/baseline+ECO change control) / rev 5 (RD-A11-01: IR-AVL-01 approved safety-part gate) / rev 4 (RD-A10-01 / IR-BOM-04; rev 3 = IR-BOM-03; rev 2 = IR-BOM-01/02).
Rev 4: the rail used for every rating check is recomputed from the fresh native netlist (BOM RailV must agree); the BOM
Manufacturer must equal the maker in the distributor identity record (aliases only for spelling); Board must be pwr or cpu;
the netlists are the A11 exports (reports/a11/a11_svc_*_net.xml; A11-04 ECO-DEC-1 merged).
Rev 3 adds: the native KiCad 10 netlist is the source of truth for Value, Footprint, Manufacturer, MPN, LCSC and the
variant/DNP state (Variant field + dnp property) of every BOM line in the main BOM and both variant BOMs; active parts are
checked for function and package against gen/active_identity.csv (maker ordering tables, independent of the catalog);
safety-critical parts must not be DNP or lose a variant they are required on (SAFETY_REQUIRED, frozen from A8).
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
               v200=os.path.join(DOC, 'R8_BOM_SVC-200.csv'), netdir=os.path.join(ROOT, 'hardware/kicad/r8_claude/reports/a13'), netprefix='a13',
               # A16: freshest native KiCad 10 netlist per board (same files bom_a8.py reads)
               netfiles={'cpu': os.path.join(ROOT, 'hardware/kicad/r8_claude/reports/a16/a16_svc_cpu_net.xml'),
                         'pwr': os.path.join(ROOT, 'hardware/kicad/r8_claude/reports/a14/a14_svc_pwr_net.xml')},
               identity=os.path.join(HERE, 'lcsc_identity.csv'),
               active=os.path.join(HERE, 'active_identity.csv'), approved=os.path.join(HERE, 'approved_safety_parts.csv'),
               avlbase=os.path.join(HERE, 'approved_safety_parts_baseline.csv'), eco=os.path.join(HERE, 'eco_register.csv'))
# RD-A12-01: SHA-256 of the reviewer-accepted AVL baseline (5d8ce63). Changing the baseline file needs a reviewed edit of this constant.
AVL_BASELINE_SHA256 = '460f2c3c5582f4bf843d6c0de72914208de3c902413787bff9386c68d54e10d8'
ECO_APPROVED_SHA256 = 'c07c863bbd36258fba60ee044738265fc3daebd6837cd2f7ba16e915a0c1589e'   # RD-A12-01: hash of the Approved ECO set; a new approval needs a reviewed edit (A13: + ECO-PKG-1, reviewer RD-A12)
AVL_STATUS_OK = ('Approved for EVT design', 'Approved candidate', 'OPEN')
# IR-BOM-02: FIT references that are knowingly unresolved, with the reason. Any other unresolved FIT ref fails;
# a listed ref that becomes resolved also fails until this list is updated (forces a review of the change).
OPEN_REFS = {
    **{('cpu', f'R{n}'): 'RS-485 TERM/BIAS network, ECO-9R / V-7' for n in range(14, 26)},
    ('pwr', 'C9'): 'C9/C7 focused power review (TPS7B86 COUT)',
    **{('pwr', r): 'V-7 series protection TBD' for r in ('F3', 'F4', 'F6', 'F7')},
}
EXPECT_OPEN = {'SVC-100': 11, 'SVC-200': 17}
# RD-A9-01: safety-critical parts and the variants they are required on (frozen from the A8 netlist; a change here
# needs a focused review). Basis: active_identity.csv SafetyCritical=Y, plus every pwr fuse/PTC.
_S_BOTH = ('pwr:D1 pwr:D4 pwr:D27 pwr:D28 pwr:D29 pwr:D30 pwr:D31 pwr:F1 pwr:F2 pwr:F3 pwr:F4 pwr:F5 pwr:Q1 pwr:Q2 pwr:Q3 '
           'pwr:Q4 pwr:Q5 pwr:Q6 pwr:U1 pwr:U2 pwr:U3 pwr:U4 pwr:U5 pwr:U6 pwr:U7 pwr:U8 pwr:U9 pwr:U10 pwr:U11 pwr:U12 pwr:U13 '
           'pwr:U14 pwr:U15 pwr:U16 pwr:U17 pwr:U18 pwr:U19 pwr:U20 pwr:U21 pwr:U22 pwr:U23 pwr:U27 pwr:U28 pwr:U29 pwr:U30 '
           'pwr:U31 pwr:U32 pwr:U34 pwr:U35 pwr:U36 pwr:U37 pwr:U38 pwr:U39 pwr:U40 pwr:U41 pwr:U48 cpu:U4 cpu:U5')
_S_200 = 'pwr:D33 pwr:D34 pwr:D36 pwr:F6 pwr:F7 pwr:F8 pwr:F9 pwr:Q7 pwr:Q8 pwr:U24 pwr:U25 pwr:U26 pwr:U33 pwr:U42 pwr:U43 pwr:U44 pwr:U45 cpu:U6'
SAFETY_REQUIRED = {**{tuple(x.split(':')): ('FIT', 'FIT') for x in _S_BOTH.split()},
                   **{tuple(x.split(':')): ('DNP', 'FIT') for x in _S_200.split()}}
FUNC_REFS = ('D', 'Q', 'U', 'L', 'Y')
BOARDS = ('pwr', 'cpu')
# maker-name spelling aliases only (same company); anything else must match the identity record exactly (IR-BOM-04)
MFR_ALIAS = {'cixi kefa elec': 'cixi kefa', 'espressif systems': 'espressif', 'nxp semicon': 'nxp', 'global connector technology': 'gct',
             'diodes inc.': 'diodes', 'diodes incorporated': 'diodes'}
norm_mfr = lambda m: MFR_ALIAS.get(m.strip().lower(), m.strip().lower())
UNKNOWN_MFR = ('', '(not given in db)')   # refs whose function/package is checked against active_identity.csv
UNRESOLVED = ('UNASSIGNED', 'TBD')


def unresolved(mpn):
    return (not mpn) or mpn.startswith(UNRESOLVED)


def load(paths):
    rd = lambda p: list(csv.DictReader(open(p)))
    ident = {}
    for r in rd(paths['identity']):
        ident.setdefault(r['LCSC'], []).append(r)
    net, ncomp = {}, {}
    for b in ('pwr', 'cpu'):
        nf = paths.get('netfiles', {}).get(b) or os.path.join(paths['netdir'], f"{paths['netprefix']}_svc_{b}_net.xml")
        root = ET.parse(nf).getroot()
        pinnets = {}
        for n in root.iter('net'):
            for nd in n.iter('node'): pinnets.setdefault(nd.get('ref'), []).append(n.get('name'))
        # parts only: test points carry no BOM line (bom_a8.py skips TestPoint footprints) - excluded explicitly here
        comps = [c for c in root.iter('comp') if not (c.findtext('footprint') or '').split(':')[-1].startswith('TestPoint')]
        net[b] = [c.get('ref') for c in comps]
        for c in comps:
            F = {f.get('name'): (f.text or '') for f in c.iter('field')}
            P = {p.get('name'): p.get('value') for p in c.iter('property')}
            ncomp[(b, c.get('ref'))] = dict(Value=c.findtext('value') or '', Footprint=(c.findtext('footprint') or '').split(':')[-1],
                                            MPN=F.get('MPN', ''), LCSC=F.get('LCSC', ''), Manufacturer=F.get('Manufacturer', ''),
                                            Variant=F.get('Variant', ''), dnp='dnp' in P, rail=pm.rail_of(pinnets.get(c.get('ref'), [])))
    active = {r['MPN']: r for r in rd(paths['active'])}
    return rd(paths['bom']), rd(paths['v100']), rd(paths['v200']), ident, net, ncomp, active


def netlist_fit(nc):
    """(SVC-100, SVC-200) fit state derived from the native netlist only."""
    if nc['dnp']: return ('DNP', 'DNP')
    v = nc['Variant']
    if v.startswith('SVC-200 only'): return ('DNP', 'FIT')
    if v.startswith('SVC-100 only'): return ('FIT', 'DNP')
    if v: return ('?', '?')
    return ('FIT', 'FIT')


_norm = lambda x: __import__('re').sub(r'[^A-Z0-9]', '', x.upper()).removeprefix('SN')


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
    bom, v100, v200, ident, net, ncomp, active = load(paths)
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
    # --- RD-A11-01 / IR-AVL-01: safety-critical parts must match the approved list (maker + MPN + LCSC); a change needs an ECO
    arows = list(csv.DictReader(open(paths['approved']))); appr = {}
    for r in arows:   # RD-A12-01: duplicate approval records and invalid status
        k = (r['Board'], r['Ref'])
        if k in appr: fail(f'IR-AVL-01: duplicate approved-parts record {k}')
        appr[k] = r
        if not r['Status'].startswith(AVL_STATUS_OK): fail(f'IR-AVL-01: {k} invalid status "{r["Status"][:40]}"')
    import hashlib
    if hashlib.sha256(open(paths['avlbase'], 'rb').read()).hexdigest() != AVL_BASELINE_SHA256:
        fail('IR-AVL-01: approved-parts BASELINE file changed without updating the reviewed hash constant')
    base = {(r['Board'], r['Ref']): r for r in csv.DictReader(open(paths['avlbase']))}
    eco = {r['ECO']: r for r in csv.DictReader(open(paths['eco']))}
    if hashlib.sha256('\n'.join(sorted(f"{e}|{r['Status']}" for e, r in eco.items() if r['Status'] == 'Approved')).encode()).hexdigest() != ECO_APPROVED_SHA256:
        fail('IR-AVL-01: ECO register Approved set changed without updating the reviewed hash constant')
    for k in sorted(set(base) | set(appr)):   # RD-A12-01: unauthorized AVL change
        a, b = appr.get(k), base.get(k)
        if a is None: fail(f'IR-AVL-01: approved record {k} removed from the AVL'); continue
        if b is not None and all(a[c] == b[c] for c in ('MPN', 'Manufacturer', 'LCSC', 'Status')): continue
        e = (a.get('ECO') or '').strip()
        if not e: fail(f'IR-AVL-01: AVL record {k} differs from the accepted baseline without an ECO reference')
        elif e not in eco: fail(f'IR-AVL-01: AVL record {k} cites unknown ECO "{e}"')
        elif eco[e]['Status'] != 'Approved': fail(f'IR-AVL-01: AVL record {k} cites ECO {e} with status {eco[e]["Status"]} (not Approved)')
    for k in SAFETY_REQUIRED:
        if k not in appr: fail(f'IR-AVL-01: safety ref {k} has no approved-parts record')
    for name, rows in (('main', bom), ('SVC-100', v100), ('SVC-200', v200)):
        for r in rows:
            a = appr.get(key(r))
            if not a: continue
            if name != 'main' and r['Fit'] != 'FIT': continue
            for c in ('MPN', 'Manufacturer', 'LCSC'):
                if r[c] != a[c]: fail(f'IR-AVL-01: {name} {key(r)} {c} "{r[c]}" != approved "{a[c]}" (change needs an approved ECO)')
            if a['Status'].startswith('OPEN'): opens.append(f'IR-AVL-01: {key(r)} {a["MPN"]} {a["Status"]}')
    # --- RD-A10-01 / IR-BOM-04: board names, rail from the netlist, manufacturer vs identity record
    for name, rows in (('main', bom), ('SVC-100', v100), ('SVC-200', v200)):
        for r in rows:
            if r['Board'] not in BOARDS: fail(f'{name}: unknown board "{r["Board"]}" for ref {r["Ref"]}')
    for r in bom:
        nc = ncomp.get(key(r))
        if not nc: continue
        bv = float(r['RailV']) if r.get('RailV') not in ('', None) else None
        if bv != nc['rail']: fail(f'main: {key(r)} RailV {bv} != netlist rail {nc["rail"]}')
    for name, rows in (('main', bom), ('SVC-100', v100), ('SVC-200', v200)):
        for r in rows:
            rec = (ident.get(r['LCSC']) or [None])[0]
            if not rec or unresolved(r['MPN']): continue
            im = rec['Manufacturer']
            if im.strip().lower() in UNKNOWN_MFR: opens.append(f'{name}: {key(r)} LCSC {r["LCSC"]} maker not in the listing record'); continue
            if norm_mfr(r['Manufacturer']) != norm_mfr(im): fail(f'{name}: {key(r)} Manufacturer "{r["Manufacturer"]}" != identity record "{im}" ({r["LCSC"]})')
    # --- RD-A9-01: native netlist is the source of truth for fields and variant/DNP state
    for name, rows in (('main', bom), ('SVC-100', v100), ('SVC-200', v200)):
        for r in rows:
            nc = ncomp.get(key(r))
            if not nc: continue
            for c in ('Value', 'Footprint', 'MPN', 'LCSC', 'Manufacturer'):
                if r[c] != nc[c]: fail(f'{name}: {key(r)} {c} "{r[c]}" != netlist "{nc[c]}"')
            nf = netlist_fit(nc)
            if '?' in nf: fail(f'netlist: {key(r)} unknown Variant "{nc["Variant"]}"')
            if name == 'main':
                if (r['SVC-100'], r['SVC-200']) != nf: fail(f'main: {key(r)} fit {(r["SVC-100"], r["SVC-200"])} != netlist {nf}')
            elif r['Fit'] != nf[0 if name == 'SVC-100' else 1]:
                fail(f'{name}: {key(r)} Fit {r["Fit"]} != netlist {nf}')
    # --- RD-A9-01: safety-critical parts must stay fitted where required (netlist and BOMs)
    for k, req in SAFETY_REQUIRED.items():
        nc = ncomp.get(k)
        if not nc: fail(f'safety: {k} missing from netlist'); continue
        nf = netlist_fit(nc)
        for i, var in enumerate(('SVC-100', 'SVC-200')):
            if req[i] == 'FIT' and nf[i] != 'FIT': fail(f'safety: {k} is safety-critical and must be FIT on {var}, netlist gives {nf[i]}')
        m = main.get(k)
        if m:
            for i, var in enumerate(('SVC-100', 'SVC-200')):
                if req[i] == 'FIT' and m[var] != 'FIT': fail(f'safety: {k} must be FIT on {var}, main BOM gives {m[var]}')
    # --- RD-A9-01: active parts - function and package vs the maker ordering tables (active_identity.csv)
    for (b, ref), nc in ncomp.items():
        if not ref.startswith(FUNC_REFS) or unresolved(nc['MPN']): continue
        a = active.get(nc['MPN'].split(' (')[0])
        if not a: fail(f'active: {b}:{ref} MPN {nc["MPN"]} has no active_identity record'); continue
        tok = nc['Value'].split(' (')[0].split()[0] if nc['Value'].split() else ''
        if not _norm(tok).startswith(_norm(a['Stem'])):
            fail(f'active: {b}:{ref} function - value "{tok}" is not {a["Stem"]} ({a["Function"]}) per MPN {nc["MPN"]}')
        if a['FootprintMatch'] not in nc['Footprint']:
            fail(f'active: {b}:{ref} package - {nc["MPN"]} is {a["PkgCode"]}, footprint {nc["Footprint"]}')
        if a['SafetyCritical'] == 'Y' and (b, ref) not in SAFETY_REQUIRED:
            fail(f'safety: {b}:{ref} {nc["MPN"]} is safety-critical but not in SAFETY_REQUIRED (review the list)')
    # --- variant parity with the main BOM
    for name, rows in (('SVC-100', v100), ('SVC-200', v200)):
        for r in rows:
            m = main.get(key(r))
            if not m: continue
            if r['Fit'] != m[name]: fail(f'{name}: {key(r)} Fit {r["Fit"]} != main BOM {m[name]}')
            for c in ('MPN', 'LCSC', 'Value', 'Footprint'):
                if r[c] != m[c]: fail(f'{name}: {key(r)} {c} "{r[c]}" != main BOM "{m[c]}"')
    # --- every line meets its requirement (main: all lines; variants: FIT lines, own columns)
    rail = {k: v['rail'] for k, v in ncomp.items()}   # IR-BOM-04: from the fresh netlist, not from the BOM CSV
    for r in bom:
        check_line(r, rail.get(key(r)), ident, f'main {key(r)}', fail, opens)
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
    return fails, opens, dict(safety=len(SAFETY_REQUIRED), actives=sum(1 for k in ncomp if k[1].startswith(FUNC_REFS)), main=len(bom), v100=len(v100), v200=len(v200), open100=counts.get('SVC-100'), open200=counts.get('SVC-200'))


if __name__ == '__main__':
    fails, opens, st = run()
    print(f"BOM integrity rev 5: main {st['main']} lines, SVC-100 {st['v100']}, SVC-200 {st['v200']}; "
          f"unresolved FIT refs SVC-100 {st['open100']} / SVC-200 {st['open200']}; {len(set(opens))} OPEN notes; {len(fails)} failure(s)")
    import hashlib   # IR-BOM-05: record which netlists were checked
    for b, f in sorted(DEFAULT['netfiles'].items()):
        print(f"netlist {b}: {os.path.relpath(f, ROOT)} sha256 {hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]}")
    for o in sorted(set(opens)): print('OPEN', o)
    for f in fails: print('FAIL', f)
    sys.exit(1 if fails else 0)
