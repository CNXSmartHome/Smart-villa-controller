"""R8 Schematic A2 part database: value-key + footprint -> (MPN, Manufacturer, LCSC, unit price USD @5/@100/@500, price source).
Stock figures come from the JLCPCB parts DB (cdfer snapshot downloaded 2026-12-21 on the Mac).
Price source tags: L = LCSC listing seen 2026-12, B = JLC Basic-part price class, E = [ESTIMATE] (no live quote fetched).
Matching (RD-A8-BOM-REVIEW P0): passives -> passive_match.py attribute matching; other parts -> exact key or key + space
(word boundary). The old bare-prefix match ('10k' matched '10k 0.1%') is removed. Passive rows left in RULES are not used."""

# Passive (R/C) rows were moved to passive_match.CAT (attribute catalog).
# (value prefix, footprint substring or '', MPN, Mfr, LCSC, (p5, p100, p500), src, stock)
import passive_match

RULES = [
    # ---------- power path
    ('JFC1206-1450FS', '', 'JFC1206-1450FS', 'Shenzhen JDT Fuse', 'C136350', (0.08, 0.05, 0.04), 'E', None),
    ('JFC1206-1350FS', '', 'JFC1206-1350FS', 'Shenzhen JDT Fuse [VERIFY]', 'C136348', (0.08, 0.05, 0.04), 'E', None),
    ('0466.500NRHF', '', '0466.500NRHF', 'Littelfuse', 'C151133', (0.30, 0.22, 0.18), 'E', None),
    ('SMBJ33CA', '', 'SMBJ33CA', 'MDD', 'C114000', (0.06, 0.04, 0.03), 'E', 43410),
    ('SMBJ33A', '', 'SMBJ33A', 'RUILON', 'C10219', (0.06, 0.04, 0.03), 'E', None),
    ('SMBJ3V3', '', 'SMBJ3V3-E3/5B', 'Vishay', 'C1974754', (0.20, 0.14, 0.11), 'E', 2152),
    ('DMPH6050SSD', '', 'DMPH6050SSDQ-13', 'Diodes Inc.', 'C5273044', (0.70, 0.50, 0.4565), 'L', 1647),
    ('BZT52C12', '', 'BZT52C12S', 'Jiangsu Changjing', 'C14643', (0.02, 0.01, 0.01), 'E', 56974),
    ('LMR51610', '', 'LMR51610XDBVR', 'Texas Instruments', 'C20539658', (0.60, 0.42, 0.35), 'E', 7761),
    ('FNR6045S220MT', '', 'FNR6045S220MT', 'Changjiang Microelectronics', 'C168080', (0.10, 0.07, 0.06), 'E', None),
    ('TLV803S', '', 'TLV803SDBZR', 'Texas Instruments', 'C132016', (0.15, 0.10, 0.08), 'E', 51340),
    ('TPS3808G01', '', 'TPS3808G01DBVR', 'Texas Instruments', 'C19653', (0.50, 0.35, 0.30), 'E', 14904),
    # ---------- logic
    ('SN74LVC1G123DCTR', '', 'SN74LVC1G123DCTR', 'Texas Instruments', 'C123302', (0.30, 0.20, 0.16), 'E', 13260),
    ('74LVC1G11', '', 'SN74LVC1G11DBVR', 'Texas Instruments', 'C22046', (0.10, 0.07, 0.05), 'E', 11854),
    ('SN74LVC1G74DCTR', '', 'SN74LVC1G74DCTR', 'Texas Instruments', 'C840104', (0.20, 0.14, 0.11), 'E', 1148),   # ECO-PKG-1 (A13): DCT SSOP-8 0.65 mm
    ('74LVC1G74', '', 'SN74LVC1G74DCUR', 'Texas Instruments', 'C70285', (0.15, 0.10, 0.08), 'E', 10342),
    ('74LVC1G14', '', 'SN74LVC1G14DBVR', 'Texas Instruments', 'C7835', (0.06, 0.04, 0.03), 'E', 313290),
    ('74LVC1G32', '', 'SN74LVC1G32DBVR', 'Texas Instruments', 'C10096', (0.06, 0.04, 0.03), 'E', 139703),
    ('74LVC1G08', '', 'SN74LVC1G08DBVR', 'Texas Instruments', 'C7666', (0.06, 0.04, 0.03), 'E', 72536),
    ('SN74LVC1G10', '', 'SN74LVC1G10DBVR', 'Texas Instruments', 'C403721', (0.12, 0.08, 0.06), 'E', 1442),
    ('SN74LVC2G08DCTR', '', 'SN74LVC2G08DCTR', 'Texas Instruments', 'C352973', (0.10, 0.07, 0.05), 'E', 33524),
    ('74LVC08APW', '', '74LVC08APW,118', 'Nexperia', 'C6053', (0.15, 0.10, 0.08), 'E', 16818),
    ('74LVC1G02GW', '', '74LVC1G02GW,125', 'Nexperia', 'C353856', (0.12, 0.08, 0.06), 'E', 11642),   # A5 D-02, JLC DB 2026-12-21
    ('74LVC32APW', '', '74LVC32APW,118', 'Nexperia', 'C6087', (0.15, 0.10, 0.08), 'E', 24518),   # A4 ECO-2 OR tree; stock JLC 2026-12-21
    # ---------- drivers / interface
    ('TPS4H160BQPWPRQ1', '', 'TPS4H160BQPWPRQ1', 'Texas Instruments', 'C471053', (3.07, 2.60, 2.30), 'L', 8423),
    ('TPS26600', '', 'TPS26600PWPR', 'Texas Instruments', 'C544399', (1.60, 1.20, 1.00), 'E', 5992),
    ('THVD2410', '', 'THVD2410DR', 'Texas Instruments', 'C1849398', (1.10, 0.85, 0.75), 'E', 1088),
    ('TCA9555PWR', '', 'TCA9555PWR', 'Texas Instruments', 'C465732', (0.42, 0.33, 0.28), 'L', 34916),
    ('TCA6416APWR', '', 'TCA6416APWR', 'Texas Instruments', 'C130203', (0.80, 0.60, 0.50), 'E', 2447),
    ('PCF85063ATT', '', 'PCF85063ATT/AJ', 'NXP', 'C165608', (0.40, 0.30, 0.25), 'E', 6953),
    ('CJK08-327680720B20', '', 'CJK08-327680720B20', 'Jiangsu Changjing', 'C2875269', (0.15, 0.10, 0.08), 'E', 1052),
    ('ESP32-S3-WROOM-1-N8', '', 'ESP32-S3-WROOM-1-N8', 'Espressif', 'C2913198', (3.38, 3.10, 2.95), 'L', 4694),
    ('USBLC6-2SC6', '', 'USBLC6-2SC6', 'STMicroelectronics', 'C7519', (0.12, 0.08, 0.06), 'E', 32269),
    ('USB-C service', '', 'TYPE-C-31-M-12', 'Korean Hroparts Elec', 'C165948', (0.0975, 0.0975, 0.0975), 'E', 176205),  # A14-04: USB4105 NPTH-pad 0.194 mm < 0.25 rule; HRO land pattern 0.397 mm; LCSC 'from' price only
    ('MMBT3904', '', 'MMBT3904', 'Jiangsu Changjing', 'C20526', (0.01, 0.01, 0.005), 'B', None),
    ('2N7002', '', '2N7002', 'Jiangsu Changjing', 'C8545', (0.01, 0.01, 0.005), 'B', None),
    ('SS110', '', 'SS110-LTP', 'MCC', 'C85691', (0.05, 0.03, 0.025), 'E', 13652),
    ('SMAJ30CA', '', 'SMAJ30CA', 'MDD', 'C110043', (0.05, 0.03, 0.025), 'E', 47941),
    ('SMAJ30A', '', 'SMAJ30A', 'MDD', 'C113965', (0.05, 0.03, 0.025), 'E', None),
    ('1N4148WS', '', '1N4148WS', 'per LCSC (Basic)', 'C108805', (0.01, 0.005, 0.004), 'B', None),
    ('BAT54WS', '', 'BAT54WS', 'Changzhou Starsea', 'C168799', (0.03, 0.02, 0.015), 'E', 2898),
    ('LED', '', 'KT-0603R', 'Hubei KENTO', 'C2286', (0.01, 0.01, 0.005), 'B', None),
    ('PTC 0.2A', '', '1206L020/48NR', 'LUTE', 'C22446878', (0.15, 0.10, 0.08), 'E', None),
    ('PTC 0.1A', '', '1206L010/48NRT', 'LUTE', 'C28326712', (0.15, 0.10, 0.08), 'E', None),
    ('Series protection', '', 'TBD (V-7 open)', '-', '', (0.30, 0.20, 0.15), 'E', None),
    ('0.22F 5.5V supercap', '', 'DNP (not sourced, A2 §5)', '-', '', (0, 0, 0), 'E', None),
    # ---------- electromechanical
    ('RESET', '', 'TS-1187A-B-A-B', 'XKB', 'C318884', (0.02, 0.015, 0.01), 'B', None),
    ('BOOT/SET', '', 'TS-1187A-B-A-B', 'XKB', 'C318884', (0.02, 0.015, 0.01), 'B', None),
    ('SERVICE', '', 'TS-1187A-B-A-B', 'XKB', 'C318884', (0.02, 0.015, 0.01), 'B', None),
    ('RB TERM', '', 'DSIC04TSGET', 'Kingtek', 'C126850', (0.25, 0.18, 0.15), 'E', 734),
    ('FA TERM', '', 'DSIC04TSGET', 'Kingtek', 'C126850', (0.25, 0.18, 0.15), 'E', 734),
    ('FB TERM', '', 'DSIC04TSGET', 'Kingtek', 'C126850', (0.25, 0.18, 0.15), 'E', 734),
    # ---- T6 (A6): Phoenix PST pin strip (PCB) + PTDA double-connection plug. Price per set [ESTIMATE, no quote; Phoenix list ~ per position]
    # ---------- A8 KEFA two-level headers (RD-A8-07). Board-side codes from the JLC parts DB (Mac, 2026-12-21 snapshot);
    # 5.08 prices are [ESTIMATE] scaled from the 3.81-2*4P LCSC listing ($0.3846 @100) - live quote still required. Plug cost is in calc/bom_a8.py.
    ('J_PWR_AUX2 KF2', '', 'KF2EDGRH-5.08-2*2P', 'Cixi Kefa', 'C577720', (0.45, 0.32, 0.29), 'E', 97),
    ('J_OUT_DI KF2', '', 'KF2EDGRH-5.08-2*6P', 'Cixi Kefa', 'C577724', (0.95, 0.70, 0.62), 'E', 54),
    ('J_OUT56_AUX3 KF2', '', 'KF2EDGRH-5.08-2*3P', 'Cixi Kefa', 'C577721', (0.55, 0.40, 0.36), 'E', 54),
    ('J_PULSE_IR KF2', '', 'KF2EDGRH-3.81-2*4P', 'Cixi Kefa', 'C577686', (0.45, 0.3846, 0.3516), 'L', 956),
    ('J_RB KF2', '', 'KF2EDGRH-3.81-2*4P', 'Cixi Kefa', 'C577686', (0.45, 0.3846, 0.3516), 'L', 956),
    ('J_BUS2 KF2', '', 'KF2EDGRH-3.81-2*4P', 'Cixi Kefa', 'C577686', (0.45, 0.3846, 0.3516), 'L', 956),
    ('J_BUS3 KF2', '', 'KF2EDGRH-3.81-2*4P', 'Cixi Kefa', 'C577686', (0.45, 0.3846, 0.3516), 'L', 956),
    # ---------- A8 ECO-5R option B parts
    ('TPS7B8633QKVURQ1', '', 'TPS7B8633QKVURQ1', 'Texas Instruments', 'C2864823', (1.60, 1.20, 1.00), 'E', 30),
    ('TLV431BIDBZR', '', 'TLV431BIDBZR', 'Texas Instruments', 'C398375', (0.15, 0.10, 0.08), 'E', 14822),
    ('AO3401A', '', 'AO3401A', 'AOS', 'C15127', (0.03, 0.02, 0.015), 'B', 587250),
    ('AO3400A', '', 'AO3400A', 'AOS', 'C20917', (0.03, 0.02, 0.015), 'B', 757862),
    ('BZT52C5V1S', '', 'BZT52C5V1S-7-F', 'Diodes Inc.', 'C151348', (0.03, 0.02, 0.015), 'E', 61656),
    ('TPS3700DDCR', '', 'TPS3700DDCR', 'Texas Instruments', 'C33002', (0.80, 0.55, 0.45), 'E', 13527),
    ('J_PWR PST', '', 'PST 1,3/ 2-5,0 + PTDA 2,5/ 2-PH-5,0', 'Phoenix Contact', '', (2.6, 1.9, 1.6), 'E', None),
    ('J_OUT PST', '', 'PST 1,3/ 6-5,0 (1933228) + PTDA 2,5/ 6-PH-5,0 (1725549)', 'Phoenix Contact', '', (7.0, 5.2, 4.4), 'E', None),
    ('J_OUT56 PST', '', 'PST 1,3/ 3-5,0 + PTDA 2,5/ 3-PH-5,0', 'Phoenix Contact', '', (3.7, 2.7, 2.3), 'E', None),
    ('J_DI PST', '', 'PST 1,3/ 6-5,0 (1933228) + PTDA 2,5/ 6-PH-5,0 (1725549)', 'Phoenix Contact', '', (7.0, 5.2, 4.4), 'E', None),
    ('J_AUX2 PST', '', 'PST 1,3/ 2-5,0 + PTDA 2,5/ 2-PH-5,0', 'Phoenix Contact', '', (2.6, 1.9, 1.6), 'E', None),
    ('J_AUX3 PST', '', 'PST 1,3/ 2-5,0 + PTDA 2,5/ 2-PH-5,0', 'Phoenix Contact', '', (2.6, 1.9, 1.6), 'E', None),
    ('J_RB PST', '', 'PST 1,0/ 4-3,5 + PTDA 1,5/ 4-PH-3,5', 'Phoenix Contact', '', (4.0, 3.0, 2.5), 'E', None),
    ('J_BUS2 PST', '', 'PST 1,0/ 4-3,5 + PTDA 1,5/ 4-PH-3,5', 'Phoenix Contact', '', (4.0, 3.0, 2.5), 'E', None),
    ('J_BUS3 PST', '', 'PST 1,0/ 4-3,5 + PTDA 1,5/ 4-PH-3,5', 'Phoenix Contact', '', (4.0, 3.0, 2.5), 'E', None),
    ('J_PULSE PST', '', 'PST 1,0/ 3-3,5 + PTDA 1,5/ 3-PH-3,5', 'Phoenix Contact', '', (3.1, 2.3, 1.9), 'E', None),
    ('J_IR PST', '', 'PST 1,0/ 4-3,5 + PTDA 1,5/ 4-PH-3,5', 'Phoenix Contact', '', (4.0, 3.0, 2.5), 'E', None),
    ('TPS3700DDCR', '', 'TPS3700DDCR [VERIFY LCSC]', 'Texas Instruments', '', (0.9, 0.6, 0.5), 'E', None),
    ('SN74LVC2G14DCKR', '', 'SN74LVC2G14DCKR', 'Texas Instruments', 'C37361', (0.131, 0.093, 0.079), 'L', None),
    ('J_EXP', '', 'X5521WV-2X09-C46D46-1220', 'XFCN', 'C2764588', (0.10, 0.07, 0.06), 'E', None),
    ('J_BUS', '', 'WJ15EDGRC-3.81-04P-14-00A', 'Kangnex', 'C7245', (0.21, 0.16, 0.14), 'L', 77406),
    ('J_IR', '', 'WJ15EDGRC-3.81-04P-14-00A', 'Kangnex', 'C7245', (0.21, 0.16, 0.14), 'L', 77406),
    ('J_PULSE', '', 'WJ15EDGRC-3.81-03P-14-00A', 'Kangnex', 'C8406', (0.16, 0.12, 0.10), 'E', 77696),
    ('J_PWR', '', 'KF2EDGR-5.08-4P', 'Cixi Kefa', 'C441206', (0.25, 0.172, 0.15), 'L', 6952),
    ('J_RB', '', 'KF2EDGR-5.08-4P', 'Cixi Kefa', 'C441206', (0.25, 0.172, 0.15), 'L', 6952),
    ('J_OUT', '', 'DB128V-5.08-6P-GN-S', 'DORABO', 'C2915642', (0.35, 0.27, 0.24), 'L', 37256),
    ('J_DI', '', 'DB128V-5.08-6P-GN-S', 'DORABO', 'C2915642', (0.35, 0.27, 0.24), 'L', 37256),
    # A8 B2B-1 (board gap ~11 mm). Codes from JLC DB 2026-12-22; prices [ESTIMATE]; gold-gold mating; drawings [VERIFY] mating length
    ('J_B2B socket 2x36', '', '2044-2X36G00SA (2.54 mm 2x36 female, 8.5 mm, gold, square hole)', 'OPEN (maker not in listing)', 'C49569848', (1.20, 0.90, 0.80), 'E', 17),
    ('J_B2B header 2x36', '', 'X6521WV-2x36H-C60D30 (2.54 mm 2x36 male, 2.5 mm body, 6.0 mm mating, gold)', 'XKB', 'C2883970', (0.60, 0.42, 0.36), 'E', 983),
    ('J_B2B', '', 'TBD 2x20 2.54 mm board-to-board pair (stack height after 6M mockup) [VERIFY]', '', '', (0.60, 0.35, 0.28), 'E', None),
    ('J_AUX', '', 'KF2EDGR-5.08-2P (LCSC code TBD)', 'Cixi Kefa', '', (0.15, 0.10, 0.09), 'E', None),
    # ---------- passives (most specific first)
]


# Footprint -> package code that the MPN must carry (TI/Nexperia logic & supervisors). A family-stem match is only
# accepted when the MPN's package code agrees with the footprint, so '74LVC1G08' cannot land a DCK part on a DBV pad.
PKG_CODE = [('SOT-23-5', ('DBV',)), ('SOT-23-6', ('DBV', 'DDC', 'SC6')),  # GW = SOT353/SC-70-5, NOT SOT-23-5
            ('VSSOP-8_2.3x2', ('DCU',)), ('SSOP-8_2.95x2.8', ('DCT',)), ('SC-70-6', ('DCK',)),
            ('SOT-363', ('DCK',)), ('TSSOP-14', ('PW',)), ('TSSOP-24', ('PW',)), ('SOIC-8', ('DR', 'D,', 'SSD')),
            ('DDC', ('DDC',)), ('SOT-23-3', ('DBZ',))]


def _pkg_ok(mpn, fp):
    for sub, codes in PKG_CODE:
        if sub in fp:
            return any(c in mpn for c in codes)
    return True


def lookup_detail(value, fp, rail_v=None):
    """(dict|None, reason). Passives (R_/C_/CP_Elec footprints) go through passive_match (attribute matching:
    value, tolerance, package, voltage, dielectric, power) - RD-A8-BOM-REVIEW P0. Other parts: a rule key that is a
    part-number stem must be a prefix of the value's FIRST token (so it cannot reach into a rating suffix), a label key
    (contains a space) must prefix the value; the MPN's package code must agree with the footprint."""
    m, why = passive_match.match(value, fp, rail_v)
    if m is None:
        return None, why
    if m != 'NOT_PASSIVE':
        k, val, p, tol, volt, diel, pw, mpn, mfr, lcsc, price, src, ver, ev = m
        return dict(MPN=mpn, Manufacturer=mfr, LCSC=lcsc, price=price, src=src, stock=None), ev
    v = value.split(' (')[0]
    tok = v.split()[0] if v.split() else ''
    for key, fsub, mpn, mfr, lcsc, price, src, stock in RULES:
        if fsub and fsub not in fp: continue
        hit = v.startswith(key) if ' ' in key else tok.startswith(key)
        if not hit: continue
        if not _pkg_ok(mpn, fp):
            return None, f'rule {key}: MPN {mpn} package code does not match footprint {fp}'
        return dict(MPN=mpn, Manufacturer=mfr, LCSC=lcsc, price=price, src=src, stock=stock), 'rule ' + key
    return None, 'no rule'


def lookup(value, fp, rail_v=None):
    return lookup_detail(value, fp, rail_v)[0]
