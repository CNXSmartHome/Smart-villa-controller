"""RD-A8-BOM-REVIEW deliverables: R8_APPROVED_VENDOR_LIST.csv and R8_COMPONENT_ALTERNATIVES.csv.
Sources: (W) WebSearch reads of LCSC / JLCPCB / DigiKey / TI pages on 2026-12-22; (J) JLC parts-DB snapshot read on the
Mac 2026-12-22 (KiCad MCP get_jlcpcb_part); (C) gen/passive_match.CAT evidence strings. Status per CNX-RSC-001 §7.
'Verified' = documents match the requirement; it is NOT a bench qualification. MOQ / lead time: listing value or 'n/r'
(not read). Prices USD unless stated. Not a quote."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'hardware/kicad/r8_claude/gen')); import passive_match as pm
D = '2026-12-22'
L = lambda c: f'https://www.lcsc.com/product-detail/{c}.html'
J = lambda c: f'https://jlcpcb.com/partdetail/{c}'
# item, refs/function, safety-critical, primary MPN, mfr, supplier, LCSC, stock, price@100, MOQ, lead, status, evidence, src
AVL = [
 ('MCU module', 'cpu U1 ESP32-S3', 'no', 'ESP32-S3-WROOM-1-N8', 'Espressif', 'LCSC/JLC; DigiKey TH', 'C2913198', 4694, '', 'n/r', 'n/r', 'Verified', J('C2913198'), 'J'),
 ('Hi-side switch 4ch', 'pwr outputs', 'YES (restricted)', 'TPS4H160BQPWPRQ1', 'TI', 'LCSC/JLC; DigiKey TH (6,700 pcs, THB 63.31 @100)', 'C471053', 8423, '', 'n/r', 'n/r', 'Verified', J('C471053'), 'J'),
 ('eFuse', 'pwr U48 RB supply', 'YES (restricted)', 'TPS26600PWPR', 'TI', 'LCSC/JLC', 'C544399', 5992, '', 'n/r', 'n/r', 'Verified', J('C544399'), 'J'),
 ('Buck 24->5 V', 'pwr U1', 'yes (OVP chain)', 'LMR51610XDBVR', 'TI', 'LCSC/JLC', 'C20539658', 7761, '', 'n/r', 'n/r', 'Verified', J('C20539658'), 'J'),
 ('LDO 3.3 V 40 V-in', 'pwr U2', 'yes (OVP chain)', 'TPS7B8633QKVURQ1', 'TI', 'LCSC/JLC (30 pcs); DigiKey HK 4,688', 'C2864823', 30, '', 'n/r', 'n/r', 'Candidate (stock risk R100)', J('C2864823'), 'J/W'),
 ('RS-485 transceiver', 'cpu U4/U5/U6', 'YES (restricted)', 'THVD2410DR', 'TI', 'LCSC/JLC', 'C1849398', 1088, '', 'n/r', 'n/r', 'Verified (stock R100 ok for SVC-100 x3, tight x500)', J('C1849398'), 'J'),
 ('IO expander', 'pwr U46/U47', 'no', 'TCA9555PWR', 'TI', 'LCSC/JLC', 'C465732', 34916, '', 'n/r', 'n/r', 'Verified', J('C465732'), 'J'),
 ('Shunt ref', 'pwr OVP clamp', 'yes (OVP)', 'TLV431BIDBZR', 'TI', 'LCSC/JLC', 'C398375', 14822, '', 'n/r', 'n/r', 'Verified', J('C398375'), 'J'),
 ('Window supervisor', 'pwr U4/U8', 'YES (restricted)', 'TPS3700DDCR', 'TI', 'LCSC/JLC', 'C33002', 13527, '', 'n/r', 'n/r', 'Verified', J('C33002'), 'J'),
 ('Supervisor', 'pwr U7/U32/U33', 'YES (restricted)', 'TPS3808G01DBVR', 'TI', 'LCSC/JLC', 'C19653', 14904, '', 'n/r', 'n/r', 'Verified', J('C19653'), 'J'),
 ('Reset supervisor', 'pwr U6', 'yes', 'TLV803SDBZR', 'TI', 'LCSC/JLC', 'C132016', 51340, '', 'n/r', 'n/r', 'Verified', J('C132016'), 'J'),
 ('Dual P-MOSFET 60 V', 'pwr Q1/Q5/Q7 rev-pol + rail switch', 'YES (rail switch)', 'DMPH6050SSDQ-13', 'Diodes', 'LCSC 17,210 (MOQ 1); DigiKey ~2,1xx-2,329 (EUR 0.628 @100); Future 0 (MOQ 2,500); NOT in JLC assembly DB', 'C5273044', 17210, '~0.68 (DigiKey EUR 0.628)', '1 (LCSC) / 1 (DigiKey CT)', '40 wk (mfr, DigiKey/Future)', 'Verified identity - kept for EVT; consignment/JLC global-sourcing feasibility OPEN; quote OPEN', L('C5273044'), 'J/W'),
 ('P-MOSFET', 'pwr crowbar/OVP', 'yes (OVP)', 'AO3401A', 'AOS', 'LCSC/JLC', 'C15127', 587250, '', 'n/r', 'n/r', 'Verified', J('C15127'), 'J'),
 ('N-MOSFET', 'pwr crowbar/OVP', 'yes (OVP)', 'AO3400A', 'AOS', 'LCSC/JLC', 'C20917', 757862, '', 'n/r', 'n/r', 'Verified', J('C20917'), 'J'),
 ('Zener 5.1 V', 'pwr +5V_LATCH', 'yes (latch supply)', 'BZT52C5V1S-7-F', 'Diodes', 'LCSC/JLC', 'C151348', 61656, '', 'n/r', 'n/r', 'Verified', J('C151348'), 'J'),
 ('D flip-flop', 'pwr SFL / seen latches', 'YES (fault latch)', 'SN74LVC1G74DCUR', 'TI', 'LCSC/JLC', 'C70285', 10342, '', 'n/r', 'n/r', 'Verified', J('C70285'), 'J'),
 ('Mono-flop', 'pwr keep-alive', 'YES (keep-alive)', 'SN74LVC1G123DCTR', 'TI', 'LCSC/JLC', 'C123302', 13260, '', 'n/r', 'n/r', 'Verified', J('C123302'), 'J'),
 ('AND gate', 'pwr logic', 'yes (safety logic)', 'SN74LVC1G08DBVR', 'TI', 'LCSC/JLC', 'C7666', 72536, '', 'n/r', 'n/r', 'Verified', J('C7666'), 'J'),
 ('AND gate (A8 code, clone)', 'pwr logic', 'yes (safety logic)', 'SN74LVC1G08DBVR (TECH PUBLIC, same MPN label)', 'TECH PUBLIC', 'LCSC/JLC', 'C19829660', 14825, '', 'n/r', 'n/r', 'Rejected (maker is not TI; A10 IR-BOM-04)', J('C19829660'), 'J'),
 ('3-in AND', 'pwr logic', 'yes (safety logic)', 'SN74LVC1G11DBVR', 'TI', 'LCSC/JLC', 'C22046', 11854, '', 'n/r', 'n/r', 'Verified', J('C22046'), 'J'),
 ('OR gate', 'pwr logic', 'yes (safety logic)', 'SN74LVC1G32DBVR', 'TI', 'LCSC/JLC', 'C10096', 139703, '', 'n/r', 'n/r', 'Verified', J('C10096'), 'J'),
 ('Schmitt inverter', 'pwr logic', 'yes (safety logic)', 'SN74LVC1G14DBVR', 'TI', 'LCSC/JLC', 'C7835', 313290, '', 'n/r', 'n/r', 'Verified (listing -40..+85 C, inside -20..+70 C target)', J('C7835'), 'J'),
 ('Schmitt inverter (A8 code, clone)', 'pwr logic', 'yes (safety logic)', 'SN74LVC1G14DBVR (UMW, same MPN label)', 'UMW', 'LCSC/JLC', 'C434069', 177741, '', 'n/r', 'n/r', 'Rejected (maker is not TI; A10 IR-BOM-04)', J('C434069'), 'J'),
 ('Dual Schmitt inverter', 'pwr U21/U24', 'yes (rail monitor)', 'SN74LVC2G14DCKR', 'TI', 'LCSC', 'C37361', '', 0.093, 'n/r', '12 wk (mfr, DigiKey CN)', 'Verified', L('C37361'), 'W'),
 ('Quad AND', 'pwr U36', 'yes (output gating)', '74LVC08APW,118', 'Nexperia', 'LCSC/JLC', 'C6053', 16818, '', 'n/r', 'n/r', 'Verified', J('C6053'), 'J'),
 ('Quad OR', 'pwr U39', 'yes', '74LVC32APW,118', 'Nexperia', 'LCSC/JLC', 'C6087', 24518, '', 'n/r', 'n/r', 'Verified', J('C6087'), 'J'),
 ('RTC', 'cpu', 'no', 'PCF85063ATT/AJ', 'NXP', 'LCSC/JLC', 'C165608', 6953, '', 'n/r', 'n/r', 'Verified', J('C165608'), 'J'),
 ('USB-C', 'cpu service', 'no', 'USB4105-GF-A-060', 'GCT', 'LCSC/JLC', 'C3025063', 2994, '', 'n/r', 'n/r', 'Verified', J('C3025063'), 'J'),
 ('Buck inductor 22 uH', 'pwr L1', 'no', 'FNR6045S220MT', 'Changjiang', 'LCSC/JLC', 'C168080', 13972, '', 'n/r', 'n/r', 'Verified', J('C168080'), 'J'),
 ('Bulk Al-cap 220 uF 50 V', 'pwr C1', 'no', 'VZH221M1HTR-1010', 'Lelon', 'LCSC/JLC', 'C134819', 59825, '', 'n/r', 'n/r', 'Verified (105 C / 5000 h)', J('C134819'), 'J'),
 ('Bulk polymer +3V3', 'pwr C9', 'yes (LDO stability)', 'UNASSIGNED', '', '', '', '', '', '', '', 'Rejected (see R8_A8_C9_LDO_COUT_REVIEW)', '', ''),
 ('Fuse 4.5 A 63 V 1206', 'pwr F1', 'YES (protection)', 'JFC1206-1450FS', 'Shenzhen JDT Fuse', 'LCSC', 'C136350', '430-1043', 0.04, 'n/r', 'n/r', 'Verified (mfr corrected)', L('C136350'), 'W'),
 ('RS-485 series protection', 'pwr F3/F4/F6/F7 (+RB none)', 'YES (V-7)', 'TBD', '', '', '', '', '', '', '', 'Not Verified (V-7 OPEN)', '', ''),
 ('DIP switch 4-pos', 'cpu SW4/5/6', 'yes (V-7 miswire)', 'DSIC04TSGET', 'Kingtek', 'LCSC/JLC', 'C126850', '734-2304', '', 'n/r', 'n/r', 'Candidate (24 V/25 mA < 48 V miswire)', J('C126850'), 'J/W'),
 ('B2B socket 2x36 8.5 mm', 'pwr J8', 'yes (CPU_PRESENT/guards)', '2044-2X36G00SA', 'n/r', 'LCSC/JLC', 'C49569848', 17, '', 'n/r', 'n/r', 'Candidate (stock 17 < R5x2 for >8 units)', J('C49569848'), 'J'),
 ('B2B header 2x36', 'cpu J2', 'yes', 'X6521WV-2x36H-C60D30', 'XKB', 'LCSC/JLC', 'C2883970', 983, '', 'n/r', 'n/r', 'Verified', J('C2883970'), 'J'),
 ('Terminal 5.08 2x2P', 'pwr J1', 'yes (24 V in)', 'KF2EDGRH-5.08-2*2P', 'KEFA', 'LCSC/JLC', 'C577720', 97, '', 'n/r', 'n/r', 'Candidate (stock < R100)', J('C577720'), 'J'),
 ('Terminal 5.08 2x6P', 'pwr J2', 'yes (outputs)', 'KF2EDGRH-5.08-2*6P', 'KEFA', 'LCSC/JLC', 'C577724', 54, '', 'n/r', 'n/r', 'Candidate (stock < R100)', J('C577724'), 'J'),
 ('Terminal 5.08 2x3P', 'pwr J3 (SVC-200)', 'yes', 'KF2EDGRH-5.08-2*3P', 'KEFA', 'LCSC/JLC', 'C577721', 54, '', 'n/r', 'n/r', 'Candidate (stock < R100)', J('C577721'), 'J'),
 ('Terminal 3.81 2x4P', 'pwr J4-J7', 'yes (buses)', 'KF2EDGRH-3.81-2*4P', 'KEFA', 'LCSC/JLC', 'C577686', 956, '', 'n/r', 'n/r', 'Verified (stock R100 ok)', J('C577686'), 'J'),
]
for row in pm.CAT:
    k, val, pkg, tol, volt, diel, pw, mp, mfr, lcsc, price, src, ver, ev = row
    rat = (f'{tol:g}% {pw*1000:g}mW' if k == 'R' else f'{volt:g}V {diel} {tol:g}%')
    st = 'Verified' if ver else ('Rejected / blocked' if 'BLOCKED' in ev or 'REVIEW' in ev else 'Not Verified')
    if 'Not available now' in ev: st = 'Candidate (LCSC "Not available now")'
    AVL.append((f'{"Resistor" if k == "R" else "Capacitor"} {val:g} {pkg} {rat}', 'see BOM', 'no', mp, mfr, 'LCSC/JLC', lcsc, '', price[1], 'n/r', 'n/r', st, ev, 'C'))
IDENT = {r['LCSC']: r for r in csv.DictReader(open(os.path.join(ROOT, 'hardware/kicad/r8_claude/gen/lcsc_identity.csv')))}
BOM_LCSC = {r['LCSC'] for r in csv.DictReader(open(os.path.join(ROOT, 'docs/svc100_din_r8/R8_SCH_A8_BOM.csv')))}
def stype(lcsc):
    rec = IDENT.get(lcsc)
    if not lcsc: return 'OPEN (no part)'
    if not rec: return 'OPEN (identity not read)'
    lt = rec['LibType']
    return {'Basic': 'JLC Basic', 'Extended': 'JLC Extended'}.get(lt, 'LCSC only - not in JLC assembly DB (consign / global sourcing)' if 'NOT IN' in lt else lt)
O = lambda v: 'OPEN' if v in ('n/r', '', None) else v
with open(os.path.join(ROOT, 'docs/svc100_din_r8/R8_APPROVED_VENDOR_LIST.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Item', 'Refs / function', 'Safety-critical', 'Exact MPN', 'Manufacturer', 'Supplier', 'LCSC', 'Stock type', 'Stock (listing)', 'Price@100 USD (listing/estimate)',
                'MOQ', 'Lead time', 'Quote', 'Quote date', 'In A8 BOM', 'Status', 'Evidence', 'Source', 'Check date'])
    for r in AVL:
        item, refs, sc, mpn, mfr, sup, lcsc, stock, price, moq, lead, st, ev, src = r
        rec = IDENT.get(lcsc)
        stock = rec['Stock'] if rec and rec['Stock'] else stock
        mfr = mfr or (rec['Manufacturer'] if rec else '')
        w.writerow([item, refs, sc, mpn, O(mfr), sup, lcsc, stype(lcsc), O(stock), O(price), O(moq), O(lead), 'OPEN (no quote requested; PO authorisation needed)', 'OPEN',
                    'yes' if lcsc in BOM_LCSC else 'no', st, ev, src, D])

# primary, alternate MPN, mfr, LCSC, stock, status, compatibility note, evidence
ALT = [
 ('TPS7B8633QKVURQ1', 'TPS7B8633QDDARQ1', 'TI', 'n/r', 'n/r', 'Candidate', 'Same die, HSOIC-8 (DDA): footprint change; COUT/thermal re-check (RthJA 41.8 vs 29.7 C/W)', 'https://ti.com/product/TPS7B86-Q1'),
 ('TPS7B8633QKVURQ1', 'TPS7B8833 (TPS7B88-Q1)', 'TI', 'n/r', 'n/r', 'Rejected', '3-pin DPAK, no EN pin: A8 gates EN from the seen latch (RD-A8-02)', 'https://ti.com/product/TPS7B88-Q1'),
 ('THVD2410DR', 'THVD2450DR', 'TI', 'C2672621', 27946, 'Candidate (restricted part - focused review)', 'Same pinout and +-70 V protection; 50 Mbps edges -> EMI / cable review', J('C2672621')),
 ('TCA9555PWR', 'PCA9555PW,118', 'NXP', 'C128392', 15615, 'Candidate', 'Pin-compatible TSSOP-24; compare POR/reset and input thresholds', J('C128392')),
 ('TCA9555PWR', 'PCA9555PW (UMW)', 'UMW', 'C42420607', 'n/r', 'Candidate', 'Regional maker; datasheet comparison pending', J('C42420607')),
 ('TPS3700DDCR', 'TLV6700DDCR', 'TI', 'C2868382', 1239, 'Candidate (restricted part - focused review)', 'Same package; threshold accuracy / hysteresis differ', J('C2868382')),
 ('TPS26600PWPR', 'TPS26602PWPR', 'TI', 'C2872872', 235, 'Candidate (restricted part - focused review)', 'Variant: fault response differs (latch vs retry) - affects A8 MODE options', J('C2872872')),
 ('TLV431BIDBZR', 'TLV431BIDBZR-TP', 'MCC', 'C48586699', 'n/r', 'Candidate', 'Same grade B; reference tolerance to compare', J('C48586699')),
 ('AO3401A', 'AO3401A (HXY)', 'HXY', 'C22367235', 'n/r', 'Candidate', 'Regional second source; Vgs(th)/Rds(on) to compare for crowbar timing', J('C22367235')),
 ('AO3401A', 'AO3401A (JSM)', 'JSM', 'C18189250', 'n/r', 'Candidate', 'as above', J('C18189250')),
 ('AO3400A', 'AO3400A (MS)', 'MSKSEMI', 'C19632011', 'n/r', 'Candidate', 'Regional second source', J('C19632011')),
 ('DMPH6050SSDQ-13', '(none qualified)', '', '', '', 'Not Verified', 'Kept for EVT per reviewer; any substitute (e.g. DMPH6050SPDWQ, single DMP6050) needs ECO-7 focused review; no substitute proposed', ''),
 ('FNR6045S220MT', 'SWPA6045S220MT', 'Sunlord', 'C83454', '27627-31900', 'Rejected (rating)', 'Isat 1.8 A < schematic requirement 2 A (value "Isat 2A")', L('C83454')),
 ('FNR6045S220MT', 'SNR6045TYD220M', 'SOREDE', 'C2827405', 5973, 'Not Verified', 'Isat not read', 'https://lcsc.com/datasheet/lcsc_datasheet_2105242007_SOREDE-SNR6045TYD220M_C2827405.pdf'),
 ('DSIC04TSGET', 'DSIC-4P-TP', 'BXCONN', 'C54582439', 'n/r', 'Candidate (preferred for V-7)', '50 V / 100 mA rating; SMD 2.54 mm; footprint/height check', L('C54582439')),
 ('DSIC04TSGET', 'DSIC04LSGET', 'Kingtek', 'C54950', 'n/r', 'Candidate', 'Same 24 V / 25 mA rating as primary (V-7 limit)', J('C54950')),
 ('6SVPC220MV (C9 cand.)', 'PCS0J221MCL1GS', 'Nichicon', 'C2875233', 'n/r', 'Candidate', '220 uF 6.3 V 20 mOhm 5000 h D6.3x6: still 220 uF -> C9 value must change first', J('C2875233')),
 ('2044-2X36G00SA (B2B socket)', 'HC-PM254-8.5H-2x18PZ x2', 'Hong Cheng', 'C22373923', 489, 'Candidate (study)', 'Two 2x18 THT 8.5 mm sockets end-to-end: must keep all GND contacts, guard pins and CPU_PRESENT; mating check vs header drawing', 'https://lcsc.com/product-detail/Female-Headers_Hong-Cheng-HC-PM254-8-5H-2x18PZ_C22373923.html'),
 ('2044-2X36G00SA (B2B socket)', 'X5521FV-2x36 (7.0 mm)', 'XKB', 'C2682215', 60, 'Rejected', 'Body 7.0 mm vs 8.5 mm: board gap 11.0 mm (B2B-1) would change', J('C2682215')),
 ('X6521WV-2x36H (B2B header)', '861400722YO10LF', 'Amphenol', 'C464661', 40, 'Candidate', 'Mating length / plating to check against socket drawing', J('C464661')),
 ('KF2EDGRH-5.08-2*xP', 'DEGSON 2-level 5.08 header', 'DEGSON', 'n/r', 'n/r', 'Not Verified', 'No 2-level DEGSON 5.08 header found on LCSC in this round; single-level 2EDGR-5.08 (e.g. C699495) needs 2x edge length', L('C699495')),
 ('KF2EDGRH-3.81-2*4P', 'KANGNEX 2-level 3.81 header', 'KANGNEX', 'n/r', 'n/r', 'Not Verified', 'Only single-level WJ15EDGRC-3.81 found (C8387, C8406); 2-level needs a vendor drawing', L('C8406')),
 ('Series protection (V-7)', 'TBU-CA065-200-WH', 'Bourns', 'C913221', '~5178', 'Candidate', 'Option A of V-7 review', 'https://www.lcsc.com/products/Surge-Suppressors_11314.html?brand=377'),
 ('Series protection (V-7)', 'TBU-CA085-300-WH', 'Bourns', 'C720642', 3360, 'Candidate', 'Option A of V-7 review; $1.26 @10', L('C720642')),
 ('10k 0.1% 0603', 'TC0325B1002T5E', 'UNI-ROYAL', 'C39050', 'n/a', 'Candidate', 'Reviewer candidate; LCSC "Not available now"', L('C39050')),
 ('13k 1% 0603 (R7)', 'C2780040 (reviewer)', '', 'C2780040', '', 'Not Verified', 'Code not found by web search 2026-12-22; used C144700', ''),
 ('18.7k 0.1% 0603 (R8)', 'C860168 (reviewer)', '', 'C860168', '', 'Not Verified', 'Code not found; nearby YAGEO RT0603 codes are other values (C860169 = 18k); used C2686443', L('C860169')),
 ('76.8k 0.1% 0603 (R13)', 'C1729419 (reviewer)', '', 'C1729419', '', 'Not Verified', 'Code not found; used C667134', ''),
 ('76.8k 0.1% 0603 (R13)', 'RT0603BRD0776K8L', 'YAGEO', 'n/r', 'n/r', 'Candidate', 'RS UK listing; LCSC code to find', 'https://uk.rs-online.com/web/p/surface-mount-resistors/1991615'),
 ('10uF 16V X7R 0805', '0805B106K160NT', 'FH', 'C92341', 5710, 'Candidate', 'X7R +-10% (better than primary +-20%)', L('C92341')),
 ('2.2uF 16V X7R 0805', 'CC0805KKX7R7BB225', 'YAGEO', 'C107128', 'n/r', 'Candidate', 'Same rating', L('C107128')),
 ('1nF 50V C0G 0603', '0603CG102J500NT', 'FH', 'C1636', 'n/r', 'Candidate', 'Same rating, JLC', J('C1636')),
 ('220nF 25V X7R 0603', '0603B224K250NT', 'FH', 'C1606', 'n/r', 'Candidate', 'Same rating', J('C1606')),
 ('1uF 50V X7R 0603', 'CC0603KRX7R9BB105', 'YAGEO', 'C559769', 1242020, 'Candidate', 'Same rating', L('C559769')),
 ('10uF 50V X7R 1206', '(none read)', '', '', '', 'Not Verified', 'Second maker to find', ''),
 ('22uF 16V X7R 1206', '1206B226K160NT', 'FH', 'C31847', 'n/r', 'Candidate', 'Same rating', J('C31847')),
 ('4.7k 1% 0805', 'RC0805FR-074K7L', 'YAGEO', 'n/r', 'n/r', 'Not Verified', 'Code to read', ''),
 ('220R 1% 0603', 'AECR0603F220RK9', 'RESI', 'C328349', 'n/r', 'Candidate', 'Same rating', L('C328349')),
 ('1R 1% 1206', 'CR1206F1R00P05Z', 'EVER OHMS', 'C880596', 'n/r', 'Candidate', 'TCR 400 ppm (better than primary 800 ppm)', L('C880596')),
 ('499k 1% 0603', 'TD03G4993BT', 'FH', 'C667226', 'n/r', 'Candidate', '0.1 % part, over-spec', L('C667226')),
]
with open(os.path.join(ROOT, 'docs/svc100_din_r8/R8_COMPONENT_ALTERNATIVES.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Primary / requirement', 'Alternate MPN', 'Manufacturer', 'LCSC', 'Stock', 'Status', 'Compatibility / reason', 'Evidence', 'Check date'])
    for r in ALT: w.writerow(list(r) + [D])
print('AVL rows', len(AVL), 'alternative rows', len(ALT))
import collections
print('AVL status:', dict(collections.Counter(r[11].split(' (')[0] for r in AVL)))
print('ALT status:', dict(collections.Counter(r[5].split(' (')[0] for r in ALT)))
