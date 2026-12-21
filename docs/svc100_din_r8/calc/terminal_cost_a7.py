"""A7 terminal supplier comparison + PCBA cost vs reviewer targets (SVC-100 <= $40, SVC-200 <= $48 PCBA @100).
PCBA = all PCB-mounted parts + both PCBs + SMT/THT assembly (housing and field plugs reported separately).
Phoenix T6 prices = A6 [ESTIMATE]. KEFA two-level prices = [ESTIMATE] (LCSC price not retrieved): header 2-level $0.08/pos, spring plug $0.12/pos @100."""
import csv
rows = list(csv.DictReader(open('R8_SCH_A6_BOM.csv')))
def total(var, q):
    k = {5: 'Unit@5', 100: 'Unit@100', 500: 'Unit@500'}[q]
    parts = sum(float(r[k]) for r in rows if r[var] == 'FIT')
    term = sum(float(r[k]) for r in rows if r[var] == 'FIT' and r['Board'] == 'pwr' and r['Value'].startswith('J_') and 'B2B' not in r['Value'])
    return parts, term
PCB = {100: 2.20 + 1.40, 500: 1.30 + 0.85}; ASSY = {100: 3.60 + 1.00 + 0.18, 500: 2.60 + 0.70 + 0.12}
# KEFA two-level plan (independent positions, no loop-through, RB/bus in+out on the two levels)
KEFA_POS = {'SVC-100': (14, 8 + 8 + 3 + 4), 'SVC-200': (22, 8 + 8 + 8 + 3 + 4)}   # (5.08 positions, 3.81 positions)
for var in ('SVC-100', 'SVC-200'):
    for q in (100, 500):
        parts, term = total(var, q)
        base = parts - term
        p508, p381 = KEFA_POS[var]
        f = 1.0 if q == 100 else 0.85
        kefa_hdr = (p508 + p381) * 0.08 * f; kefa_plug = (p508 + p381) * 0.12 * f
        pcba_t6 = base + term * 0.25 + PCB[q] + ASSY[q]      # PST strips ~25 % of the PST+PTDA set price [ESTIMATE]
        pcba_kefa = base + kefa_hdr + PCB[q] + ASSY[q]
        tgt = 40 if var == 'SVC-100' else 48
        print(f'{var} @{q}: PCBA with Phoenix PST headers ${pcba_t6:5.2f} (+ PTDA plugs ${term*0.75:5.2f})  |  PCBA with KEFA 2-level headers ${pcba_kefa:5.2f} (+ plugs ${kefa_plug:4.2f})'
              + (f'  | target <= ${tgt}: T6 {"OK" if pcba_t6 <= tgt else "OVER"}, KEFA {"OK" if pcba_kefa <= tgt else "OVER"}' if q == 100 else ''))
print('All terminal prices are [ESTIMATE]; KEFA/KANGNEX/DEGSON/DORABO candidates need datasheet qualification and mating-pair approval (same manufacturer header+plug).')
