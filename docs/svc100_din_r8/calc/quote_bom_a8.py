"""Quote-only BOM exports (reviewer item 12). Minimal JLC-style columns, FIT parts only, grouped by LCSC/MPN.
Unresolved refs are emitted as 'OPEN - not for quote' rows so a quote cannot silently drop them.
NOT uploaded anywhere: external upload needs explicit PO authorisation."""
import csv, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
for v in ('SVC-100', 'SVC-200'):
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, f'docs/svc100_din_r8/R8_BOM_{v}.csv'))) if r['Fit'] == 'FIT']
    g = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: (r['MPN'], r['Board'], r['Ref'])):
        open_ = r['MPN'].startswith(('UNASSIGNED', 'TBD')) or not r['LCSC']
        k = ('OPEN', r['Value'], r['Footprint']) if open_ else (r['LCSC'], r['MPN'], r['Footprint'])
        g.setdefault(k, []).append(f"{'A' if r['Board'] == 'pwr' else 'B'}-{r['Ref']}")
    out = os.path.join(ROOT, f'docs/svc100_din_r8/R8_QUOTE_BOM_{v}.csv')
    with open(out, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Qty per set', 'Note'])
        for (a, b, fp), refs in g.items():
            if a == 'OPEN':
                w.writerow([b, ','.join(refs), fp, '', len(refs), 'OPEN - not for quote (unresolved, see test_bom_integrity OPEN_REFS)'])
            else:
                w.writerow([b, ','.join(refs), fp, a, len(refs), ''])
    print(v, 'lines', len(g), 'parts', len(rows), '->', os.path.basename(out), '(designator prefix A- = PCB A pwr, B- = PCB B cpu)')
