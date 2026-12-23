"""A15 variant manifest regression test (ECO-VAR-1, reviewer item 6) + mutation proof.
Checks the committed docs/svc100_din_r8/a15/variants/ files against independent rules:
  V1 core safety: every SAFETY_REQUIRED part (frozen in test_bom_integrity.py, A9) keeps its required FIT state on SVC-100 and
     SVC-200, and on SVC-100-LITE it is FIT unless it belongs to an interface group that Lite drops as a whole (V3)
  V2 MUST_FIT_ALL parts (U47, R140, DE pull-downs, RX pull-ups, B2B, J1, ESP32) are FIT on every variant
  V3 interface groups (RB, FA, AUX2) are all-FIT or all-DNP per variant; a protection part is never DNP while its terminal or
     transceiver is FIT; SVC-100 / SVC-200 keep every group FIT
  V4 MODEL_ID: exactly one strap per bit fitted and the code equals the variant code (10 / 01 / 00); '11' never produced
  V5 variant mismatch: Lite = SVC-100 except the declared Lite set and the ID1 strap swap; no SVC-200-only part FIT on Lite
  V6 ECO-VAR-1 parts present on every variant with identical MPN/LCSC; candidate schematic carries them on the intended nets
  V7 per-variant BOM/CPL files agree with the manifest (same FIT set, no DNP in BOM, every FIT part has a CPL row)
  V8 the Lite DNP set is exactly GROUPS (no undeclared DNP), and every Lite-DNP net leaves no FIT input floating
     (RB_RX / FA_RX held by R30/R31; RB_PWR_FLT held by R140)
Run: python3 gen/test_variant_manifest.py [--mutations]   exit 0 = pass. A pass is data consistency only, not a safety approval."""
import csv, os, sys, json, copy, xml.etree.ElementTree as ET
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import a15_variants as V
from test_bom_integrity import SAFETY_REQUIRED
B = V.B; OUT = V.OUT
NET = {'pwr': os.path.join(B, 'reports/a14/a14_svc_pwr_net.xml'), 'cpu': os.path.join(B, 'reports/a13/a13_svc_cpu_net.xml')}
# ESP32 UART TX pins whose transceiver is DNP: the pin is a firmware-driven output with no other node on the net (same situation
# as FB_TX on SVC-100 Standard today). Not a floating input of another device; firmware requirement FW-VAR-02.
MCU_OUTPUT_STUBS = {('cpu', 'RB_TX'): 'FW-VAR-02: UART not started, GPIO output LOW', ('cpu', 'FA_TX'): 'FW-VAR-02: UART not started, GPIO output LOW',
                    ('cpu', 'FB_TX'): 'FW-VAR-02 (already the case on SVC-100 Standard: U6 DNP)'}
INFO = []
CAND = os.path.join(B, 'candidates/a15_var1/svc_cpu_var1.kicad_sch.intended.json')


def nets():
    d = {}
    for b, p in NET.items():
        for n in ET.parse(p).getroot().iter('net'):
            d[(b, n.get('name').lstrip('/'))] = [(nd.get('ref'), nd.get('pin'), nd.get('pintype')) for nd in n.iter('node')]
    return d


def check(rows, files=None):
    E = []
    m = {(r['Board'], r['Ref']): r for r in rows}
    group_members = {k: g for g, d in V.GROUPS.items() for k in d['terminal'] + d['parts']}
    # V1
    for k, (r100, r200) in SAFETY_REQUIRED.items():
        if k not in m: E.append(f'V1 {k} missing'); continue
        if r100 == 'FIT' and m[k]['SVC-100'] != 'FIT': E.append(f'V1 {k} must be FIT on SVC-100')
        if r200 == 'FIT' and m[k]['SVC-200'] != 'FIT': E.append(f'V1 {k} must be FIT on SVC-200')
        if r100 == 'FIT' and m[k]['SVC-100-LITE'] != 'FIT' and k not in group_members:
            E.append(f'V1 {k} safety-critical DNP on SVC-100-LITE outside a dropped interface group')
    # V2
    for k in V.MUST_FIT_ALL:
        for v in V.VARIANTS:
            if m.get(k, {}).get(v) != 'FIT': E.append(f'V2 {k} must be FIT on {v}')
    # V3
    for g, d in V.GROUPS.items():
        mem = d['terminal'] + d['parts']
        for v in V.VARIANTS:
            st = {m[k][v] for k in mem if k in m}
            if len(st) > 1: E.append(f'V3 group {g} mixed FIT/DNP on {v}: ' + ', '.join(f'{k[1]}={m[k][v]}' for k in mem))
            if v != 'SVC-100-LITE' and st != {'FIT'}: E.append(f'V3 group {g} must be FIT on {v}')
            if any(m[k][v] == 'FIT' for k in d['terminal']) and any(m[k][v] == 'DNP' for k in d['parts']):
                E.append(f'V3 {g} on {v}: protection/transceiver DNP while terminal FIT')
    # V4
    for v in V.VARIANTS:
        bits = {}
        for k, (bit, val) in V.MODEL_STRAPS.items():
            if m[k][v] == 'FIT': bits.setdefault(bit, []).append(val)
        if any(len(bits.get(b, [])) != 1 for b in ('ID0', 'ID1')): E.append(f'V4 {v}: straps {bits} (need exactly one per bit)'); continue
        code = bits['ID1'][0] + bits['ID0'][0]
        if code != V.MODEL_CODE[v]: E.append(f'V4 {v}: MODEL_ID1:0 = {code}, expected {V.MODEL_CODE[v]}')
        if code == '11': E.append(f'V4 {v}: invalid code 11')
    if len(set(V.MODEL_CODE.values())) != 3: E.append('V4 MODEL codes not unique')
    # V5
    allowed = V.LITE_DNP | set(V.MODEL_STRAPS)
    for k, r in m.items():
        if r['SVC-100-LITE'] != r['SVC-100'] and k not in allowed: E.append(f'V5 {k} Lite differs from SVC-100 without declaration')
        if r['SVC-100'] == 'DNP' and r['SVC-200'] == 'FIT' and r['SVC-100-LITE'] == 'FIT' and k not in V.MODEL_STRAPS:
            E.append(f'V5 {k} SVC-200-only part FIT on Lite')
    # V6
    ins = json.load(open(CAND))
    for k, desc in V.ECO_PARTS.items():
        r = m.get(k)
        if not r: E.append(f'V6 {k} missing'); continue
        if r['MPN'] != V.ECO_LINE['MPN'] or r['LCSC'] != V.ECO_LINE['LCSC']: E.append(f'V6 {k} MPN/LCSC changed')
        a, b = desc.split(' -> ')
        if ins.get(f'{k[1]}:1') != a or ins.get(f'{k[1]}:2') != b: E.append(f'V6 {k} candidate nets {ins.get(k[1]+":1")}/{ins.get(k[1]+":2")} != {desc}')
    # V7
    if files:
        for v in V.VARIANTS:
            bom = {(r['Board'], r['Ref']) for r in csv.DictReader(open(os.path.join(files, f'BOM_{v}.csv')))}
            fit = {k for k, r in m.items() if r[v] == 'FIT'}
            if bom != fit: E.append(f'V7 BOM_{v} != manifest FIT (extra {sorted(bom - fit)[:5]}, missing {sorted(fit - bom)[:5]})')
            for b in ('pwr', 'cpu'):
                cpl = {r['Designator'] for r in csv.DictReader(open(os.path.join(files, f'CPL_{v}_{b}.csv')))}
                fb = {k[1] for k in fit if k[0] == b}
                if cpl != fb: E.append(f'V7 CPL_{v}_{b} != FIT set')
    # V8 floating-input check on the Lite netlist view
    N = nets()
    lite_fit = {k for k, r in m.items() if r['SVC-100-LITE'] == 'FIT'} | {(b, r) for b, nm in N for r, p, t in N[(b, nm)] if r.startswith(('TP', '#'))}
    extra = {k: v for k, v in {('cpu', 'RB_RX'): ('R30', 'passive'), ('cpu', 'FA_RX'): ('R31', 'passive')}.items()
             if m.get(('cpu', v[0]), {}).get('SVC-100-LITE') == 'FIT'}   # ECO parts are not in the A13 netlist yet
    for (b, nm), nodes in N.items():
        if nm.startswith('unconnected'): continue
        live = [(r, p, t) for r, p, t in nodes if (b, r) in lite_fit]
        if (b, nm) in extra: live.append((extra[(b, nm)][0], '2', 'passive'))
        if len(live) == len(nodes) and (b, nm) not in extra: continue
        ins_ = [x for x in live if x[2] in ('input', 'bidirectional', 'tri_state')]
        drv = [x for x in live if x[2] in ('passive', 'output', 'power_out', 'open_collector', 'power_in') and not x[0].startswith('TP')]
        if ins_ and not drv:
            if (b, nm) in MCU_OUTPUT_STUBS: INFO.append(f'V8 Lite {b}:{nm}: ESP32 output pin only (no other node) -> {MCU_OUTPUT_STUBS[(b, nm)]}')
            else: E.append(f'V8 Lite {b}:{nm} input(s) {ins_} left floating')
    return E


def mutations(rows):
    cases = []
    def mut(name, fn):
        r = copy.deepcopy(rows); fn({(x['Board'], x['Ref']): x for x in r}); cases.append((name, r))
    mut('core safety U7 DNP on Lite', lambda m: m[('pwr', 'U7')].__setitem__('SVC-100-LITE', 'DNP'))
    mut('U47 DNP on Lite', lambda m: m[('pwr', 'U47')].__setitem__('SVC-100-LITE', 'DNP'))
    mut('R140 DNP on Lite', lambda m: m[('pwr', 'R140')].__setitem__('SVC-100-LITE', 'DNP'))
    mut('R30 DNP on Standard', lambda m: m[('cpu', 'R30')].__setitem__('SVC-100', 'DNP'))
    mut('D28 DNP with J5 FIT (SVC-100)', lambda m: m[('pwr', 'D28')].__setitem__('SVC-100', 'DNP'))
    mut('J5 FIT on Lite, protection DNP', lambda m: m[('pwr', 'J5')].__setitem__('SVC-100-LITE', 'FIT'))
    mut('F5 FIT on Lite only (AUX2 mixed)', lambda m: m[('pwr', 'F5')].__setitem__('SVC-100-LITE', 'FIT'))
    mut('MODEL 11 on Lite', lambda m: (m[('pwr', 'R113')].__setitem__('SVC-100-LITE', 'DNP'), m[('pwr', 'R114')].__setitem__('SVC-100-LITE', 'FIT'),
                                        m[('pwr', 'R116')].__setitem__('SVC-100-LITE', 'DNP'), m[('pwr', 'R115')].__setitem__('SVC-100-LITE', 'FIT')))
    mut('MODEL both straps ID1 on Lite', lambda m: m[('pwr', 'R115')].__setitem__('SVC-100-LITE', 'FIT'))
    mut('MODEL Lite coded as SVC-100', lambda m: (m[('pwr', 'R116')].__setitem__('SVC-100-LITE', 'DNP'), m[('pwr', 'R115')].__setitem__('SVC-100-LITE', 'FIT')))
    mut('SVC-200-only U6 FIT on Lite', lambda m: m[('cpu', 'U6')].__setitem__('SVC-100-LITE', 'FIT'))
    mut('undeclared DNP C1 on Lite', lambda m: m[('cpu', 'C1')].__setitem__('SVC-100-LITE', 'DNP'))
    mut('ECO R31 MPN changed', lambda m: m[('cpu', 'R31')].__setitem__('MPN', '0603WAF1002T5E'))
    mut('core safety U4 (TPS3700) DNP SVC-200', lambda m: m[('pwr', 'U4')].__setitem__('SVC-200', 'DNP'))
    mut('R30 and R31 removed from manifest (pre-ECO state)', lambda m: [m[('cpu', r)].__setitem__(v, 'DNP') for r in ('R30', 'R31') for v in V.VARIANTS])
    return cases


if __name__ == '__main__':
    rows = list(csv.DictReader(open(os.path.join(OUT, 'R8_A15_VARIANT_MANIFEST.csv'))))
    fresh = V.build()
    E = check(rows, OUT)
    if [dict(r) for r in rows] != [{k: str(v) for k, v in r.items()} for r in fresh]: E.append('manifest is stale vs generator (run gen/a15_variants.py)')
    for i in sorted(set(INFO)): print('INFO', i)
    for e in E: print('FAIL', e)
    print(f'Variant manifest: {len(rows)} lines x {len(V.VARIANTS)} variants; {len(E)} failure(s)')
    rc = 1 if E else 0
    if '--mutations' in sys.argv:
        caught = 0
        for name, r in mutations(rows):
            e = check(r)
            print(('CAUGHT ' if e else 'MISSED ') + name + (f'  <- {e[0]}' if e else ''))
            caught += bool(e)
        n = len(mutations(rows)); print(f'mutations caught {caught}/{n}'); rc |= caught != n
    sys.exit(rc)
