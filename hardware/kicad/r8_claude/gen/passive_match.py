"""Attribute-based passive part matching (RD-A8-BOM-REVIEW P0, replaces value-prefix matching for R/C).

A schematic value is parsed into requirements; a catalog part is accepted only if EVERY stated requirement is met:
  resistor : resistance (exact), package (from footprint, exact), tolerance (catalog <= required; default 5 %),
             power (catalog >= required, if stated in the value)
  capacitor: capacitance (exact), package (exact), voltage (catalog >= required; if the value states none, catalog >= 50 V
             is required unless the caller passes the rail voltage from the netlist -> >= 2x rail), dielectric (stated -> exact;
             unstated MLCC -> X7R/X7S/C0G only, never X5R/Y5V), tolerance (catalog <= required, if stated)
No match -> MPN 'UNASSIGNED' with the reason. A part may never be assigned to a requirement it does not meet.
Catalog attributes come from the LCSC/JLC listing text (date per row); rows with verified=False are kept out of matching.
"""
import re

PKG = re.compile(r'(?:R|C|Fuse)_(0402|0603|0805|1206|1210|2010|2512)')
CPEL = re.compile(r'CP_Elec_([\d.]+x[\d.]+)')
MULT = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'µ': 1e-6, 'm': 1e-3}
RMULT = {'R': 1, 'k': 1e3, 'K': 1e3, 'M': 1e6}

# ---------------------------------------------------------------- catalog
# kind, value (ohm or F), package, tol %, volt V, dielectric, power W, MPN, mfr, LCSC, (p5, p100, p500), src, verified, evidence
CAT = [
    # resistors, UNI-ROYAL 0603WAF = thick film 1 % 100 mW (JLC Basic)
    *[('R', v, '0603', 1.0, 75, '', 0.1, mpn, 'UNI-ROYAL', lcsc, (0.005, 0.002, 0.001), 'B', True, 'JLC Basic 0603WAF series, 1 %/100 mW (listing)')
      for v, mpn, lcsc in [(100e3, '0603WAF1003T5E', 'C25803'), (1e6, '0603WAF1004T5E', 'C22935'), (12e3, '0603WAF1202T5E', 'C22790'),
                           (39e3, '0603WAF3902T5E', 'C23153'), (0, '0603WAF0000T5E', 'C21189'), (10e3, '0603WAF1002T5E', 'C25804'),
                           (47e3, '0603WAF4702T5E', 'C25819'), (22e3, '0603WAF2202T5E', 'C31850'), (68e3, '0603WAF6802T5E', 'C23231'),
                           (15e3, '0603WAF1502T5E', 'C22809'), (4.7e3, '0603WAF4701T5E', 'C23162'), (1.2e3, '0603WAF1201T5E', 'C22765'),
                           (1e3, '0603WAF1001T5E', 'C21190'), (5.1e3, '0603WAF5101T5E', 'C23186'), (2.2e3, '0603WAF2201T5E', 'C4190'),
                           (100, '0603WAF1000T5E', 'C22775'), (560, '0603WAF5600T5E', 'C23204')]],
    ('R', 220, '0603', 1.0, 75, '', 0.1, '0603WAF2200T5E', 'UNI-ROYAL', 'C22962', (0.005, 0.002, 0.001), 'B', True, 'JLC C22962: 220R 1% 100mW 0603 Basic'),
    ('R', 1.0, '1206', 1.0, 200, '', 0.25, '1206W4F100KT5E', 'UNI-ROYAL', 'C17928', (0.005, 0.004, 0.003), 'E', True, 'JLC DB 2026-12-22: C17928 1R 1% 250mW 200V 1206, 200 ppm'),
    ('R', 499e3, '0603', 1.0, 75, '', 0.1, 'RC0603FR-07499KL', 'YAGEO', 'C131054', (0.005, 0.003, 0.002), 'E', True, 'JLC DB 2026-12-22: C131054 499k 1% 75V, stock 315,635 (C325645: 50 V, 309 pcs)'),
    ('R', 360e3, '0603', 1.0, 75, '', 0.1, 'RC0603FR-07360KL', 'YAGEO', 'C137740', (0.01, 0.005, 0.004), 'E', True, 'JLC DB 2026-12-21'),
    ('R', 430e3, '0603', 1.0, 75, '', 0.1, 'RCA03430KFLF', 'Vishay', 'C22369634', (0.01, 0.005, 0.004), 'E', True, 'JLC DB 2026-12-21'),
    # RD-A8-BOM-REVIEW fixes (LCSC listing read 2026-12-22)
    ('R', 4.7e3, '0805', 1.0, 150, '', 0.125, '0805W8F4701T5E', 'UNI-ROYAL', 'C17673', (0.005, 0.003, 0.002), 'B', True, 'LCSC C17673: 4.7k 1% 125mW 0805'),
    ('R', 10e3, '0603', 0.1, 100, '', 0.1, 'PTFR0603B10K0P9', 'RESI', 'C328421', (0.05, 0.04, 0.03), 'L', True, 'LCSC C328421: 10k 0.1% 25ppm 0603, stock 9107'),
    ('R', 10e3, '0603', 0.1, 75, '', 0.167, 'TC0325B1002T5E', 'UNI-ROYAL', 'C39050', (0.03, 0.02, 0.015), 'E', True, 'LCSC C39050: 10k 0.1% 0603 - "Not available now" (alternate)'),
    ('R', 13e3, '0603', 1.0, 75, '', 0.1, 'RC0603FR-0713KL', 'YAGEO', 'C137796', (0.01, 0.005, 0.004), 'E', True, 'JLC DB 2026-12-22: C137796 13k 1% 100mW 75V, stock 534,247 (C144700 had 8 pcs; reviewer code C2780040 not found)'),
    ('R', 18.7e3, '0603', 0.1, 75, '', 0.1, 'ARG03BTC1872', 'Viking Tech', 'C2686443', (0.08, 0.06, 0.05), 'E', True, 'LCSC C2686443: 18.7k 0.1% 25ppm 0603 (reviewer candidate C860168 not found)'),
    ('R', 76.8e3, '0603', 0.1, 50, '', 0.1, 'TD03G7682BT', 'FH', 'C667134', (0.05, 0.04, 0.03), 'E', True, 'JLC C667134: 76.8k 0.1% 25ppm 0603 (reviewer candidate C1729419 not found)'),
    # resistors kept OUT of matching until the reviewer gate closes
    ('R', 604, '0805', 1.0, 150, '', 0.125, 'RC0805FR-07604RL', 'YAGEO', 'C17777', (0.01, 0.005, 0.004), 'B', False, 'BLOCKED: RS-485 bias/termination miswire + power rating (ECO-9R)'),
    ('R', 560, '0805', 1.0, 150, '', 0.125, 'RC0805FR-07560RL', 'YAGEO', '', (0.01, 0.005, 0.004), 'B', False, 'BLOCKED: RS-485 bias miswire + power rating (ECO-9R)'),
    ('R', 120, '0805', 1.0, 150, '', 0.125, 'RC0805FR-07120RL', 'YAGEO', 'C17437', (0.01, 0.005, 0.004), 'B', False, 'BLOCKED with the RS-485 network (ECO-9R); code identity not re-verified'),
    # capacitors
    ('C', 100e-12, '0603', 5, 50, 'C0G', 0, 'CL10C101JB8NNNC', 'Samsung', 'C14858', (0.005, 0.002, 0.001), 'B', True, 'JLC DB 2026-12-21'),
    ('C', 1e-9, '0603', 5, 50, 'C0G', 0, 'CL10C102JB8NNNC', 'Samsung', 'C163508', (0.005, 0.003, 0.002), 'E', True, 'LCSC C163508: 1nF 50V C0G 5% 0603, stock 141,000'),
    ('C', 10e-9, '0603', 10, 50, 'X7R', 0, '0603B103K500NT', 'FH', 'C57112', (0.005, 0.002, 0.001), 'B', True, 'JLC DB 2026-12-21'),
    ('C', 22e-9, '0603', 10, 50, 'X7R', 0, 'CL10B223KB8NNNC', 'Samsung', 'C21122', (0.005, 0.003, 0.002), 'B', True, 'Samsung code B=X7R, B=50V'),
    ('C', 100e-9, '0603', 10, 50, 'X7R', 0, 'CC0603KRX7R9BB104', 'YAGEO', 'C14663', (0.005, 0.002, 0.001), 'B', True, 'YAGEO X7R 50V'),
    ('C', 100e-9, '0805', 10, 50, 'X7R', 0, 'CC0805KRX7R9BB104', 'YAGEO', 'C49678', (0.01, 0.005, 0.004), 'B', True, 'JLC DB 2026-12-22: C49678 = YAGEO CC0805KRX7R9BB104 100nF 50V X7R (old MPN CL21B104KBCNNNC wrong)'),
    ('C', 220e-9, '0603', 10, 25, 'X7R', 0, 'CL10B224KA8NNNC', 'Samsung', 'C21120', (0.005, 0.003, 0.002), 'B', True, 'LCSC C21120 = CL10B224KA8NNNC 220nF 25V X7R (old partdb MPN ...KO8... was wrong)'),
    ('C', 1e-6, '0603', 10, 50, 'X7R', 0, '0603B105K500NT', 'FH', 'C90540', (0.01, 0.006, 0.005), 'E', True, 'JLC DB 2026-12-22: C90540 1uF 50V X7R +-10% 0603, stock 690,147 (C5199872 not in JLC DB)'),
    ('C', 10e-6, '1206', 10, 50, 'X7R', 0, 'CL31B106KBHNNNE', 'Samsung', 'C89632', (0.067, 0.056, 0.05), 'E', True, 'LCSC C89632: 10uF 50V X7R 1206, stock 528,440'),
    ('C', 22e-6, '1206', 10, 16, 'X7R', 0, 'CS3216X7R226K160NRI', 'Samwha', 'C5252682', (0.049, 0.041, 0.036), 'E', True, 'LCSC C5252682: 22uF 16V X7R 1206, stock 84,750'),
    ('C', 1e-6, '0805', 10, 50, 'X7R', 0, 'CL21B105KBFNNNE', 'Samsung', 'C28323', (0.02, 0.01, 0.008), 'E', True, 'Samsung X7R 50V'),
    ('C', 1e-6, '0603', 10, 50, 'X5R', 0, 'CL10A105KB8NNNC', 'Samsung', 'C15849', (0.005, 0.003, 0.002), 'B', True, 'Samsung code A = X5R'),
    ('C', 2.2e-6, '0805', 10, 16, 'X7R', 0, 'CL21B225KOFNNNE', 'Samsung', 'C28234', (0.02, 0.015, 0.011), 'L', True, 'LCSC C28234: 2.2uF 16V X7R 0805, stock 151,300'),
    ('C', 10e-6, '0805', 10, 16, 'X7R', 0, 'CL21B106KOQNNNE', 'Samsung', 'C95841', (0.03, 0.02, 0.017), 'E', True, 'JLC DB 2026-12-22: C95841 10uF 16V X7R +-10% 0805, stock 242,583 (C141287 is not in the JLC assembly DB)'),
    ('C', 10e-6, '0805', 10, 25, 'X5R', 0, 'CL21A106KAYNNNE', 'Samsung', 'C15850', (0.01, 0.006, 0.005), 'B', True, 'Samsung code A = X5R'),
    ('C', 10e-6, '1206', 10, 50, 'X5R', 0, 'MSASU31LBB5106KTNA01', 'Taiyo Yuden', 'C105175', (0.10, 0.06, 0.05), 'E', True, 'JLC DB 2026-12-22: C105175 = Taiyo MSASU31LBB5106KTNA01 10uF 50V X5R (old MPN wrong)'),
    ('C', 22e-6, '1206', 10, 16, 'X5R', 0, '1206X226K160NT', 'FH', 'C105480', (0.05, 0.03, 0.025), 'E', True, 'JLC DB 2026-12-22: C105480 = FH 1206X226K160NT 22uF 16V X5R (old MPN wrong); not used by A8'),
    ('CPE', 220e-6, '10x10', 20, 50, 'ALU', 0, 'VZH221M1HTR-1010', 'Lelon', 'C134819', (0.25, 0.18, 0.15), 'E', True, 'JLC DB: 220uF 50V 10x10 105C 5000h'),
    ('CPE', 220e-6, '6.3x6', 20, 6.3, 'POLY', 0, '6SVPC220MV', 'Panasonic', 'C128504', (0.70, 0.55, 0.45), 'E', False,
     'REVIEW: D6.3xL6 does not match footprint CP_Elec_6.3x7.7; 15 mOhm ESR and total C_3V3 vs TPS7B86 COUT max need LDO stability review'),
]


def _num(s, table):
    m = re.fullmatch(r'([\d.]+)([A-Za-zµ]?)([\d]*)', s)
    if not m: return None
    a, u, b = m.groups()
    if u and u in table and b:   # 4k7 style
        return float(a + '.' + b) * table[u]
    if u in table: return float(a) * table[u]
    if u == '' and table is RMULT: return float(a)
    return None


def parse_r(value):
    v = value.split(' (')[0]
    t = v.split()
    if not t: return None
    r = _num(t[0], RMULT)
    if r is None: return None
    tol = next((float(x[:-1]) for x in t[1:] if re.fullmatch(r'[\d.]+%', x)), 5.0)
    pw = next((float(x[:-1]) for x in t[1:] if re.fullmatch(r'[\d.]+W', x)), 0.0)
    return dict(kind='R', val=r, tol=tol, power=pw)


def parse_c(value):
    v = value.split(' (')[0]
    t = v.split()
    if not t: return None
    m = re.fullmatch(r'([\d.]+)([pnuµm])F?', t[0])
    if not m: return None
    c = float(m.group(1)) * MULT[m.group(2)]
    volt = next((float(x[:-1]) for x in t[1:] if re.fullmatch(r'[\d.]+V', x)), None)
    diel = next((x.upper() for x in t[1:] if x.upper() in ('X7R', 'X7S', 'X5R', 'C0G', 'NP0', 'Y5V', 'X6S')), None)
    tol = next((float(x[:-1]) for x in t[1:] if re.fullmatch(r'[\d.]+%', x)), None)
    poly = 'polymer' in value.lower()
    return dict(kind='C', val=c, volt=volt, diel='C0G' if diel == 'NP0' else diel, tol=tol, poly=poly)


def rail_of(nets):
    """Highest known DC rail on a part's nets (V); None if any non-ground net is unknown and none is known."""
    known, unknown = [], False
    for n in nets:
        n = (n or '').lstrip('/')
        if n in ('GND', '') or n.startswith('unconnected'): continue
        if n == '+3V3' or n.startswith('+3V3'): known.append(3.3)
        elif n.startswith('+5V'): known.append(5.1)
        elif '24V' in n or n.startswith('RAIL_') or n.startswith('VIN'): known.append(30.0)   # 24 V nominal, +20 % / surge -> 50 V parts
        else: unknown = True
    if known: return max(known)
    return None if unknown else 0.0


def required_v_from_rail(rail_v):
    """MLCC voltage when the schematic value states none: >= 2x rail (DC-bias), standard steps; unknown rail -> 50 V."""
    if rail_v is None: return 50.0
    for step in (10, 16, 25, 50, 100):
        if step >= 2 * rail_v: return float(step)
    return 100.0


def match(value, fp, rail_v=None):
    """Return (row, reason). row is None when nothing in the catalog meets every requirement."""
    pm = PKG.search(fp); ce = CPEL.search(fp)
    fpn = fp.split(':')[-1]
    if pm and fpn.startswith('R_'):
        req = parse_r(value)
        if not req: return None, 'value not parseable as a resistor'
        pkg = pm.group(1)
        best = None
        for row in CAT:
            k, val, p, tol, volt, diel, pw, mpn, mfr, lcsc, price, src, ver, ev = row
            if k != 'R' or abs(val - req['val']) > 1e-9 * max(1, val) or p != pkg: continue
            if tol > req['tol'] or pw < req['power']: continue
            if not ver: return None, f'{mpn}: {ev}'
            return row, ev
        return None, f"no catalog part for {req['val']:g} ohm {req['tol']:g}% {pkg}" + (f" >= {req['power']} W" if req['power'] else '')
    if (pm and fpn.startswith('C_')) or ce:
        req = parse_c(value)
        if not req: return None, 'value not parseable as a capacitor'
        if ce:
            for row in CAT:
                k, val, p, tol, volt, diel, pw, mpn, mfr, lcsc, price, src, ver, ev = row
                if k != 'CPE' or abs(val - req['val']) > 1e-12: continue
                if req['volt'] and volt < req['volt']: continue
                if req['poly'] != (diel == 'POLY'): continue
                if p != ce.group(1):
                    return None, f'{mpn}: package {p} != footprint {ce.group(1)} - {ev}'
                if not ver: return None, f'{mpn}: {ev}'
                return row, ev
            return None, f"no electrolytic/polymer part for {value.split(' (')[0]} on {ce.group(1)}"
        pkg = pm.group(1)
        need_v = req['volt'] if req['volt'] is not None else required_v_from_rail(rail_v)
        for row in CAT:
            k, val, p, tol, volt, diel, pw, mpn, mfr, lcsc, price, src, ver, ev = row
            if k != 'C' or abs(val - req['val']) > req['val'] * 1e-6 or p != pkg: continue
            if volt < need_v: continue
            if req['diel']:
                if diel != req['diel']: continue
            elif diel not in ('X7R', 'X7S', 'C0G'): continue
            if req['tol'] is not None and tol > req['tol']: continue
            if not ver: return None, f'{mpn}: {ev}'
            return row, ev + ('' if req['volt'] is not None else f' [voltage unstated in value -> >= {need_v:g} V from rail {rail_v} V]')
        why = f"no catalog MLCC for {value.split(' (')[0]} {pkg}"
        if req['volt'] is None: why += f' (voltage unstated -> >= {need_v:g} V from rail {rail_v})'
        if req['diel'] is None: why += ' (dielectric unstated -> X7R/C0G required)'
        return None, why
    return 'NOT_PASSIVE', ''
