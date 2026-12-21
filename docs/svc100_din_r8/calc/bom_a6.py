"""A6 BOM per variant (SVC-100 4CH / SVC-200 6CH) from the KiCad 10 netlists of the common platform.
Variant rule: field Variant 'SVC-200 only' -> DNP on SVC-100; 'SVC-100 only' -> DNP on SVC-200; no field -> both.
Prices: gen/partdb.py (L = LCSC/JLC listed 2026-12, B = JLC basic, E = [ESTIMATE]). Not a quote."""
import sys, os, csv, collections, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'hardware/kicad/r8_claude/gen')); import partdb
RPT = os.path.join(ROOT, 'hardware/kicad/r8_claude/reports/a6')
QTYS = (5, 100, 500)
def comps(board):
    r = ET.parse(os.path.join(RPT, f'svc_{board}_net.xml')).getroot()
    for c in r.iter('comp'):
        ref = c.get('ref')
        if ref.startswith('#'): continue
        f = {x.get('name'): (x.text or '') for x in c.iter('field')}
        fp = (c.findtext('footprint') or '').split(':')[-1]
        if fp.startswith('TestPoint'): continue
        yield dict(board=board, ref=ref, value=c.findtext('value') or '', fn=f.get('Function', ''), fp=fp, var=f.get('Variant', ''), dnp=c.find('property[@name="dnp"]') is not None)
rows = []
for b in ('pwr', 'cpu'):
    for c in comps(b):
        m = partdb.lookup(c['value'], c['fp']) or dict(MPN='UNASSIGNED', Manufacturer='', LCSC='', price=(0, 0, 0), src='E', stock=None)
        c.update(MPN=m['MPN'], LCSC=m['LCSC'], price=m['price'], src=m['src'])
        c['in100'] = (not c['dnp']) and 'SVC-200 only' not in c['var']
        c['in200'] = (not c['dnp']) and 'SVC-100 only' not in c['var']
        rows.append(c)
EXTRA = [  # mechanical / non-schematic items [ESTIMATE] - quotes pending (open item BOM-Q)
    ('PCB A 81.5x107.3 4L 1.6mm ENIG', (9.0, 2.20, 1.30)), ('PCB B 107.3x58 4L 1.6mm', (6.0, 1.40, 0.85)),
    ('Stack standoffs x4 + screws (B2B pair is in the parts list)', (0.40, 0.18, 0.12)), ('Phoenix BC 107,6 UT + OT U22 + cover (T6) [ESTIMATE]', (12.0, 8.5, 6.8)),
    ('JLC SMT assembly both boards (setup amortised + joints)', (25.0, 3.6, 2.6)), ('THR/wave solder of PST strips (T6) labour', (3.0, 1.0, 0.7))]
out = os.path.join(ROOT, 'docs/svc100_din_r8/R8_SCH_A6_BOM.csv')
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Board', 'Ref', 'Value', 'Footprint', 'MPN', 'LCSC', 'SVC-100', 'SVC-200', 'Unit@5', 'Unit@100', 'Unit@500', 'Src'])
    for c in sorted(rows, key=lambda c: (c['board'], c['ref'])):
        w.writerow([c['board'], c['ref'], c['value'], c['fp'], c['MPN'], c['LCSC'], 'FIT' if c['in100'] else 'DNP', 'FIT' if c['in200'] else 'DNP', *c['price'], c['src']])
print('# A6 BOM summary (T6 terminals included) (parts from partdb; mechanical/PCB/assembly [ESTIMATE])\n')
for v in ('in100', 'in200'):
    sel = [c for c in rows if c[v]]
    parts = [sum(c['price'][i] for c in sel) for i in range(3)]
    ext = [sum(e[1][i] for e in EXTRA) for i in range(3)]
    una = sorted({c['value'] for c in sel if c['MPN'] in ('UNASSIGNED',) or 'TBD' in c['MPN']})
    est = sum(1 for c in sel if c['src'] == 'E')
    name = 'SVC-100 (4CH)' if v == 'in100' else 'SVC-200 (6CH)'
    print(f'## {name}: {len(sel)} placed parts ({len({c["value"] for c in sel})} line items), {est} priced as [ESTIMATE]')
    print('| qty | parts | PCB+mech+assembly | total per unit |\n|---|---|---|---|')
    for i, q in enumerate(QTYS): print(f'| {q} | ${parts[i]:.2f} | ${ext[i]:.2f} | **${parts[i]+ext[i]:.2f}** |')
    print('\nUnassigned / TBD MPN:', una or 'none', '\n')
print('Mechanical / PCB / assembly lines [ESTIMATE]:'); [print(f'- {n}: ' + ' / '.join(f'@{q} ${p:.2f}' for q, p in zip(QTYS, pr))) for n, pr in EXTRA]
