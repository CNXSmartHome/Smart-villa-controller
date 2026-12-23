"""Negative mutation tests for test_bom_integrity.py (IR-BOM-01 + RD-A9-01 / IR-BOM-03). Each mutation is applied to a temporary copy of the
main BOM, one of the two variant BOMs, or the identity table; the integrity test MUST report >= 1 failure for every
mutation and 0 for the unmodified baseline. Run: python3 test_bom_mutations.py (exit 0 = every mutation caught)."""
import csv, os, shutil, sys, tempfile, xml.etree.ElementTree as ET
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


def net_edit(board, ref, value=None, footprint=None, **fields):
    """Edit the native netlist copy: value/footprint and named fields (MPN, LCSC, Manufacturer, Variant, dnp=True)."""
    def f(path):
        tree = ET.parse(path); c = next(c for c in tree.getroot().iter('comp') if c.get('ref') == ref)
        if value is not None: c.find('value').text = value
        if footprint is not None: c.find('footprint').text = footprint
        for k, v in fields.items():
            if k == 'dnp':
                c.append(ET.Element('property', name='dnp')); continue
            fl = c.find('fields'); x = next((e for e in fl if e.get('name') == k), None)
            if x is None: x = ET.SubElement(fl, 'field', name=k)
            x.text = v
        tree.write(path)
    return ('net_' + board, f)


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
    # --- RD-A9-01 / IR-BOM-03: the four Independent Reviewer cases (review of 2217b3e), applied to all three BOMs
    ('IR-BOM-03 reviewer 1: C10 10uF -> 2.2uF C28234 with MPN + LCSC + Value in all three BOMs',
     [edit(t, 'pwr', 'C10', Value='2.2uF 16V X7R', MPN='CL21B225KOFNNNE', LCSC='C28234') for t in ('bom', 'v100', 'v200')]),
    ('IR-BOM-03 reviewer 2: rail safety switch Q5 set DNP on both variants (all three BOMs)',
     [edit('bom', 'pwr', 'Q5', **{'SVC-100': 'DNP', 'SVC-200': 'DNP'}), edit('v100', 'pwr', 'Q5', Fit='DNP'), edit('v200', 'pwr', 'Q5', Fit='DNP')]),
    ('IR-BOM-03 reviewer 3: LCSC code of C10 deleted (all three BOMs)',
     [edit(t, 'pwr', 'C10', LCSC='') for t in ('bom', 'v100', 'v200')]),
    ('IR-BOM-03 reviewer 4: ESP32 U1 MPN/LCSC replaced by TPS26600PWPR / C544399 (all three BOMs)',
     [edit(t, 'cpu', 'U1', MPN='TPS26600PWPR', LCSC='C544399', Manufacturer='Texas Instruments') for t in ('bom', 'v100', 'v200')]),
    # --- RD-A10-01 / IR-BOM-04: the three Independent Reviewer cases (review of 1728d87)
    ('IR-BOM-04 reviewer 1: RailV of pwr R26 changed from 30 V to 0 V in the main BOM',
     [edit('bom', 'pwr', 'R26', RailV='0')]),
    ('IR-BOM-04 reviewer 2: Manufacturer in the LCSC identity table changed to another maker (C25804)',
     [edit('identity', None, 'C25804', Manufacturer='YAGEO')]),
    ('IR-BOM-04 reviewer 3: ghost part on a non-existent board added to all three BOMs',
     [(t, (lambda fields, data: data + [dict(data[0], Board='ghost', Ref='R999')])) for t in ('bom', 'v100', 'v200')]),
    ('IR-BOM-04 extra: clone maker - U9 LCSC back to C19829660 (TECH PUBLIC) with TI as Manufacturer, netlist + all BOMs',
     [net_edit('pwr', 'U9', LCSC='C19829660')] + [edit(t, 'pwr', 'U9', LCSC='C19829660') for t in ('bom', 'v100', 'v200')]),
    # --- RD-A11-01 / IR-AVL-01 (reviewer case on 031c134): clone substitution with the TRUE maker everywhere
    ('IR-AVL-01 reviewer: U9 -> C19829660 with Manufacturer TECH PUBLIC in netlist + all BOMs (identity consistent)',
     [net_edit('pwr', 'U9', LCSC='C19829660', Manufacturer='TECH PUBLIC')] +
     [edit(t, 'pwr', 'U9', LCSC='C19829660', Manufacturer='TECH PUBLIC') for t in ('bom', 'v100', 'v200')]),
    ('IR-AVL-01 extra: TPS4H160 U41 replaced by a same-function part with true data in netlist + all BOMs',
     [net_edit('pwr', 'U41', MPN='TPS4H160AQPWPRQ1', LCSC='C000000', Manufacturer='Texas Instruments')] +
     [edit(t, 'pwr', 'U41', MPN='TPS4H160AQPWPRQ1', LCSC='C000000', Manufacturer='Texas Instruments') for t in ('bom', 'v100', 'v200')]),
    # --- RD-A9-01 additional cases (Claude)
    ('IR-BOM-03-1 netlist truth: Manufacturer changed in all three BOMs, netlist unchanged',
     [edit(t, 'pwr', 'C10', Manufacturer='Murata') for t in ('bom', 'v100', 'v200')]),
    ('IR-BOM-03-2 netlist truth: SVC-200-only part D7 marked FIT on SVC-100 in main + SVC-100 BOM',
     [edit('bom', 'pwr', 'D7', **{'SVC-100': 'FIT'}), edit('v100', 'pwr', 'D7', Fit='FIT')]),
    ('IR-BOM-03-3 active function: U9 AND -> SN74LVC1G32DBVR (OR, same SOT-23-5) in netlist + all BOMs',
     [net_edit('pwr', 'U9', MPN='SN74LVC1G32DBVR')] + [edit(t, 'pwr', 'U9', MPN='SN74LVC1G32DBVR') for t in ('bom', 'v100', 'v200')]),
    ('IR-BOM-03-4 safety DNP: TVS D28 SMAJ30CA set dnp in netlist and DNP in all BOMs',
     [net_edit('pwr', 'D28', dnp=True), edit('bom', 'pwr', 'D28', **{'SVC-100': 'DNP', 'SVC-200': 'DNP'}),
      edit('v100', 'pwr', 'D28', Fit='DNP'), edit('v200', 'pwr', 'D28', Fit='DNP')]),
    ('IR-BOM-03-5 active package: U2 LDO footprint changed to SOT-223 in netlist + all BOMs',
     [net_edit('pwr', 'U2', footprint='Package_TO_SOT_SMD:SOT-223-3_TabPin2')] +
     [edit(t, 'pwr', 'U2', Footprint='SOT-223-3_TabPin2') for t in ('bom', 'v100', 'v200')]),
    ('IR-BOM-03-6 safety variant: TPS4H160 U41 made SVC-200-only in netlist + BOMs (lost on SVC-100)',
     [net_edit('pwr', 'U41', Variant='SVC-200 only (DNP on SVC-100)'), edit('bom', 'pwr', 'U41', **{'SVC-100': 'DNP'}),
      edit('v100', 'pwr', 'U41', Fit='DNP')]),
    ('IR-AVL-01 A12: duplicate approved record for U41', [dup('approved', 'pwr', 'U41')]),
    ('IR-AVL-01 A12: invalid status text on U9', [edit('approved', 'pwr', 'U9', Status='ok')]),
    ('IR-AVL-01 A12: U2 AVL + netlist + BOMs changed consistently, no ECO',
     [edit('approved', 'pwr', 'U2', MPN='LT3086EFE#TRPBF', Manufacturer='Analog Devices', LCSC='C670380'),
      net_edit('pwr', 'U2', MPN='LT3086EFE#TRPBF', Manufacturer='Analog Devices', LCSC='C670380')] +
     [edit(t, 'pwr', 'U2', MPN='LT3086EFE#TRPBF', Manufacturer='Analog Devices', LCSC='C670380') for t in ('bom', 'v100', 'v200')]),
    ('IR-AVL-01 A12: same change citing a Proposed ECO',
     [edit('approved', 'pwr', 'U2', MPN='LT3086EFE#TRPBF', Manufacturer='Analog Devices', LCSC='C670380', ECO='ECO-PWR-1'),
      net_edit('pwr', 'U2', MPN='LT3086EFE#TRPBF', Manufacturer='Analog Devices', LCSC='C670380')] +
     [edit(t, 'pwr', 'U2', MPN='LT3086EFE#TRPBF', Manufacturer='Analog Devices', LCSC='C670380') for t in ('bom', 'v100', 'v200')]),
    ('IR-AVL-01 A12: OPEN status upgraded to Approved with a fake ECO', [edit('approved', 'pwr', 'F5', Status='Approved for EVT design', ECO='ECO-FAKE')]),
    ('IR-AVL-01 A12: approved record removed', [drop('approved', 'pwr', 'U41')]),
    ('IR-AVL-01 A12: baseline file tampered to match a change', [edit('avlbase', 'pwr', 'U9', LCSC='C19829660')]),
    ('IR-AVL-01 A12: ECO register self-approves ECO-V7 and F3 is upgraded citing it (AVL only)',
     [('eco', lambda f, d: [dict(r, Status='Approved') if r['ECO'] == 'ECO-V7' else r for r in d]),
      edit('approved', 'pwr', 'F3', Status='Approved for EVT design', ECO='ECO-V7')]),
    # --- IR-BOM-05 (reviewer on f747b8a): netlist-only mutations prove the temporary netlist copies are the files checked
    ('IR-BOM-05 netlist-only: cpu J1 MPN changed in the netlist, BOMs unchanged', [net_edit('cpu', 'J1', MPN='USB4105-GF-A-060')]),
    ('IR-BOM-05 netlist-only: pwr U9 LCSC changed in the netlist, BOMs unchanged', [net_edit('pwr', 'U9', LCSC='C19829660')]),
    ('IR-BOM-05 netlist-only: cpu R13 footprint changed in the netlist, BOMs unchanged', [net_edit('cpu', 'R13', footprint='Resistor_SMD:R_0402_1005Metric')]),
]

# IR-BOM-05: required rejection reason per mutation (substring that must appear in at least one failure). For changes made
# consistently in netlist + BOMs (+ AVL), a plain "!= netlist" mismatch must NOT be the reason: it would mean the
# temporary netlist was not read.
EXPECT = {
    'IR-BOM-04 extra: clone maker': ('change needs an approved ECO', True),
    'IR-AVL-01 reviewer: U9 -> C19829660': ('change needs an approved ECO', True),
    'IR-AVL-01 extra: TPS4H160 U41 replaced': ('change needs an approved ECO', True),
    'IR-BOM-03-3 active function': ('change needs an approved ECO', True),
    'IR-BOM-03-4 safety DNP': ('netlist gives DNP', True),
    'IR-BOM-03-5 active package': ('package', True),
    'IR-BOM-03-6 safety variant': ('netlist gives DNP', True),
    'IR-AVL-01 A12: U2 AVL + netlist + BOMs changed consistently, no ECO': ('without an ECO reference', True),
    'IR-AVL-01 A12: same change citing a Proposed ECO': ('status Proposed', True),
    'IR-BOM-05 netlist-only: cpu J1 MPN': ('MPN "TYPE-C-31-M-12" != netlist "USB4105-GF-A-060"', False),
    'IR-BOM-05 netlist-only: pwr U9 LCSC': ('LCSC "C7666" != netlist "C19829660"', False),
    'IR-BOM-05 netlist-only: cpu R13 footprint': ('Footprint "R_0603_1608Metric" != netlist "R_0402_1005Metric"', False),
}


def main():
    base_fails, _, _ = T.run()
    assert not base_fails, f'baseline must pass, got {len(base_fails)}: {base_fails[:3]}'
    missed = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, muts in M:
            paths = {}
            for k in ('bom', 'v100', 'v200', 'identity', 'active', 'approved', 'avlbase', 'eco'):
                dst = os.path.join(tmp, k + '.csv'); shutil.copy(T.DEFAULT[k], dst); paths[k] = dst
            # IR-BOM-05: copy the SAME netlists the integrity test reads (DEFAULT['netfiles']) and pass the temporary copies
            # explicitly, so a netlist mutation is guaranteed to be the file that is checked.
            nd = os.path.join(tmp, 'net'); os.makedirs(nd, exist_ok=True); paths['netfiles'] = {}
            for b in ('pwr', 'cpu'):
                dst = os.path.join(nd, f'svc_{b}_net.xml'); shutil.copy(T.DEFAULT['netfiles'][b], dst); paths['netfiles'][b] = dst
            for target, fn in muts:
                if target.startswith('net_'):
                    fn(paths['netfiles'][target[4:]]); continue
                fields, data = rows(paths[target]); write(paths[target], fields, fn(fields, data))
            fails, _, _ = T.run(paths)
            ok = bool(fails); why = ''
            exp = next((v for k, v in EXPECT.items() if name.startswith(k)), None)
            if exp and fails:
                need, consistent = exp
                if not any(need in x for x in fails): ok, why = False, f' [expected reason "{need}" not found]'
                elif consistent and any('!= netlist "' in x for x in fails): ok, why = False, ' [rejected by a plain netlist mismatch: temporary netlist not consumed?]'
            print(f"{'CAUGHT' if ok else 'MISSED'}  {name}  ({len(fails)} failure(s); first: {fails[0][:110] if fails else '-'}){why}")
            if not ok: missed.append(name)
    assert len(M) >= 48, 'RD-A12-01 requires >= 48 mutations'
    print(f'\n{len(M)} mutations, {len(M) - len(missed)} caught, {len(missed)} missed; baseline 0 failures')
    sys.exit(1 if missed else 0)


if __name__ == '__main__':
    main()
