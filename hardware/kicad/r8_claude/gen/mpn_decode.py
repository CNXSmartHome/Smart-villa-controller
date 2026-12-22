"""Independent MPN code decoder for chip resistors and MLCCs (IR-BOM-01 'independent identity validation').
Decodes the attributes a manufacturer encodes in the part number. It does NOT read passive_match.CAT or the BOM, so it
can disagree with both. Returns None when the series is not known (the caller then relies on the listing record).
Families: Samsung CL, YAGEO CC/RC/AC/RT, Uni-Royal xxxxWAF/W8F/W4F + TC03, FH 0603B/CG + TD03, Taiyo EMK/UMK/MSASU,
RESI PTFR, Viking ARG03, TyoHM RMC, Samwha CS."""
import re
TOL = {'A': 0.05, 'B': 0.1, 'C': 0.25, 'D': 0.5, 'F': 1.0, 'G': 2.0, 'J': 5.0, 'K': 10.0, 'M': 20.0}
SIZE_EIA = {'05': '0402', '10': '0603', '21': '0805', '31': '1206', '32': '1210'}
SIZE_MET = {'1005': '0402', '1608': '0603', '2012': '0805', '3216': '1206', '3225': '1210'}
SAM_DIEL = {'A': 'X5R', 'B': 'X7R', 'C': 'C0G', 'F': 'Y5V'}
SAM_V = {'R': 4.0, 'Q': 6.3, 'P': 10.0, 'O': 16.0, 'A': 25.0, 'L': 35.0, 'B': 50.0, 'C': 100.0}
YAG_V = {'5': 6.3, '6': 10.0, '7': 16.0, '8': 25.0, '9': 50.0, '0': 100.0}


def cap3(c):   # '104' -> 100 nF
    return int(c[:2]) * 10 ** int(c[2]) * 1e-12


def r_code(c):   # resistance codes: '1002' (4-digit E96), '10K0', '13K', '360K', '4993', '1R00', '100K' (UR K=x0.01)
    m = re.fullmatch(r'(\d+)([RKM])(\d*)', c)
    if m:
        return float(m.group(1) + ('.' + m.group(3) if m.group(3) else '')) * {'R': 1, 'K': 1e3, 'M': 1e6}[m.group(2)]
    if re.fullmatch(r'\d{4}', c):
        return int(c[:3]) * 10 ** int(c[3])
    return None


def ur_code(c):   # Uni-Royal 4 chars: 3 digits + multiplier digit or J/K/L (10^-1..-3)
    e = {'J': -1, 'K': -2, 'L': -3}.get(c[3])
    return int(c[:3]) * 10 ** (int(c[3]) if e is None else e)


def decode(mpn):
    """dict(kind, value, pkg, tol, volt?, diel?) or None."""
    m = re.fullmatch(r'CL(\d\d)([ABCF])(\d{3})([BCDFJKM])([A-Z])\w+', mpn)
    if m:
        return dict(kind='C', value=cap3(m.group(3)), pkg=SIZE_EIA[m.group(1)], diel=SAM_DIEL[m.group(2)], tol=TOL[m.group(4)], volt=SAM_V[m.group(5)])
    m = re.fullmatch(r'CC(0402|0603|0805|1206)([JKM])([RK])(X7R|X5R|NPO)(\d)BB(\d{3})', mpn)
    if m:
        return dict(kind='C', value=cap3(m.group(6)), pkg=m.group(1), diel='C0G' if m.group(4) == 'NPO' else m.group(4), tol=TOL[m.group(2)], volt=YAG_V[m.group(5)])
    m = re.fullmatch(r'(0402|0603|0805|1206)(B|CG|N|X)(\d{3})([JKM])(\d{3})[NC]T', mpn)
    if m:
        return dict(kind='C', value=cap3(m.group(3)), pkg=m.group(1), diel={'B': 'X7R', 'CG': 'C0G', 'N': 'X5R', 'X': 'X5R'}[m.group(2)], tol=TOL[m.group(4)],
                    volt=float(int(m.group(5)[:2]) * 10 ** int(m.group(5)[2])))
    m = re.fullmatch(r'CS(\d{4})(X7R|X5R|C0G)(\d{3})([JKM])(\d{3})\w*', mpn)
    if m:
        return dict(kind='C', value=cap3(m.group(3)), pkg=SIZE_MET[m.group(1)], diel=m.group(2), tol=TOL[m.group(4)], volt=float(int(m.group(5)[:2]) * 10 ** int(m.group(5)[2])))
    m = re.fullmatch(r'([EUT])MK(105|107|212|316)([AB]?)B7(\d{3})([KM])\w+', mpn)      # Taiyo (B7 = X7R)
    if m:
        return dict(kind='C', value=cap3(m.group(4)), pkg={'105': '0402', '107': '0603', '212': '0805', '316': '1206'}[m.group(2)], diel='X7R',
                    tol=TOL[m.group(5)], volt={'E': 16.0, 'U': 50.0, 'T': 25.0}[m.group(1)])
    m = re.fullmatch(r'MSASU(16|21|31)\w*?(B|C)(5|7)(\d{3})([KM])\w+', mpn)          # Taiyo MSAS: B5 = X5R, B7 = X7R
    if m:
        return dict(kind='C', value=cap3(m.group(4)), pkg={'16': '0603', '21': '0805', '31': '1206'}[m.group(1)], diel='X5R' if m.group(3) == '5' else 'X7R', tol=TOL[m.group(5)])
    m = re.fullmatch(r'(0402|0603|0805|1206)W(A|8|4)F(\d{3}[0-9JKL])T5E', mpn)       # Uni-Royal
    if m:
        return dict(kind='R', value=ur_code(m.group(3)), pkg=m.group(1), tol=1.0)
    m = re.fullmatch(r'TC03(\d\d)([BDF])(\d{4})T5E', mpn)
    if m:
        return dict(kind='R', value=r_code(m.group(3)), pkg='0603', tol=TOL[m.group(2)])
    m = re.fullmatch(r'(RC|AC|RT)(0402|0603|0805|1206)([BDFJ])R([A-Z])?-?\d\d(\d+[RKM]\d*)L', mpn)   # YAGEO
    if m:
        return dict(kind='R', value=r_code(m.group(5)), pkg=m.group(2), tol=TOL[m.group(3)])
    m = re.fullmatch(r'TD03([A-Z])(\d{4})([BDF])T', mpn)                            # FH thin film
    if m:
        return dict(kind='R', value=r_code(m.group(2)), pkg='0603', tol=TOL[m.group(3)])
    m = re.fullmatch(r'PTFR(0402|0603|0805)([BDF])(\d+[RKM]\d*)P\d', mpn)           # RESI
    if m:
        return dict(kind='R', value=r_code(m.group(3)), pkg=m.group(1), tol=TOL[m.group(2)])
    m = re.fullmatch(r'ARG(02|03|05)([BDF])T[A-Z](\d{4})', mpn)                       # Viking
    if m:
        return dict(kind='R', value=r_code(m.group(3)), pkg={'02': '0402', '03': '0603', '05': '0805'}[m.group(1)], tol=TOL[m.group(2)])
    m = re.fullmatch(r'RMC(0402|0603|0805)(\d+[RKM]\d*)(\d+(?:\.\d+)?)%N', mpn)        # TyoHM
    if m:
        return dict(kind='R', value=r_code(m.group(2)), pkg=m.group(1), tol=float(m.group(3)))
    return None
