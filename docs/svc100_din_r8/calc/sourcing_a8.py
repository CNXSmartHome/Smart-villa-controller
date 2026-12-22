"""Sourcing BOM v1 (PO Design-for-Sourcing decision 2026-12-22). Data: R8_SCH_A8_BOM.csv (A8 netlists) + JLC parts DB lookups
on the PO Mac (KiCad MCP, 2026-12-22) + web checks (LCSC, DigiKey Thailand). Lead times and MOQ are [ESTIMATE] unless a source is named."""
import csv, collections, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT, 'R8_SCH_A8_BOM.csv'))))
# JLC DB stock 2026-12-22 (Mac KiCad MCP get_jlcpcb_part / search). None = not in JLC DB.
JLC = {'C2913198': 4694, 'C471053': 8423, 'C544399': 5992, 'C20539658': 7761, 'C1849398': 1088, 'C465732': 34916, 'C5273044': None,
       'C3025063': 2994, 'C2864823': 30, 'C398375': 14822, 'C33002': 13527, 'C15127': 587250, 'C20917': 757862, 'C151348': 61656,
       'C577720': 97, 'C577721': 54, 'C577724': 54, 'C577686': 956, 'C49569848': 17, 'C2883970': 983, 'C70285': 10342, 'C123302': 13260,
       'C19829660': 14825, 'C22046': 11854, 'C10096': 139703, 'C434069': 177741, 'C19653': 14904, 'C6053': 16818, 'C6087': 24518,
       'C352973': 33524, 'C132016': 51340, 'C165608': 6953, 'C353856': 11642, 'C168080': 13972, 'C134819': 59825, 'C126850': 734}
# Second source per critical MPN. status: SAME-FP = drop-in on the same footprint (pin-compatible per datasheet family);
# REVIEW = needs electrical/mechanical review before use (PO rule 6); DIST = same MPN from a second distributor.
SECOND = {
 'ESP32-S3-WROOM-1-N8': ('ESP32-S3-WROOM-1-N8 via DigiKey Thailand (THB pricing, 8 wk mfr lead time) / ESP32-S3-WROOM-1-N8R2 (LCSC)', 'DIST + SAME-FP (N8R2 adds PSRAM; GPIO35-37 reserved)'),
 'TPS4H160BQPWPRQ1': ('same MPN via DigiKey Thailand (in stock, THB) / LCSC', 'DIST only - no pin-compatible second manufacturer found; single-manufacturer risk'),
 'TPS26600PWPR': ('TPS26602PWPR C2872872 (JLC 235) / TPS26600 via DigiKey TH', 'SAME-FP family variant - MODE behaviour differs, REVIEW'),
 'TPS7B8633QKVURQ1': ('TLS850D0TAV33 (Infineon, TO-252-5, 500 mA, 40 V) [VERIFY pinout] / same MPN via DigiKey TH', 'REVIEW - JLC stock only 30'),
 'LMR51610XDBVR': ('same MPN via DigiKey TH; pin-compatible SOT-23-6 60 V 1 A buck alternative [TO FIND]', 'DIST; alternative REVIEW'),
 'THVD2410DR': ('THVD2450DR C2672621 (JLC 27,946) - same family, same SOIC-8 pinout, ±70 V bus fault', 'SAME-FP (faster slew: EMC REVIEW)'),
 'TCA9555PWR': ('PCA9555PW,118 C128392 (NXP, JLC 15,615) / PCA9555PWR C2864778', 'SAME-FP (pin-compatible 16-bit I2C expander)'),
 'TPS3700DDCR': ('TLV6700DDCR C2868382 (JLC 1,239) - same pinout window comparator', 'SAME-FP, thresholds REVIEW'),
 'TPS3808G01DBVR': ('TPS3808G01DBVRQ1 / via DigiKey TH', 'DIST + automotive variant'),
 'DMPH6050SSDQ-13': ('same MPN via DigiKey (in stock ~2,300, 12 wk mfr lead time; LCSC C5273044 listed but NOT in the JLC assembly DB); 60 V dual P-ch SO-8 alternative [TO FIND]', 'SUPPLY RISK - JLC cannot place it from stock; consign or substitute after REVIEW'),
 'SN74LVC1G74DCUR': ('74LVC1G74DC (Nexperia, VSSOP-8)', 'SAME-FP multi-vendor logic'),
 'SN74LVC1G123DCTR': ('74LVC1G123DC (Nexperia)', 'SAME-FP multi-vendor logic'),
 'SN74LVC1G08DBVR': ('SN74LVC1G08DBVR (TI) / 74LVC1G08GV (Nexperia)', 'SAME-FP multi-vendor logic'),
 'SN74LVC1G11DBVR': ('74LVC1G11GV (Nexperia)', 'SAME-FP multi-vendor logic'),
 'SN74LVC1G32DBVR': ('74LVC1G32GV (Nexperia)', 'SAME-FP multi-vendor logic'),
 'SN74LVC1G14DBVR': ('SN74LVC1G14DBVR (TI) / 74LVC1G14GV (Nexperia)', 'SAME-FP multi-vendor logic'),
 '74LVC08APW,118': ('SN74LVC08APWR (TI)', 'SAME-FP'), '74LVC32APW,118': ('SN74LVC32APWR (TI)', 'SAME-FP'),
 'SN74LVC2G08DCTR': ('74LVC2G08DC (Nexperia)', 'SAME-FP'), '74LVC1G02GW,125': ('SN74LVC1G02DCKR (TI)', 'SAME-FP'),
 'TLV803SDBZR': ('TLV803SDBZRQ1 / MAX803S-class equivalents [VERIFY threshold]', 'REVIEW'),
 'TLV431BIDBZR': ('TLV431BIDBZR-TP C48586699 (MCC)', 'SAME-FP, Vref tolerance REVIEW'),
 'AO3401A': ('AO3401A-HXY C22367235 / JSM C18189250', 'SAME-FP'), 'AO3400A': ('AO3400A-MS C19632011 / C21713968', 'SAME-FP'),
 'PCF85063ATT/AJ': ('same MPN via DigiKey TH', 'DIST'),
 'USB4105-GF-A-060': ('USB4105-GF-A via DigiKey TH', 'DIST (other USB-C 16P parts need a new footprint: REVIEW)'),
 'KF2EDGRH-5.08-2*2P': ('Phoenix T6 PST (A7 fallback) / DEGSON 2EDGRH-5.08 [VERIFY dims]', 'REVIEW - KEFA 5.08 stock 54-97 = supply risk >5 units'),
 'KF2EDGRH-5.08-2*6P': ('as above', 'REVIEW'), 'KF2EDGRH-5.08-2*3P': ('as above', 'REVIEW'),
 'KF2EDGRH-3.81-2*4P': ('DEGSON 2EDGRH-3.81 [VERIFY dims] / Phoenix T6', 'REVIEW'),
 '2044-2X36G00SA (2.54 mm 2x36 female, 8.5 mm, gold, square hole)': ('any 2.54 mm 2x36 8.5 mm gold square-hole socket (many CN makers) / cut 2x40', 'SAME-FP - generic; JLC stock 17'),
 'X6521WV-2x36H-C60D30 (2.54 mm 2x36 male, 2.5 mm body, 6.0 mm mating, gold)': ('Amphenol 861400722YO10LF C464661 / generic 2x36 gold', 'SAME-FP'),
 'FNR6045S220MT': ('22 uH 6x6 shielded >= 2 A (Sunlord SWPA6045S220MT class)', 'SAME-FP, Isat REVIEW'),
 'VZH221M1HTR-1010': ('220 uF 50 V 10x10 105 C 5000 h (Rubycon/Panasonic equivalents)', 'SAME-FP'),
}
CRIT = set(SECOND)
g = collections.OrderedDict()
for r in rows:
    k = r['MPN'] or 'UNASSIGNED'
    e = g.setdefault(k, dict(val=r['Value'], fp=r['Footprint'], lcsc=r['LCSC'], q100=0, q200=0, p=[r['Unit@5'], r['Unit@100'], r['Unit@500'], r['Unit@1000']], src=r['Src']))
    e['q100'] += r['SVC-100'] == 'FIT'; e['q200'] += r['SVC-200'] == 'FIT'
out = os.path.join(ROOT, 'R8_A8_SOURCING_BOM.csv')
cols = ['Critical', 'MPN', 'Description', 'Footprint', 'Qty SVC-100', 'Qty SVC-200', 'Primary supplier', 'LCSC', 'JLC stock 2026-12-22', 'MOQ (LCSC cut tape)',
        'Lead time [ESTIMATE]', 'Unit@5 USD', 'Unit@100', 'Unit@500', 'Unit@1000', 'Price source', 'Second source', 'Second-source status', 'Thai channel',
        'Ready@5', 'Ready@100', 'Ready@500', 'Ready@1000']
def ready(stock, q, n):
    if q == 0: return '-'
    if stock is None: return 'NO (not in JLC DB)'
    if stock == '?': return 'check'
    return 'yes' if stock >= q * n else f'NO ({stock} < {q*n})'
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(cols)
    for k, e in g.items():
        st = JLC.get(e['lcsc'], '?') if e['lcsc'] else ('?' if k != 'UNASSIGNED' else None)
        if e['lcsc'] == 'C5273044': st = None
        q = max(e['q100'], e['q200'])
        s2 = SECOND.get(k, ('multi-vendor generic passive / discrete (Samsung, Yageo, UniOhm, ...)' if e['src'] == 'B' or 'R_' in e['fp'] or 'C_' in e['fp'] else '[TO FIND]', 'SAME-FP generic' if (e['src'] == 'B' or 'R_' in e['fp'] or 'C_' in e['fp']) else 'OPEN'))
        w.writerow(['Y' if k in CRIT else '', k, e['val'][:70], e['fp'], e['q100'], e['q200'], 'LCSC / JLCPCB assembly' if e['lcsc'] else 'TBD',
                    e['lcsc'], '' if st == '?' else ('not in DB' if st is None else st), '1' if e['lcsc'] else '',
                    'in stock: 1-3 d ship + 5-10 d to TH' if isinstance(st, int) and st > 0 else ('consign / 8-12 wk mfr' if k in CRIT else ''),
                    *e['p'], 'partdb (LCSC/estimate)', s2[0], s2[1], 'DigiKey Thailand (digikey.co.th, THB) for semis; local TH shops for passives [VERIFY]',
                    *[ready(st, q, n) for n in (5, 100, 500, 1000)]])
crit = [k for k in g if k in CRIT]
print('lines', len(g), 'critical', len(crit))
for k in crit:
    e = g[k]; st = None if e['lcsc'] == 'C5273044' else JLC.get(e['lcsc'], '?'); q = max(e['q100'], e['q200'])
    print(f"{k[:40]:40s} q={q} stock={st} 5:{ready(st,q,5)} 100:{ready(st,q,100)} 500:{ready(st,q,500)} 1000:{ready(st,q,1000)}")
