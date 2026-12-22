"""RD-A8-BOM-REVIEW §5 cost table + optimisation screening. Parts from R8_SCH_A8_BOM.csv (attribute-matched, this round).
Every non-parts line is [ESTIMATE] (no JLC / Thai printer / forwarder quote was requested: uploads need PO approval).
Levers listed are ones that keep every function, rating and safety feature; anything touching a restricted part is
marked 'focused review'. USD; THB at 34.5/USD [ASSUMPTION]."""
import csv, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
Q = (5, 100, 500, 1000)
rows = list(csv.DictReader(open(os.path.join(ROOT, 'docs/svc100_din_r8/R8_SCH_A8_BOM.csv'))))
THT = ('KF2EDGRH', '2044-2X36', 'X6521WV')
def fit(r, v): return r['SVC-100' if v == 100 else 'SVC-200'] == 'FIT'
PCB = (14.0, 3.20, 1.92, 1.70)            # PCB A + PCB B 4L ENIG [ESTIMATE] (bom_a8.py lines)
STACK = (0.40, 0.18, 0.12, 0.10)          # M3 standoffs + screws (standard parts)
SMT = (25.0, 3.60, 2.60, 2.30)            # JLC SMT both boards, setup amortised [ESTIMATE]
THT_ASSY = (3.0, 0.90, 0.60, 0.50)        # THT / selective solder of KEFA + B2B [ESTIMATE]
EXT_FEE = 3.0                              # JLC loading fee per unique extended part per order [ESTIMATE - VERIFY current JLC policy]
PLUGS = {100: (1.64, 1.24, 1.11, 1.03), 200: (2.44, 1.84, 1.66, 1.53)}   # KF2EDGKC plugs (bom_a8.out)
ENC_EVT = 9.0                              # Thai FDM print PETG/ASA, 2 parts + 4 M3 inserts, per unit at 5 pcs [ESTIMATE]
ENC_VOL = (9.0, 6.0, 4.5, 3.8)             # Thai print service (SLS/MJF or FDM farm) by qty [ESTIMATE]; mould decision >= 1000
SHIP = (60.0, 120.0, 300.0, 520.0)         # CN -> TH courier/forwarder per order, both boards [ESTIMATE]
V7 = {100: (0.30, 4.40), 200: (0.50, 6.60)}  # V-7 series protection range per unit (PTC .. TBU) [ESTIMATE], not in parts
PSU = (16.0, 13.0, 12.0, 11.5)             # external 24 V DIN PSU, separate
COIL = (9.0, 7.0, 6.5, 6.0)                # interface relay/contactor per channel, separate

def table(v, nch):
    sel_all = [r for r in rows if fit(r, v)]
    sel = [r for r in sel_all if not r['MPN'].startswith(('UNASSIGNED', 'TBD'))]   # unresolved refs are not costed
    smt = [r for r in sel if not r['MPN'].startswith(THT)]; tht = [r for r in sel if r['MPN'].startswith(THT)]
    ext = {r['MPN'] for r in sel if r['Src'] != 'B' and not r['MPN'].startswith(('UNASSIGNED', 'TBD')) and not r['MPN'].startswith(THT)}
    out = []
    for i, q in enumerate(Q):
        col = f'Unit@{q}'
        p_smt = sum(float(r[col]) for r in smt); p_tht = sum(float(r[col]) for r in tht)
        fee = EXT_FEE * len(ext) / q
        pcba = p_smt + p_tht + PCB[i] + STACK[i] + SMT[i] + THT_ASSY[i] + fee
        out.append(dict(q=q, smt=p_smt, tht=p_tht, pcb=PCB[i] + STACK[i], smta=SMT[i], thta=THT_ASSY[i], fee=fee, pcba=pcba,
                        plug=PLUGS[v][i], enc=ENC_VOL[i], ship=SHIP[i] / q, psu=PSU[i], coil=COIL[i] * nch))
    return out, len(ext), len(sel_all) - len(sel)

print('# A8 cost table (RD-A8-BOM-REVIEW). Parts = this round BOM; all other lines [ESTIMATE]. Not a quote.\n')
for v, nch in ((100, 4), (200, 6)):
    t, next_, una = table(v, nch)
    print(f'## SVC-{v} ({nch} CH) - {next_} unique extended/non-basic SMT parts; {una} FIT refs unresolved (UNASSIGNED or TBD, not costed)')
    print('| qty | SMT parts | THT parts | PCB A+B + stack | SMT assy | THT assy | ext. part fee | **PCBA** | plugs | enclosure (TH 3D print) | shipping CN->TH | **controller delivered** | V-7 range (not incl.) | ext. PSU | relays x%d |' % nch)
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for c in t:
        tot = c['pcba'] + c['plug'] + c['enc'] + c['ship']
        print(f"| {c['q']} | {c['smt']:.2f} | {c['tht']:.2f} | {c['pcb']:.2f} | {c['smta']:.2f} | {c['thta']:.2f} | {c['fee']:.2f} | **{c['pcba']:.2f}** | {c['plug']:.2f} | {c['enc']:.2f} | {c['ship']:.2f} | **{tot:.2f}** | +{V7[v][0]:.2f}..{V7[v][1]:.2f} | {c['psu']:.2f} | {c['coil']:.2f} |")
    print()

# ---------------- optimisation levers (screening, @100) ----------------
LEVERS = [
    # name, SVC-100 saving @100, SVC-200 saving @100, safety impact, status
    ('L1 Move non-critical passives to JLC Basic codes (same or better rating, CNX-RSC-001 §3) - cuts unique extended fee', 0.45, 0.45, 'none (ratings kept; test_bom_integrity must pass)', 'Candidate'),
    ('L2 Order >= 2 boards-sets per panel/order (fee + setup amortised); EVT buy 10 instead of 5', 0.0, 0.0, 'none', 'Candidate (affects @5 only: ~-40 %)'),
    ('L3 TPS4H160BQPWPRQ1 via Thai distributor consignment (DigiKey TH THB 63.31 @100 = ~$1.84 vs $2.60 booked)', 0.76, 1.52, 'none - same MPN (restricted part unchanged)', 'Candidate (consignment handling fee to quote)'),
    ('L4 PCB B area: 100 x 35.7 mm already minimum for B2B + ESP32 keep-out; no saving without architecture change', 0.0, 0.0, '-', 'Rejected (architecture freeze)'),
    ('L5 THVD2410 -> THVD2450 (higher stock, possibly lower price)', 0.0, 0.0, 'restricted part - focused review; EMI', 'Not Verified (price not read)'),
    ('L6 Thai enclosure: FDM farm at 100 instead of SLS (PETG/ASA, V-0 justification needed)', 1.5, 1.5, 'flammability rating must be justified (CNX-RSC-001 §8)', 'Candidate'),
    ('L7 Consolidate KEFA plugs/headers on one pitch where current allows (3.81 for <= 8 A lines)', 0.0, 0.0, 'current/creepage review per terminal', 'Not Verified'),
]
print('## Optimisation levers (screening @100, no function / rating / safety reduction)\n')
print('| lever | SVC-100 | SVC-200 | safety impact | status |')
print('|---|---|---|---|---|')
for n, a, b, s, st in LEVERS: print(f'| {n} | -${a:.2f} | -${b:.2f} | {s} | {st} |')
for v, nch in ((100, 4), (200, 6)):
    t, _, _ = table(v, nch); base = t[1]['pcba']
    save_pcba = sum(l[1 if v == 100 else 2] for l in LEVERS if 'enclosure' not in l[0].lower())
    lo, hi = base - save_pcba + V7[v][0], base - save_pcba + V7[v][1]
    tgt = (27, 30) if v == 100 else (33, 36)
    print(f'\nSVC-{v} PCBA @100: {base:.2f} now -> {base - save_pcba:.2f} with L1+L3 -> {lo:.2f}..{hi:.2f} incl. V-7 (PTC..TBU). '
          f'Target {tgt[0]}-{tgt[1]}: ' + ('within/below target' if hi <= tgt[1] else ('reachable only with V-7 option B (PTC)' if lo <= tgt[1] else 'NOT reached')) + '.')
print('\nPCBA at 500 pcs (from table) is the realistic basis for the target; @100 depends on L3 and V-7 option. Nothing here is a quote.')
