"""Preliminary BOM A2: groups the generated schematic BOM, attaches MPN/LCSC/price from gen/partdb.py,
adds JLC assembly fees, writes CSV + markdown summary. Prices tagged L/B/E (E = [ESTIMATE])."""
import csv, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'hardware/kicad/r8_claude/gen'))
import partdb
QTYS = (5, 100, 500)
EXT_FEE = 3.0          # JLC extended-part loading fee per unique extended part per order (USD) [ESTIMATE from JLC published fee]
JOINT = 0.0017         # JLC SMT per joint (USD) [ESTIMATE]
out_rows, summ = [], {}
for board in ('svc_core', 'svc_expansion'):
    rows = list(csv.DictReader(open(os.path.join(ROOT, f'hardware/kicad/r8_claude/reports/{board}_bom.csv'))))
    tot = [0.0, 0.0, 0.0]; ext = set(); tbd = []; thru = 0
    for r in rows:
        if r['Footprint'].startswith('TestPoint'):
            continue
        q = int(r['Qty']); m = partdb.lookup(r['Value'], r['Footprint'])
        if not m:
            tbd.append(r['Value']); m = dict(MPN='UNASSIGNED', Manufacturer='', LCSC='', price=(0, 0, 0), src='E', stock=None)
        if m['src'] != 'B' and m['LCSC']:
            ext.add(m['LCSC'])
        if 'TBD' in m['MPN'] or not m['LCSC']:
            tbd.append(f"{r['References']}: {m['MPN']}")
        for i in range(3):
            tot[i] += q * m['price'][i]
        out_rows.append(dict(Board=board, Refs=r['References'], Qty=q, Value=r['Value'], Footprint=r['Footprint'],
                             MPN=m['MPN'], Manufacturer=m['Manufacturer'], LCSC=m['LCSC'],
                             JLC_stock_2026_12_21=m['stock'] or '', Unit_5=m['price'][0], Unit_100=m['price'][1],
                             Unit_500=m['price'][2], Price_src=m['src']))
    summ[board] = (tot, len(ext), tbd)
with open(os.path.join(ROOT, 'docs/svc100_din_r8/R8_SCH_A2_BOM_PRELIM.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0])); w.writeheader(); w.writerows(out_rows)
for b, (tot, next_, tbd) in summ.items():
    print(f'{b}: parts ' + ' / '.join(f'@{q}: ${t:.2f}' for q, t in zip(QTYS, tot)) + f' | extended unique {next_}'
          + ' | ext-fee per board ' + ' / '.join(f'@{q}: ${next_*EXT_FEE/q:.2f}' for q in QTYS) + f' | TBD {tbd}')
