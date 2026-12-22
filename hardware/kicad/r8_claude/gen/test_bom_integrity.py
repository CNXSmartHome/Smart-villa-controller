"""BOM integrity regression test (RD-A8-BOM-REVIEW P0).  Run:  python3 test_bom_integrity.py   (exit 0 = pass)

Guards against the defects the Independent Reviewer found on 688dd6d:
  * tolerance loss   ('10k 0.1%' resolved to a 1 % part C25804)
  * package loss     ('4.7k 0805' resolved to a 0603 part C23162)
  * dielectric loss  ('10uF 16V X7R' resolved to X5R C15850)
  * MPN/LCSC identity drift (C21120 listed with the wrong Samsung voltage code)
  * logic-family package drift ('74LVC1G..' stem landing a part of another package)
Checks: (1) known-bad cases, (2) catalog MPN codes decoded against catalog attributes, (3) every assigned passive line in the
generated A8 BOM meets the requirement parsed from its schematic value + footprint (+ netlist rail), (4) reviewer refs.
A pass here is a data-consistency result only: it is not a component qualification or a safety approval.
"""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import partdb, passive_match as pm
ROOT = os.path.abspath(os.path.join(HERE, '../../../..'))
BOM = os.path.join(ROOT, 'docs/svc100_din_r8/R8_SCH_A8_BOM.csv')
fails = []
def check(cond, msg):
    if not cond: fails.append(msg)

# ---------------------------------------------------------------- 1. known-bad cases
def mpn(v, fp, rail=None):
    m = partdb.lookup(v, fp, rail); return m['MPN'] if m else None
check(mpn('10k 0.1%', 'R_0603_1608Metric') not in ('0603WAF1002T5E', None), '10k 0.1% must resolve to a 0.1 % part')
check(pm.match('10k 0.1%', 'R_0603_1608Metric')[0][3] <= 0.1, '10k 0.1% tolerance')
check(mpn('4.7k 0805', 'R_0805_2012Metric') == '0805W8F4701T5E', '4.7k 0805 must be an 0805 part')
check(mpn('4.7k', 'R_0805_2012Metric') != '0603WAF4701T5E', 'no 0603 part on an 0805 pad')
check(mpn('10uF 16V X7R', 'C_0805_2012Metric') not in ('CL21A106KAYNNNE', None), '10uF X7R must not be X5R')
check(mpn('10uF 50V', 'C_1206_3216Metric') != 'CL31A106KBHNNNE', 'unstated dielectric must not resolve to X5R')
check(mpn('10uF', 'C_0805_2012Metric') is None, '10uF with no voltage and unknown rail must stay UNASSIGNED (>= 50 V rule)')
check(mpn('10uF', 'C_0805_2012Metric', 3.3) is not None, '10uF on a 3.3 V rail resolves (>= 10 V, X7R)')
check(mpn('100nF 100V', 'C_0603_1608Metric') is None, 'voltage above every catalog part must stay UNASSIGNED')
check(mpn('1nF X7R', 'C_0603_1608Metric') is None, 'stated dielectric must match exactly (C0G part is not X7R)')
check(mpn('13k 0.1%', 'R_0603_1608Metric') is None, 'a 1 % part must never fill a 0.1 % requirement')
check(mpn('560R 0805', 'R_0805_2012Metric') is None, 'RS-485 bias resistors stay blocked (ECO-9R)')
check(mpn('604R 1% 0805', 'R_0805_2012Metric') is None, 'RS-485 604R stays blocked (ECO-9R)')
check(mpn('220uF 6.3V polymer', 'CP_Elec_6.3x7.7') is None, 'C9 polymer stays unassigned until LDO COUT review')
check(partdb._pkg_ok('SN74LVC1G08DBVR', 'SOT-23-5') and not partdb._pkg_ok('74LVC1G02GW,125', 'SOT-23-5'), 'GW (SOT353) is not SOT-23-5')
check(not partdb._pkg_ok('SN74LVC2G14DCKR', 'SOT-23-6'), 'DCK is not SOT-23-6')

# ---------------------------------------------------------------- 2. catalog self-consistency (decode MPN codes)
SAM_SIZE = {'05': '0402', '10': '0603', '21': '0805', '31': '1206', '32': '1210'}
SAM_DIEL = {'A': 'X5R', 'B': 'X7R', 'C': 'C0G'}
SAM_V = {'R': 4.0, 'Q': 6.3, 'P': 10, 'O': 16, 'A': 25, 'L': 35, 'B': 50, 'C': 100}
TOL = {'B': 0.1, 'C': 0.25, 'D': 0.5, 'F': 1, 'G': 2, 'J': 5, 'K': 10, 'M': 20}
def cap3(code): return int(code[:2]) * 10 ** int(code[2]) * 1e-12
def ur_val(code):   # UNI-ROYAL 4-char: 3 digits + multiplier (0-9 / J=-1 / K=-2 / L=-3)
    e = {'J': -1, 'K': -2, 'L': -3}.get(code[3], None)
    return int(code[:3]) * 10 ** (int(code[3]) if e is None else e)
for row in pm.CAT:
    k, val, pkg, tol, volt, diel, pw, mp, mfr, lcsc, price, src, ver, ev = row
    tag = f'{mp} ({lcsc})'
    m = re.fullmatch(r'CL(\d\d)([ABC])(\d{3})([BCDFGJKM])([A-Z])\w+', mp)
    if m:
        check(SAM_SIZE[m.group(1)] == pkg, f'{tag}: size code vs package {pkg}')
        check(SAM_DIEL[m.group(2)] == diel, f'{tag}: dielectric code vs {diel}')
        check(abs(cap3(m.group(3)) - val) < val * 1e-6, f'{tag}: capacitance code')
        check(SAM_V[m.group(5)] == volt, f'{tag}: voltage code {m.group(5)} vs {volt} V')
        check(TOL[m.group(4)] == tol, f'{tag}: tolerance code')
    m = re.fullmatch(r'(0603)WA([F])(\d{3}[0-9JKL])T5E|(0805)W8([F])(\d{3}[0-9JKL])T5E|(1206)W4([F])(\d{3}[0-9JKL])T5E', mp)
    if m:
        g = [x for x in m.groups() if x]
        check(g[0] == pkg, f'{tag}: UNI-ROYAL size vs {pkg}')
        check(TOL[g[1]] == tol, f'{tag}: UNI-ROYAL tolerance')
        check(abs(ur_val(g[2]) - val) <= val * 1e-6, f'{tag}: UNI-ROYAL value code {g[2]} vs {val}')
    m = re.fullmatch(r'CC(0603|0805|1206)([KJM])R(X7R|X5R|NPO)(\d)BB(\d{3})', mp)
    if m:
        check(m.group(1) == pkg and TOL[m.group(2)] == tol and m.group(3) == diel, f'{tag}: YAGEO CC code')
        check({'5': 6.3, '6': 10, '7': 16, '8': 25, '9': 50}[m.group(4)] == volt, f'{tag}: YAGEO voltage digit')
        check(abs(cap3(m.group(5)) - val) < val * 1e-6, f'{tag}: YAGEO capacitance')
    m = re.fullmatch(r'(0603|0805|1206)(B|CG)(\d{3})([JK])(\d{3})NT', mp)
    if m:
        check(m.group(1) == pkg and {'B': 'X7R', 'CG': 'C0G'}[m.group(2)] == diel, f'{tag}: FH code')
        check(abs(cap3(m.group(3)) - val) < val * 1e-6, f'{tag}: FH capacitance')
        check(int(m.group(5)[:2]) * 10 ** int(m.group(5)[2]) == volt, f'{tag}: FH voltage code')
    m = re.fullmatch(r'RC(0603|0805|1206)([FJ])R-07(\d+)([RKM])(\d*)L', mp)
    if m:
        mult = {'R': 1, 'K': 1e3, 'M': 1e6}[m.group(4)]
        v = float(m.group(3) + ('.' + m.group(5) if m.group(5) else '')) * mult
        check(m.group(1) == pkg and TOL[m.group(2)] == tol and abs(v - val) < 1e-6 * max(v, 1), f'{tag}: YAGEO RC code')
    check(pkg in mp or not re.search(r'(0402|0603|0805|1206)', mp) or re.search(r'(0402|0603|0805|1206)', mp).group(1) == pkg
          or mp.startswith(('CL', 'EMK', 'TD03', 'PTFR', 'ARG', 'AC0', 'CS32', 'TC03', 'RMC')), f'{tag}: size in MPN vs {pkg}')

# ---------------------------------------------------------------- 3. generated BOM: every assigned passive meets its requirement
rows = list(csv.DictReader(open(BOM)))
catalog = {r[7]: r for r in pm.CAT}
for r in rows:
    fp = r['Footprint']; v = r['Value']
    if not (fp.startswith(('R_', 'C_', 'CP_Elec'))): continue
    if r['MPN'] == 'UNASSIGNED': continue
    row = catalog.get(r['MPN'])
    check(row is not None, f"{r['Board']}:{r['Ref']} {r['MPN']} not in attribute catalog")
    if not row: continue
    k, val, pkg, tol, volt, diel, pw, mp, mfr, lcsc, price, src, ver, ev = row
    check(ver, f"{r['Board']}:{r['Ref']} uses an unverified/blocked catalog row {mp}")
    check(r['LCSC'] == lcsc, f"{r['Board']}:{r['Ref']} LCSC {r['LCSC']} != catalog {lcsc}")
    pk = pm.PKG.search(fp); ce = pm.CPEL.search(fp)
    check((pk and pk.group(1) == pkg) or (ce and ce.group(1) == pkg), f"{r['Board']}:{r['Ref']} package {pkg} vs footprint {fp}")
    if fp.startswith('R_'):
        q = pm.parse_r(v); check(q and tol <= q['tol'] and pw >= q['power'] and abs(val - q['val']) < 1e-9 * max(1, val), f"{r['Board']}:{r['Ref']} R requirement {v}")
    elif fp.startswith('C_'):
        q = pm.parse_c(v); rail = float(r['RailV']) if r['RailV'] else None
        need = q['volt'] if q['volt'] is not None else pm.required_v_from_rail(rail)
        check(volt >= need, f"{r['Board']}:{r['Ref']} {mp} {volt} V < required {need} V ({v})")
        check(diel == q['diel'] if q['diel'] else diel in ('X7R', 'X7S', 'C0G'), f"{r['Board']}:{r['Ref']} dielectric {diel} for {v}")

# ---------------------------------------------------------------- 4. reviewer-named references (pwr board)
pwr = {r['Ref']: r for r in rows if r['Board'] == 'pwr'}
cpu = {r['Ref']: r for r in rows if r['Board'] == 'cpu'}
for ref in ('R9', 'R14'):
    if ref in pwr: check(pwr[ref]['LCSC'] != 'C25804', f'pwr:{ref} must not be C25804 (1 %)')
check(pwr['R12']['LCSC'] == 'C17673', 'pwr:R12 = C17673 (0805)')
check(pwr['C10']['LCSC'] != 'C15850', 'pwr:C10 must not be C15850 (X5R)')
check(pwr['C8']['LCSC'] == 'C28234', 'pwr:C8 = C28234')
check(pwr['C14']['LCSC'] == 'C163508', 'pwr:C14 = C163508')
check(pwr['C9']['MPN'] == 'UNASSIGNED', 'pwr:C9 stays UNASSIGNED pending LDO COUT review')
for ref in ('U21', 'U24'): check(pwr[ref]['LCSC'] == 'C37361', f'pwr:{ref} = C37361')
check(pwr['F1']['Manufacturer'] == 'Shenzhen JDT Fuse', 'pwr:F1 manufacturer = Shenzhen JDT Fuse (C136350)')
for ref, r in cpu.items():
    if r['Value'].startswith(('560R', '604R', '120R')): check(r['MPN'] == 'UNASSIGNED', f'cpu:{ref} RS-485 network must stay unapproved (ECO-9R)')

fails = [f for f in fails if f]
print(f'BOM integrity: {len(rows)} BOM lines, {len(pm.CAT)} catalog rows, {len(fails)} failure(s)')
for f in fails: print('FAIL', f)
sys.exit(1 if fails else 0)
