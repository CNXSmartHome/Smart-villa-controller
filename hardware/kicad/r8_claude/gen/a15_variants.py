"""A15 variant definitions + FIT/DNP manifest, per-variant BOM and CPL (ECO-VAR-1, reviewer disposition on 9662a90, item 6).
Three assembly variants on the same PCB A / PCB B:
  SVC-100      (Standard)  MODEL_ID1:0 = 10
  SVC-200      (Standard)  MODEL_ID1:0 = 01
  SVC-100-LITE (Wi-Fi only, no RS-485)  MODEL_ID1:0 = 00      (11 = invalid)
Source of the SVC-100 / SVC-200 FIT state: docs/svc100_din_r8/R8_BOM_SVC-100.csv / -200.csv (A13/A14 BOMs, unchanged).
Lite = SVC-100 minus LITE_DNP, MODEL_ID1 pull-up -> pull-down. ECO-VAR-1 adds cpu R30/R31 (FIT on all variants).
Positions for the CPL come from the committed PCBs; ECO parts not yet on the PCB are listed as NOT PLACED.
Usage: python3 gen/a15_variants.py   -> docs/svc100_din_r8/a15/variants/*"""
import csv, os, re, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
B = os.path.dirname(H); ROOT = os.path.abspath(os.path.join(B, '../../..'))
DOC = os.path.join(ROOT, 'docs/svc100_din_r8'); OUT = os.path.join(DOC, 'a15/variants')
VARIANTS = ('SVC-100', 'SVC-200', 'SVC-100-LITE')
MODEL_CODE = {'SVC-100': '10', 'SVC-200': '01', 'SVC-100-LITE': '00'}   # MODEL_ID1, MODEL_ID0; '11' = invalid
# MODEL_ID straps (pwr): ID0 = U47 P03 (pin 7), ID1 = U47 P04 (pin 8); U47 I2C 0x21 (A16 IR-A15-01). One of each pair fitted.
MODEL_STRAPS = {('pwr', 'R113'): ('ID0', '0'), ('pwr', 'R114'): ('ID0', '1'), ('pwr', 'R115'): ('ID1', '1'), ('pwr', 'R116'): ('ID1', '0')}

# Interface groups that a variant may leave unfitted ONLY as a whole: the terminal and every part that exists only to serve /
# protect it. Rule (test_variant_manifest.py): a group is all-FIT or all-DNP; a protection part may never be DNP while its
# terminal (or transceiver) is FIT.
GROUPS = {
    'RB': {'terminal': [('pwr', 'J5')],
           'parts': [('cpu', 'U4'), ('cpu', 'SW4'), ('cpu', 'R14'), ('cpu', 'R15'), ('cpu', 'R16'), ('cpu', 'R17'),
                     ('pwr', 'U48'), ('pwr', 'R136'), ('pwr', 'R137'), ('pwr', 'R138'), ('pwr', 'R139'), ('pwr', 'C60'),
                     ('pwr', 'C61'), ('pwr', 'D27'), ('pwr', 'D28'), ('pwr', 'D29')]},
    'FA': {'terminal': [('pwr', 'J6')],
           'parts': [('cpu', 'U5'), ('cpu', 'SW5'), ('cpu', 'R18'), ('cpu', 'R19'), ('cpu', 'R20'), ('cpu', 'R21'),
                     ('pwr', 'F3'), ('pwr', 'F4'), ('pwr', 'D30'), ('pwr', 'D31')]},
    'AUX2': {'terminal': [],   # J1.3 pad (24V_FIELD) - J1 itself stays FIT (24V_IN / 0V / J1.4 0V)
             'parts': [('pwr', 'D32'), ('pwr', 'F5')]},
}
LITE_DNP = {k for g in GROUPS.values() for k in g['terminal'] + g['parts']}
# R135 (RoomBus eFuse MODE option) is DNP on every variant already (EVT default), listed for traceability only.
LITE_DNP_ALREADY = {('pwr', 'R135')}
# Must be FIT on every variant (reviewer item 3 + A14 status): checked explicitly, independent of the BOM source.
MUST_FIT_ALL = [('pwr', 'U47'), ('pwr', 'R140'), ('cpu', 'R10'), ('cpu', 'R11'), ('cpu', 'R12'), ('cpu', 'R13'),
                ('cpu', 'R30'), ('cpu', 'R31'), ('pwr', 'J1'), ('pwr', 'J8'), ('cpu', 'J2'), ('cpu', 'U1')]
ECO_PARTS = {('cpu', 'R30'): '+3V3 -> RB_RX', ('cpu', 'R31'): '+3V3 -> FA_RX'}
ECO_LINE = dict(Value='100k (%s idle high, populated all variants, ECO-VAR-1)', Footprint='R_0603_1608Metric', MPN='0603WAF1003T5E',
                Manufacturer='UNI-ROYAL', LCSC='C25803', Src='B')
J1_PINS = {'J1.1': '24V_IN', 'J1.2': 'GND (0V)', 'J1.3': '24V_FIELD (AUX2) - NC on SVC-100-LITE (D32/F5 not fitted)', 'J1.4': 'GND (0V) on all variants'}


def load_bom():
    a = {(r['Board'], r['Ref']): r for r in csv.DictReader(open(os.path.join(DOC, 'R8_BOM_SVC-100.csv')))}
    b = {(r['Board'], r['Ref']): r for r in csv.DictReader(open(os.path.join(DOC, 'R8_BOM_SVC-200.csv')))}
    assert set(a) == set(b)
    return a, b


def group_of(k):
    for g, d in GROUPS.items():
        if k in d['terminal'] + d['parts']: return g
    if k in MODEL_STRAPS: return 'MODEL_ID'
    if k in ECO_PARTS: return 'ECO-VAR-1'
    return ''


def build(a=None, b=None):
    if a is None: a, b = load_bom()
    rows = []
    for k in sorted(a, key=lambda k: (k[0], re.sub(r'\d+', lambda m: m.group(0).zfill(4), k[1]))):
        ra, rb = a[k], b[k]
        f100, f200 = ra['Fit'], rb['Fit']
        lite = 'DNP' if k in LITE_DNP else f100
        if k in MODEL_STRAPS:   # Lite = 00: both pull-downs (R113 ID0 pd, R116 ID1 pd)
            lite = 'FIT' if MODEL_STRAPS[k][1] == '0' else 'DNP'
        src = ra if f100 == 'FIT' else rb
        price = src['Unit@100'] if src['Unit@100'] not in ('', '0') else (ra['Unit@100'] or rb['Unit@100'])
        if k in MODEL_STRAPS and float(price or 0) == 0: price = '0.002'
        rows.append(dict(Board=k[0], Ref=k[1], Value=src['Value'], Footprint=src['Footprint'], MPN=src['MPN'],
                         Manufacturer=src['Manufacturer'], LCSC=src['LCSC'], **{'Unit@100': price},
                         **{'SVC-100': f100, 'SVC-200': f200, 'SVC-100-LITE': lite}, Group=group_of(k), Src=src['Src']))
    for k, desc in ECO_PARTS.items():
        assert k not in a
        rows.append(dict(Board=k[0], Ref=k[1], Value=ECO_LINE['Value'] % desc.split()[-1], Footprint=ECO_LINE['Footprint'],
                         MPN=ECO_LINE['MPN'], Manufacturer=ECO_LINE['Manufacturer'], LCSC=ECO_LINE['LCSC'], **{'Unit@100': '0.002'},
                         **{v: 'FIT' for v in VARIANTS}, Group='ECO-VAR-1', Src='B'))
    return rows


def positions():
    import pcbparse
    pos = {}
    for b in ('pwr', 'cpu'):
        t = open(os.path.join(B, f'svc_{b}.kicad_pcb')).read()
        for ref, f in pcbparse.footprints(t).items():
            pos[(b, ref)] = (f['x'], f['y'], f['rot'], 'top' if f['layer'] == 'F.Cu' else 'bottom')
    return pos


def write(rows):
    os.makedirs(OUT, exist_ok=True)
    cols = ['Board', 'Ref', 'Value', 'Footprint', 'MPN', 'Manufacturer', 'LCSC', 'Unit@100', 'SVC-100', 'SVC-200', 'SVC-100-LITE', 'Group', 'Src']
    with open(os.path.join(OUT, 'R8_A15_VARIANT_MANIFEST.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    pos = positions()
    summary = {}
    for v in VARIANTS:
        fit = [r for r in rows if r[v] == 'FIT']
        with open(os.path.join(OUT, f'BOM_{v}.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['Board', 'Ref', 'Value', 'Footprint', 'MPN', 'Manufacturer', 'LCSC', 'Unit@100'])
            for r in fit: w.writerow([r[c] for c in ('Board', 'Ref', 'Value', 'Footprint', 'MPN', 'Manufacturer', 'LCSC', 'Unit@100')])
        notplaced = []
        for b in ('pwr', 'cpu'):
            with open(os.path.join(OUT, f'CPL_{v}_{b}.csv'), 'w', newline='') as f:
                w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
                for r in fit:
                    if r['Board'] != b: continue
                    p = pos.get((b, r['Ref']))
                    if p is None: notplaced.append(f"{b}:{r['Ref']}"); w.writerow([r['Ref'], 'NOT PLACED', 'NOT PLACED', '', '']); continue
                    w.writerow([r['Ref'], f'{p[0]:.3f}mm', f'{-p[1]:.3f}mm', p[3], f'{p[2] % 360:g}'])  # A16: rotation normalised to [0, 360)
        summary[v] = dict(fit=len(fit), dnp=len(rows) - len(fit), notplaced=notplaced,
                          unresolved=[f"{r['Board']}:{r['Ref']}" for r in fit if (not r['MPN']) or r['MPN'].startswith(('UNASSIGNED', 'TBD'))])
    return summary


if __name__ == '__main__':
    rows = build(); s = write(rows)
    for v, d in s.items():
        print(f"{v}: FIT {d['fit']} / DNP {d['dnp']}; not placed on PCB: {d['notplaced']}; unresolved MPN FIT: {len(d['unresolved'])}")
