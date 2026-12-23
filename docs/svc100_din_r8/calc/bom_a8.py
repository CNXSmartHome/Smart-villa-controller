"""A8 BOM (RD-A8-10) per variant (SVC-100 4CH / SVC-200 6CH) from the KiCad 10 netlists of the common platform.
Variant rule: field Variant 'SVC-200 only' -> DNP on SVC-100; 'SVC-100 only' -> DNP on SVC-200; no field -> both.
Prices: gen/partdb.py (L = LCSC/JLC listed 2026-12, B = JLC basic, E = [ESTIMATE]). Not a quote."""
import sys, os, csv, collections, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'hardware/kicad/r8_claude/gen')); import partdb
RPT = os.path.join(ROOT, 'hardware/kicad/r8_claude/reports')
# A16: freshest native KiCad 10 netlists per board (cpu: A14-04 USB-C HRO + CNX ESP32 footprint; pwr: A14)
NET = {'cpu': 'a16/a16_svc_cpu_net.xml', 'pwr': 'a14/a14_svc_pwr_net.xml'}
QTYS = (5, 100, 500, 1000)
def p4(p): return tuple(p) + (round(p[2]*0.93, 4),)   # @1000 = @500 x 0.93 [ESTIMATE] (no 1k quote)
import passive_match
def comps(board):
    r = ET.parse(os.path.join(RPT, NET[board])).getroot()
    pinnets = collections.defaultdict(list)
    for n in r.iter('net'):
        for nd in n.iter('node'): pinnets[nd.get('ref')].append(n.get('name'))
    for c in r.iter('comp'):
        ref = c.get('ref')
        if ref.startswith('#'): continue
        f = {x.get('name'): (x.text or '') for x in c.iter('field')}
        fp = (c.findtext('footprint') or '').split(':')[-1]
        if fp.startswith('TestPoint'): continue
        yield dict(board=board, ref=ref, value=c.findtext('value') or '', fn=f.get('Function', ''), fp=fp, var=f.get('Variant', ''),
                   dnp=c.find('property[@name="dnp"]') is not None, rail=passive_match.rail_of(pinnets[ref]), sch_mpn=f.get('MPN', ''), sch_lcsc=f.get('LCSC', ''))
rows = []
for b in ('pwr', 'cpu'):
    for c in comps(b):
        m, why = partdb.lookup_detail(c['value'], c['fp'], c['rail'])
        m = m or dict(MPN='UNASSIGNED', Manufacturer='', LCSC='', price=(0, 0, 0), src='E', stock=None)
        c.update(MPN=m['MPN'], Mfr=m['Manufacturer'], LCSC=m['LCSC'], price=p4(m['price']), src=m['src'], why=why)
        c['in100'] = (not c['dnp']) and 'SVC-200 only' not in c['var']
        c['in200'] = (not c['dnp']) and 'SVC-100 only' not in c['var']
        rows.append(c)
# Board-level cost lines [ESTIMATE] (quotes pending). Reported SEPARATELY per RD-A8-10.
PCB = [('PCB A 81.5x107.3 4L 1.6mm ENIG', (9.0, 2.20, 1.30, 1.15)), ('PCB B 107.3x35.7 4L 1.6mm (A8 depth limit)', (5.0, 1.00, 0.62, 0.55)),
       ('Stack standoffs x4 + screws', (0.40, 0.18, 0.12, 0.10))]
ASSY = [('JLC SMT both boards (setup amortised + joints)', (25.0, 3.60, 2.60, 2.30)), ('THT/selective solder of KEFA headers', (3.0, 0.90, 0.60, 0.50))]
ENCL = [('CNX DIN 6M 3D-printed enclosure, Thailand (EVT: FDM PETG/ASA print; volume: see R8_COST_OPTIMIZATION) [ESTIMATE, no Thai quote yet]', (9.0, 6.0, 4.5, 3.8))]
# KEFA KF2EDGKC mating plugs (screw). Codes from JLC DB; prices [ESTIMATE] - no live LCSC price read in A8.
PLUG = {'KF2EDGKC-5.08-2P C2922831': (0.12, 0.09, 0.08, 0.075), 'KF2EDGKC-5.08-3P C2922832': (0.16, 0.12, 0.11, 0.10),
        'KF2EDGKC-5.08-6P C2922835': (0.30, 0.23, 0.20, 0.19), 'KF2EDGKC-3.81-4P C2922805': (0.16, 0.12, 0.11, 0.10)}
PLUGS = {'in100': {'KF2EDGKC-5.08-2P C2922831': 2, 'KF2EDGKC-5.08-6P C2922835': 2, 'KF2EDGKC-3.81-4P C2922805': 1 + 2 + 2},   # PULSE(1, IR row unused) + RB(2) + BUS2(2)
         'in200': {'KF2EDGKC-5.08-2P C2922831': 2, 'KF2EDGKC-5.08-6P C2922835': 2, 'KF2EDGKC-5.08-3P C2922832': 2, 'KF2EDGKC-3.81-4P C2922805': 2 + 2 + 2 + 2}}
SYSTEM = [('External 24 V DIN PSU ~60 W (e.g. MEAN WELL HDR-60-24 class) [ESTIMATE, not in PCBA]', (16.0, 13.0, 12.0, 11.5)),
          ('Interface relay / contactor per output channel (24 V coil, installer-supplied) [ESTIMATE]', (9.0, 7.0, 6.5, 6.0))]
out = os.path.join(ROOT, 'docs/svc100_din_r8/R8_SCH_A8_BOM.csv')
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Board', 'Ref', 'Value', 'Footprint', 'MPN', 'Manufacturer', 'LCSC', 'SVC-100', 'SVC-200', 'Unit@5', 'Unit@100', 'Unit@500', 'Unit@1000', 'Src', 'RailV', 'MatchEvidence', 'SchematicFieldMPN(stale until regen)'])
    for c in sorted(rows, key=lambda c: (c['board'], c['ref'])):
        w.writerow([c['board'], c['ref'], c['value'], c['fp'], c['MPN'], c['Mfr'], c['LCSC'], 'FIT' if c['in100'] else 'DNP', 'FIT' if c['in200'] else 'DNP', *c['price'], c['src'],
                    '' if c['rail'] is None else c['rail'], c['why'], c['sch_mpn'] if c['sch_mpn'] != c['MPN'] else ''])
# RD-A8-BOM-REVIEW: one BOM per variant, every reference listed, DNP explicit per reference
for v, name in (('in100', 'SVC-100'), ('in200', 'SVC-200')):
    with open(os.path.join(ROOT, f'docs/svc100_din_r8/R8_BOM_{name}.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['Board', 'Ref', 'Fit', 'Value', 'Footprint', 'MPN', 'Manufacturer', 'LCSC', 'Unit@100', 'Src', 'MatchEvidence'])
        for c in sorted(rows, key=lambda c: (c['board'], c['ref'])):
            w.writerow([c['board'], c['ref'], 'FIT' if c[v] else 'DNP', c['value'], c['fp'], c['MPN'], c['Mfr'], c['LCSC'], c['price'][1] if c[v] else 0, c['src'], c['why']])
def s(lines, i): return sum(p[i] for _, p in lines)
print('# A8 BOM / cost summary (RD-A8-10). Parts from gen/partdb.py on the KiCad 10 A8 netlists; every other line [ESTIMATE]. Not a quote.\n')
for v, nch in (('in100', 4), ('in200', 6)):
    sel = [c for c in rows if c[v]]
    name = 'SVC-100 (4CH)' if v == 'in100' else 'SVC-200 (6CH)'
    est = sum(1 for c in sel if c['src'] == 'E'); una = sorted({c['value'][:60] for c in sel if c['MPN'] == 'UNASSIGNED' or 'TBD' in c['MPN']})
    print(f'## {name}: {len(sel)} placed parts, {est} priced [ESTIMATE], {len(una)} line items without MPN')
    print('| qty | board parts | mating plugs | PCB + stack | assembly | **PCBA subtotal** | enclosure | **controller total** | ext. PSU (separate) | relays/contactors x%d (separate) |' % nch)
    print('|---|---|---|---|---|---|---|---|---|---|')
    for i, q in enumerate(QTYS):
        parts = sum(c['price'][i] for c in sel); plug = sum(PLUG[k][i]*n for k, n in PLUGS[v].items())
        pcb = s(PCB, i); asy = s(ASSY, i); enc = s(ENCL, i); pcba = parts + plug + pcb + asy
        print(f'| {q} | ${parts:.2f} | ${plug:.2f} | ${pcb:.2f} | ${asy:.2f} | **${pcba:.2f}** | ${enc:.2f} | **${pcba+enc:.2f}** | ${SYSTEM[0][1][i]:.2f} | ${SYSTEM[1][1][i]*nch:.2f} |')
    print('\nNo MPN yet:', una, '\n')
print('PCBA target from A6 reviewer: SVC-100 <= $40, SVC-200 <= $48 (basis to be agreed: PCBA subtotal above at 100+).')
print('Line items [ESTIMATE]:'); [print(f'- {n}: ' + ' / '.join(f'@{q} ${p:.2f}' for q, p in zip(QTYS, pr))) for n, pr in PCB + ASSY + ENCL + SYSTEM]
print('- Plugs:', '; '.join(f'{k} ' + '/'.join(f'${x:.3f}' for x in pr) for k, pr in PLUG.items()))
print('- @1000 parts price = @500 x 0.93 [ESTIMATE]; KEFA 5.08 board-side stock 54-97 pcs (JLC DB) = supply risk above prototype qty; TPS7B8633QKVURQ1 C2864823 stock 30.')
