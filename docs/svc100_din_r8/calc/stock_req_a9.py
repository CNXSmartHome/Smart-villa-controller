"""RD-A9-04 stock requirement per FIT quantity (CNX-RSC-001 rev 1.1 §6b). Inputs: variant BOMs (FIT lines), stock from
gen/lcsc_identity.csv (listing, dated) else the AVL 'Stock (listing)' column. Stock figures are listing snapshots, not
reservations. Output: R8_A9_STOCK_REQUIREMENT.csv + summary. Unknown stock -> OPEN (never assumed)."""
import csv, collections, os
D = os.path.dirname(os.path.abspath(__file__)); DOC = os.path.dirname(D)
GEN = os.path.join(DOC, '../../hardware/kicad/r8_claude/gen')
ident = {r['LCSC']: r for r in csv.DictReader(open(os.path.join(GEN, 'lcsc_identity.csv')))}
avl = {}
for r in csv.DictReader(open(os.path.join(DOC, 'R8_APPROVED_VENDOR_LIST.csv'))):
    for l in (r['LCSC'] or '').replace(';', ' ').split():
        avl[l] = r
def stock(lcsc):
    if lcsc in ident and ident[lcsc]['Stock'] not in ('', None):
        return int(float(ident[lcsc]['Stock'])), 'identity ' + ident[lcsc]['Date']
    a = avl.get(lcsc)
    if a and a['Stock (listing)'].replace(',', '').isdigit():
        return int(a['Stock (listing)'].replace(',', '')), 'AVL ' + a['Check date']
    return None, 'OPEN'
qty = collections.defaultdict(lambda: {'SVC-100': 0, 'SVC-200': 0})
meta = {}
for var in ('SVC-100', 'SVC-200'):
    for r in csv.DictReader(open(os.path.join(DOC, f'R8_BOM_{var}.csv'))):
        if r['Fit'] != 'FIT': continue
        un = (not r['MPN']) or r['MPN'].startswith(('UNASSIGNED', 'TBD'))
        k = (r['MPN'] + (' / ' + r['Value'].split(' (')[0][:24] if un else ''), r['LCSC']); qty[k][var] += 1; meta[k] = r['Value'].split(' (')[0][:40]
LEVELS = (('EVT 5', 5, 2), ('R100', 100, 3), ('R500', 500, 1))
rows = []; summ = collections.Counter()
for (mpn, lcsc), q in sorted(qty.items()):
    per = max(q['SVC-100'], q['SVC-200'])          # worst case: build all units as the variant that needs more
    st, src = stock(lcsc) if lcsc else (None, 'OPEN (no LCSC)')
    unres = (not mpn) or mpn.startswith(('UNASSIGNED', 'TBD'))
    row = dict(MPN=mpn, LCSC=lcsc or 'OPEN', Value=meta[(mpn, lcsc)], QtyPerUnit_SVC100=q['SVC-100'], QtyPerUnit_SVC200=q['SVC-200'],
               Stock=st if st is not None else 'OPEN', StockSource=src)
    for nm, n, f in LEVELS:
        need = per * n * f + max(2, -(-per * n * 3 // 100))   # + spares max(2, 3 %) (reviewer R1)
        row[f'Need {nm} (x{f})'] = need
        if unres: res = 'OPEN (part unresolved)'
        elif st is None: res = 'OPEN (no stock record)'
        else: res = 'met' if st >= need else '**short**'
        row[f'{nm}'] = res; summ[(nm, res.split(' ')[0])] += 1
    rows.append(row)
out = os.path.join(DOC, 'R8_A9_STOCK_REQUIREMENT.csv')
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
lines = [f'# Stock requirement per FIT quantity - {len(rows)} distinct parts (SVC-100 + SVC-200 FIT lines)', '',
         'Rule (CNX-RSC-001 rev 1.1 §6b): need = max(FIT qty per unit over the two variants) x build qty x factor + spares max(2, 3 %); '
         'EVT 5 x2, R100 x3, R500 x1 (+ alternate or lead time <= 12 wk, §6). Stock = dated listing snapshot.', '',
         '| level | met | short | OPEN |', '|---|---|---|---|']
for nm, _, _ in LEVELS:
    lines.append(f'| {nm} | {summ[(nm, "met")]} | {summ[(nm, "**short**")]} | {summ[(nm, "OPEN")]} |')
lines += ['', 'Short or OPEN at EVT 5:']
for r in rows:
    if r['EVT 5'] != 'met': lines.append(f'- {r["MPN"]} ({r["LCSC"]}, {r["Value"]}): per unit {r["QtyPerUnit_SVC100"]}/{r["QtyPerUnit_SVC200"]}, stock {r["Stock"]} -> {r["EVT 5"]}')
lines += ['', 'Short at R500 (stock < 1x need):']
for r in rows:
    if r['R500'] == '**short**': lines.append(f'- {r["MPN"]} ({r["LCSC"]}): need {r["Need R500 (x1)"]}, stock {r["Stock"]}')
open(os.path.join(D, 'stock_req_a9.out'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
