"""R8 Schematic A2 part database: value-key + footprint -> (MPN, Manufacturer, LCSC, unit price USD @5/@100/@500, price source).
Stock figures come from the JLCPCB parts DB (cdfer snapshot downloaded 2026-12-21 on the Mac).
Price source tags: L = LCSC listing seen 2026-12, B = JLC Basic-part price class, E = [ESTIMATE] (no live quote fetched).
Matching: first rule whose `key` is a prefix of the symbol value (case-sensitive) and whose fp-substring matches."""

# (value prefix, footprint substring or '', MPN, Mfr, LCSC, (p5, p100, p500), src, stock)
RULES = [
    # ---------- power path
    ('JFC1206-1450FS', '', 'JFC1206-1450FS', 'Brightking', 'C136350', (0.08, 0.05, 0.04), 'E', None),
    ('JFC1206-1350FS', '', 'JFC1206-1350FS', 'Brightking', 'C136348', (0.08, 0.05, 0.04), 'E', None),
    ('0466.500NRHF', '', '0466.500NRHF', 'Littelfuse', 'C151133', (0.30, 0.22, 0.18), 'E', None),
    ('SMBJ33CA', '', 'SMBJ33CA', 'Littelfuse-equiv (per LCSC)', 'C114000', (0.06, 0.04, 0.03), 'E', 43410),
    ('SMBJ33A', '', 'SMBJ33A', 'per LCSC', 'C10219', (0.06, 0.04, 0.03), 'E', None),
    ('SMBJ3V3', '', 'SMBJ3V3-E3/5B', 'Vishay', 'C1974754', (0.20, 0.14, 0.11), 'E', 2152),
    ('DMPH6050SSD', '', 'DMPH6050SSDQ-13', 'Diodes Inc.', 'C5273044', (0.70, 0.50, 0.4565), 'L', 1647),
    ('BZT52C12', '', 'BZT52C12S', 'per LCSC', 'C14643', (0.02, 0.01, 0.01), 'E', 56974),
    ('220uF 50V', '', 'VZH221M1HTR-1010', 'Lelon', 'C134819', (0.25, 0.18, 0.15), 'E', None),
    ('LMR51610', '', 'LMR51610XDBVR', 'Texas Instruments', 'C20539658', (0.60, 0.42, 0.35), 'E', 7761),
    ('FNR6045S220MT', '', 'FNR6045S220MT', 'Changjiang Microelectronics', 'C168080', (0.10, 0.07, 0.06), 'E', None),
    ('TLV803S', '', 'TLV803SDBZR', 'Texas Instruments', 'C132016', (0.15, 0.10, 0.08), 'E', 51340),
    ('TPS3808G01', '', 'TPS3808G01DBVR', 'Texas Instruments', 'C19653', (0.50, 0.35, 0.30), 'E', 14904),
    # ---------- logic
    ('SN74LVC1G123DCTR', '', 'SN74LVC1G123DCTR', 'Texas Instruments', 'C123302', (0.30, 0.20, 0.16), 'E', 13260),
    ('74LVC1G11', '', 'SN74LVC1G11DBVR', 'Texas Instruments', 'C22046', (0.10, 0.07, 0.05), 'E', 11854),
    ('74LVC1G74', '', 'SN74LVC1G74DCUR', 'Texas Instruments', 'C70285', (0.15, 0.10, 0.08), 'E', 10342),
    ('74LVC1G14', '', 'SN74LVC1G14DBVR', 'Texas Instruments', 'C434069', (0.06, 0.04, 0.03), 'E', 177741),
    ('74LVC1G32', '', 'SN74LVC1G32DBVR', 'Texas Instruments', 'C10096', (0.06, 0.04, 0.03), 'E', 139703),
    ('74LVC1G08', '', 'SN74LVC1G08DBVR', 'Texas Instruments', 'C19829660', (0.06, 0.04, 0.03), 'E', 14825),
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
    ('CJK08-327680720B20', '', 'CJK08-327680720B20', 'CJK', 'C2875269', (0.15, 0.10, 0.08), 'E', 1052),
    ('ESP32-S3-WROOM-1-N8', '', 'ESP32-S3-WROOM-1-N8', 'Espressif', 'C2913198', (3.38, 3.10, 2.95), 'L', 4694),
    ('USBLC6-2SC6', '', 'USBLC6-2SC6', 'STMicroelectronics', 'C7519', (0.12, 0.08, 0.06), 'E', 32269),
    ('USB-C service', '', 'USB4105-GF-A-060', 'GCT', 'C3025063', (0.60, 0.45, 0.38), 'E', 2994),
    ('MMBT3904', '', 'MMBT3904', 'CJ (Basic)', 'C20526', (0.01, 0.01, 0.005), 'B', None),
    ('2N7002', '', '2N7002', 'CJ (Basic)', 'C8545', (0.01, 0.01, 0.005), 'B', None),
    ('SS110', '', 'SS110-LTP', 'MCC', 'C85691', (0.05, 0.03, 0.025), 'E', 13652),
    ('SMAJ30CA', '', 'SMAJ30CA', 'per LCSC', 'C110043', (0.05, 0.03, 0.025), 'E', 47941),
    ('SMAJ30A', '', 'SMAJ30A', 'per LCSC', 'C113965', (0.05, 0.03, 0.025), 'E', None),
    ('1N4148WS', '', '1N4148WS', 'per LCSC (Basic)', 'C108805', (0.01, 0.005, 0.004), 'B', None),
    ('BAT54WS', '', 'BAT54WS', 'per LCSC', 'C168799', (0.03, 0.02, 0.015), 'E', 2898),
    ('LED', '', 'KT-0603R', 'Kingbright-type (Basic)', 'C2286', (0.01, 0.01, 0.005), 'B', None),
    ('PTC 0.2A', '', '1206L020/48NR', 'Littelfuse', 'C22446878', (0.15, 0.10, 0.08), 'E', None),
    ('PTC 0.1A', '', '1206L010/48NRT', 'Littelfuse', 'C28326712', (0.15, 0.10, 0.08), 'E', None),
    ('Series protection', '', 'TBD (V-7 open)', '-', '', (0.30, 0.20, 0.15), 'E', None),
    ('0.22F 5.5V supercap', '', 'DNP (not sourced, A2 §5)', '-', '', (0, 0, 0), 'E', None),
    # ---------- electromechanical
    ('RESET', '', 'TS-1187A-B-A-B', 'XKB', 'C318884', (0.02, 0.015, 0.01), 'B', None),
    ('BOOT/SET', '', 'TS-1187A-B-A-B', 'XKB', 'C318884', (0.02, 0.015, 0.01), 'B', None),
    ('SERVICE', '', 'TS-1187A-B-A-B', 'XKB', 'C318884', (0.02, 0.015, 0.01), 'B', None),
    ('RB TERM', '', 'DSIC04TSGET', 'Kingtek', 'C126850', (0.25, 0.18, 0.15), 'E', 734),
    ('FA TERM', '', 'DSIC04TSGET', 'Kingtek', 'C126850', (0.25, 0.18, 0.15), 'E', 734),
    ('FB TERM', '', 'DSIC04TSGET', 'Kingtek', 'C126850', (0.25, 0.18, 0.15), 'E', 734),
    ('J_EXP', '', 'X5521WV-2X09-C46D46-1220', 'XFCN', 'C2764588', (0.10, 0.07, 0.06), 'E', None),
    ('J_BUS', '', 'WJ15EDGRC-3.81-04P-14-00A', 'Kangnex', 'C7245', (0.21, 0.16, 0.14), 'L', 77406),
    ('J_IR', '', 'WJ15EDGRC-3.81-04P-14-00A', 'Kangnex', 'C7245', (0.21, 0.16, 0.14), 'L', 77406),
    ('J_PULSE', '', 'WJ15EDGRC-3.81-03P-14-00A', 'Kangnex', 'C8406', (0.16, 0.12, 0.10), 'E', 77696),
    ('J_PWR', '', 'KF2EDGR-5.08-4P', 'Cixi Kefa', 'C441206', (0.25, 0.172, 0.15), 'L', 6952),
    ('J_RB', '', 'KF2EDGR-5.08-4P', 'Cixi Kefa', 'C441206', (0.25, 0.172, 0.15), 'L', 6952),
    ('J_OUT', '', 'DB128V-5.08-6P-GN-S', 'DORABO', 'C2915642', (0.35, 0.27, 0.24), 'L', 37256),
    ('J_DI', '', 'DB128V-5.08-6P-GN-S', 'DORABO', 'C2915642', (0.35, 0.27, 0.24), 'L', 37256),
    ('J_B2B', '', 'TBD 2x20 2.54 mm board-to-board pair (stack height after 6M mockup) [VERIFY]', '', '', (0.60, 0.35, 0.28), 'E', None),
    ('J_AUX', '', 'KF2EDGR-5.08-2P (LCSC code TBD)', 'Cixi Kefa', '', (0.15, 0.10, 0.09), 'E', None),
    # ---------- passives (most specific first)
    ('604R', '', 'RC0805FR-07604RL', 'Yageo', 'C17777', (0.01, 0.005, 0.004), 'B', None),
    ('120R', '', 'RC0805FR-07120RL', 'Yageo', 'C17437', (0.01, 0.005, 0.004), 'B', None),
    ('499k', '', 'RC0603FR-07499KL', 'Yageo', 'C131054', (0.01, 0.005, 0.004), 'E', None),
    ('1M', '', '0603WAF1004T5E', 'UNI-ROYAL (Basic)', 'C22935', (0.005, 0.002, 0.001), 'B', None),
    ('100k', 'R_', '0603WAF1003T5E', 'UNI-ROYAL (Basic)', 'C25803', (0.005, 0.002, 0.001), 'B', None),
    ('360k', 'R_', 'RC0603FR-07360KL', 'Yageo', 'C137740', (0.01, 0.005, 0.004), 'E', 20237),
    ('430k', 'R_', 'RCA03430KFLF', 'Vishay', 'C22369634', (0.01, 0.005, 0.004), 'E', 23018),
    ('560R 0805', 'R_0805', 'RC0805FR-07560RL [VERIFY LCSC]', 'Yageo', '', (0.01, 0.005, 0.004), 'E', None),
    ('12k', 'R_', '0603WAF1202T5E', 'UNI-ROYAL (Basic)', 'C22790', (0.005, 0.002, 0.001), 'B', 1020565),
    ('39k', 'R_', '0603WAF3902T5E', 'UNI-ROYAL (Basic)', 'C23153', (0.005, 0.002, 0.001), 'B', 697678),
    ('0R', 'R_', '0603WAF0000T5E', 'UNI-ROYAL (Basic)', 'C21189', (0.005, 0.002, 0.001), 'B', 24128786),
    ('10k', 'R_', '0603WAF1002T5E', 'UNI-ROYAL (Basic)', 'C25804', (0.005, 0.002, 0.001), 'B', None),
    ('47k', 'R_', '0603WAF4702T5E', 'UNI-ROYAL (Basic)', 'C25819', (0.005, 0.002, 0.001), 'B', None),
    ('22k', 'R_', '0603WAF2202T5E', 'UNI-ROYAL (Basic)', 'C31850', (0.005, 0.002, 0.001), 'B', None),
    ('68k', 'R_', '0603WAF6802T5E', 'UNI-ROYAL (Basic)', 'C23231', (0.005, 0.002, 0.001), 'B', None),
    ('15k', 'R_', '0603WAF1502T5E', 'UNI-ROYAL (Basic)', 'C22809', (0.005, 0.002, 0.001), 'B', None),
    ('4.7k', 'R_', '0603WAF4701T5E', 'UNI-ROYAL (Basic)', 'C23162', (0.005, 0.002, 0.001), 'B', None),
    ('1.2k', 'R_', '0603WAF1201T5E', 'UNI-ROYAL (Basic)', 'C22765', (0.005, 0.002, 0.001), 'B', None),
    ('1k', 'R_', '0603WAF1001T5E', 'UNI-ROYAL (Basic)', 'C21190', (0.005, 0.002, 0.001), 'B', None),
    ('5.1k', 'R_', '0603WAF5101T5E', 'UNI-ROYAL (Basic)', 'C23186', (0.005, 0.002, 0.001), 'B', None),
    ('2.2k', 'R_', '0603WAF2201T5E', 'UNI-ROYAL (Basic)', 'C4190', (0.005, 0.002, 0.001), 'B', None),
    ('100R', 'R_', '0603WAF1000T5E', 'UNI-ROYAL (Basic)', 'C22775', (0.005, 0.002, 0.001), 'B', None),
    ('560R', 'R_', '0603WAF5600T5E', 'UNI-ROYAL (Basic)', 'C23204', (0.005, 0.002, 0.001), 'B', None),
    ('100pF C0G', 'C_0603', 'CL10C101JB8NNNC', 'Samsung (Basic)', 'C14858', (0.005, 0.002, 0.001), 'B', 3177165),
    ('10nF 50V X7R', 'C_0603', '0603B103K500NT', 'FH (Basic)', 'C57112', (0.005, 0.002, 0.001), 'B', 5976362),
    ('100nF 50V', 'C_0805', 'CL21B104KBCNNNC', 'Samsung (Basic)', 'C49678', (0.01, 0.005, 0.004), 'B', None),
    ('100nF', 'C_0603', 'CC0603KRX7R9BB104', 'Yageo (Basic)', 'C14663', (0.005, 0.002, 0.001), 'B', None),
    ('220nF', 'C_0603', 'CL10B224KO8NNNC', 'Samsung (Basic)', 'C21120', (0.005, 0.003, 0.002), 'B', None),
    ('22nF', 'C_0603', 'CL10B223KB8NNNC', 'Samsung (Basic)', 'C21122', (0.005, 0.003, 0.002), 'B', None),
    ('1uF 50V', '', 'CL21B105KBFNNNE', 'Samsung', 'C28323', (0.02, 0.01, 0.008), 'E', None),
    ('1uF', 'C_0603', 'CL10A105KB8NNNC', 'Samsung (Basic)', 'C15849', (0.005, 0.003, 0.002), 'B', None),
    ('10uF 50V', 'C_1206', 'CL31A106KBHNNNE', 'Samsung', 'C105175', (0.10, 0.06, 0.05), 'E', None),
    ('10uF', 'C_0805', 'CL21A106KAYNNNE', 'Samsung (Basic)', 'C15850', (0.01, 0.006, 0.005), 'B', None),
    ('22uF 16V', 'C_1206', 'CL31A226KOHNNNE', 'Samsung', 'C105480', (0.05, 0.03, 0.025), 'E', None),
]


def lookup(value, fp):
    v = value.split(' (')[0]
    for key, fsub, mpn, mfr, lcsc, price, src, stock in RULES:
        if (v.startswith(key) or value.startswith(key)) and (not fsub or fsub in fp):
            return dict(MPN=mpn, Manufacturer=mfr, LCSC=lcsc, price=price, src=src, stock=stock)
    return None
