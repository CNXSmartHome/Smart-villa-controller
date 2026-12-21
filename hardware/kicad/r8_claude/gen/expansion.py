"""SVC Family R8 — Expansion board (Core + Expansion = SVC-200) schematic, generated. Rev R8-SCH-C6-A draft.
Basis: R8_SCH_CORRECTIONS_C6.md (§2.5 pulse arming, §3 own 24 V input, no coil current in J_EXP, TCA6416A local POR)
and R8_BUILDING_BUS_PHY_REVIEW.md Rev B (RS-485 #3 Field B / Building Bus)."""
import sys
sys.path.insert(0, '' + __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '')
from common import *
s = Sheet('SVC Family R8 Expansion (SVC-200 = Core + Expansion) - EVT schematic draft', 'R8-SCH-C6-A2', 'CNX Smart Solutions Co., Ltd.', paper='A1', project='svc_expansion')
H.s = s
COLW = 360

# 1. power + J_EXP
P = Placer(s, 20, 20, 20 + COLW, '1. Own 24 V input (same PSU, install rule), reverse polarity, J_EXP mate, local POR')
P.put(C04, s.ref('J'), 'J_PWR_EXP 24V SELV in', {'1': '24V_IN_X', '2': '24V_IN_X', '3': 'GND', '4': 'GND'}, FP['P508_4'])
P.put(FUSE_, s.ref('F'), 'JFC1206-1350FS 3.5A 63V', {'1': '24V_IN_X', '2': '24V_F_X'}, FP['F1812'])
TVSb(P, 'SMBJ33CA', '24V_F_X', 'GND', FP['SMB'])
q = s.ref('Q')
P.put(DPMOS_, q, 'DMPH6050SSD-13 (rev-pol, halves parallel)', {'1': '24V_RAIL_X', '2': 'REV_G_X', '7': '24V_F_X', '8': '24V_F_X'}, FP['SO8'], {'LCSC': 'C5273044'}, unit=1)
P.put(DPMOS_, q, 'DMPH6050SSD-13', {'3': '24V_RAIL_X', '4': 'REV_G_X', '5': '24V_F_X', '6': '24V_F_X'}, FP['SO8'], unit=2)
DIO(P, DZ_, 'BZT52C12S', '24V_RAIL_X', 'REV_G_X', FP['SOD123'])
R(P, '47k', 'REV_G_X', 'GND')
CP(P, '220uF 50V VZH221M1HTR-1010', '24V_RAIL_X', 'GND'); C(P, '100nF 50V', '24V_RAIL_X', 'GND', FP['C08'])
P.put(C2x9, s.ref('J'), 'J_EXP 2x9 (mates Core J_EXP)', {'1': 'GND', '2': 'KA_PULSE2', '3': 'GND', '4': 'GND', '5': '+3V3', '6': 'GND', '7': 'I2C_SDA', '8': 'I2C_SCL', '9': 'KA_PULSE1',
                                                   '10': 'OUT_FAULT_N', '11': 'IOX_INT_N', '12': 'FB_TX', '13': 'FB_RX', '14': 'FB_DE', '15': 'IR_TX', '16': 'IR_RX', '17': 'GND', '18': 'GND'}, FP['HDR2x9'])
C(P, '10uF', '+3V3', 'GND', FP['C08']); C(P, '100nF', '+3V3', 'GND')
R(P, '100k', '+3V3', 'POR_RC'); C(P, '1uF (local POR ~100ms)', 'POR_RC', 'GND')
P.put(G14_, s.ref('U'), '74LVC1G14DBVR (POR Schmitt, inverted)', {'1': None, '2': 'POR_RC', '4': 'EXP_POR_N_INV', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G14_, s.ref('U'), '74LVC1G14DBVR (re-invert)', {'1': None, '2': 'EXP_POR_N_INV', '4': 'EXP_POR_N', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
for n in ('GND', '+3V3', '24V_RAIL_X', '24V_IN_X', '24V_F_X'): PFLAG(P, n)
for n in ('+3V3', '24V_RAIL_X', 'GND', 'EXP_POR_N'): TPt(P, n)
y1 = P.bottom()

# 2. keep-alive from pulses + rail switch
P = Placer(s, 20, y1 + 25, 20 + COLW, '2. Two monostables re-triggered by KA_PULSE1/2 (no edges = OFF), Expansion rail switch (C6 §2.5)')
R(P, '100k (pulse line pull-down)', 'KA_PULSE1', 'GND'); R(P, '100k (pulse line pull-down)', 'KA_PULSE2', 'GND')
for k, (pl, en) in enumerate((('KA_PULSE1', 'KA_EN1X'), ('KA_PULSE2', 'KA_EN2X')), 1):
    u = s.ref('U')
    P.put(MS_, u, f'SN74LVC1G123DCTR (MS{k}X, tW ~22ms)', {'1': 'GND', '2': pl, '3': 'EXP_POR_N', '5': en, '6': f'MS{k}X_CX', '7': f'MS{k}X_RCX'}, FP['SSOP8'], unit=1)
    P.put(MS_, u, 'SN74LVC1G123DCTR', {'4': 'GND', '8': '+3V3'}, FP['SSOP8'], unit=2)
    C(P, '220nF 25V X7R', f'MS{k}X_CX', f'MS{k}X_RCX'); R(P, '100k 1%', '+3V3', f'MS{k}X_RCX'); C(P, '100nF', '+3V3', 'GND')
q = s.ref('Q')
P.put(DPMOS_, q, 'DMPH6050SSD-13 (rail switch, back-to-back)', {'1': 'RAIL_S_X', '2': 'RAIL_G_X', '7': '24V_RAIL_X', '8': '24V_RAIL_X'}, FP['SO8'], {'LCSC': 'C5273044'}, unit=1)
P.put(DPMOS_, q, 'DMPH6050SSD-13', {'3': 'RAIL_S_X', '4': 'RAIL_G_X', '5': '24V_OUT_SW_X', '6': '24V_OUT_SW_X'}, FP['SO8'], unit=2)
R(P, '10k (gate pull-up)', 'RAIL_S_X', 'RAIL_G_X'); DIO(P, DZ_, 'BZT52C12S', 'RAIL_S_X', 'RAIL_G_X', FP['SOD123'])
R(P, '10k', 'RAIL_G_X', 'RAIL_DRV_X')
P.put(NPN_, s.ref('Q'), 'MMBT3904', {'1': 'RAIL_B_X', '2': 'GND', '3': 'RAIL_DRV_X'}, FP['SOT23'])
R(P, '4.7k', 'KA_EN2X', 'RAIL_B_X'); R(P, '100k', 'RAIL_B_X', 'GND')
C(P, '10uF 50V', '24V_OUT_SW_X', 'GND', FP['C12']); C(P, '100nF 50V', '24V_OUT_SW_X', 'GND', FP['C08'])
R(P, '100k', '24V_OUT_SW_X', 'RAIL_RB_X'); R(P, '15k', 'RAIL_RB_X', 'GND')
PFLAG(P, '24V_OUT_SW_X')
for n in ('KA_EN1X', 'KA_EN2X', '24V_OUT_SW_X'): TPt(P, n)
y2 = P.bottom()

# 3. expander + outputs
X2 = 20 + COLW + 20
P = Placer(s, X2, 20, X2 + COLW, '3. TCA6416A (0x20, RESET = local POR), AND gating, TPS4H160B OUT5-8, freewheel, readback, IN_ANY_X')
P.put(CNX_TCA6416A, s.ref('U'), 'TCA6416APWR (0x20)', {'2': '+3V3', '24': '+3V3', '3': 'EXP_POR_N', '22': 'I2C_SCL', '23': 'I2C_SDA', '21': 'GND', '1': 'IOX_INT_N', '12': 'GND',
                                                     '4': 'OUT5_CMD', '5': 'OUT6_CMD', '6': 'OUT7_CMD', '7': 'OUT8_CMD', '8': 'OUT5_RB', '9': 'OUT6_RB', '10': 'OUT7_RB', '11': 'OUT8_RB',
                                                     '13': 'RAIL_RB_X', '14': 'KA_EN1X', '15': 'KA_EN2X', '16': 'IN_ANY_X', '17': None, '18': None, '19': None, '20': None}, FP['TSSOP24'])
C(P, '100nF', '+3V3', 'GND')
P.put(Q08_, s.ref('U'), '74LVC08APW,118 (INx = OUTx_CMD & KA_EN1X)', {'1': 'OUT5_CMD', '2': 'KA_EN1X', '3': 'AND_OUT5', '4': 'OUT6_CMD', '5': 'KA_EN1X', '6': 'AND_OUT6',
    '9': 'OUT7_CMD', '10': 'KA_EN1X', '8': 'AND_OUT7', '12': 'OUT8_CMD', '13': 'KA_EN1X', '11': 'AND_OUT8', '14': '+3V3', '7': 'GND'}, FP['TSSOP14'], {'LCSC': 'C6053'})
C(P, '100nF', '+3V3', 'GND')
for k in range(5, 9):
    R(P, '100k', f'OUT{k}_CMD', 'GND'); R(P, '4.7k (TI series R)', f'AND_OUT{k}', f'DRV_IN{k}'); R(P, '100k', f'DRV_IN{k}', 'GND')
    DIO(P, D_, '1N4148WS', 'IN_ANY_X', f'AND_OUT{k}', FP['SOD323'])
R(P, '10k', 'IN_ANY_X', 'GND')
P.put(TPS4H, s.ref('U'), 'TPS4H160BQPWPRQ1', {'3': 'DRV_IN5', '4': 'DRV_IN6', '5': 'DRV_IN7', '6': 'DRV_IN8', '13': 'DRV_THER_X', '14': 'DRV_DIAG_X', '7': 'GND', '8': 'GND',
                                              '11': 'DRV_CL_X', '9': 'DRV_FLT_X', '10': 'DRV_CS_X', '20': '24V_OUT_SW_X', '21': '24V_OUT_SW_X', '22': '24V_OUT_SW_X', '23': '24V_OUT_SW_X',
                                              '27': 'OUT5', '28': 'OUT5', '25': 'OUT6', '26': 'OUT6', '17': 'OUT7', '18': 'OUT7', '15': 'OUT8', '16': 'OUT8',
                                              '1': 'GND', '12': 'GND', '29': 'GND', '2': None, '19': None, '24': None}, FP['HTSSOP28'], {'LCSC': 'C471053'})
R(P, '10k (THER=HIGH)', '+3V3', 'DRV_THER_X'); R(P, '10k (DIAG_EN high)', '+3V3', 'DRV_DIAG_X'); R(P, '1.2k 1% (R_CL)', 'DRV_CL_X', 'GND'); R(P, '1k', 'DRV_CS_X', 'GND'); R(P, '4.7k (series, pull-up on Core)', 'DRV_FLT_X', 'OUT_FAULT_N')
for k in range(5, 9):
    DIO(P, DS_, 'SS110-LTP (freewheel)', f'OUT{k}', 'GND', FP['SMA'], LCSC='C85691')
    R(P, '100k', f'OUT{k}', f'OUT{k}_RB'); R(P, '15k', f'OUT{k}_RB', 'GND')
P.put(C06, s.ref('J'), 'J_OUT_X 24V coil outputs 5-8', {'1': 'OUT5', '2': 'OUT6', '3': 'OUT7', '4': 'OUT8', '5': 'GND', '6': 'GND'}, FP['T508_6'])
y3 = P.bottom()

# 4. RS-485 #3 + IR
P = Placer(s, X2, y3 + 25, X2 + COLW, '4. RS-485 #3 Field B master / Building Bus slave (as Core #2) and remote IR head interface')
P.put(RS485_, s.ref('U'), 'THVD2410DR', {'1': 'FB_RX', '2': 'GND', '3': 'FB_DE', '4': 'FB_TX', '5': 'GND', '6': 'FBX_A', '7': 'FBX_B', '8': '+3V3'}, FP['VSON8'], {'LCSC': 'C1849398'})
C(P, '100nF', '+3V3', 'GND'); R(P, '10k (DE pull-down)', 'FB_DE', 'GND')
P.put(PTC_, s.ref('F'), 'Series protection A: PTC/low-R/TBU TBD ' + V, {'1': 'FBX_A_T', '2': 'FBX_A'}, FP['F1206'])
P.put(PTC_, s.ref('F'), 'Series protection B: PTC/low-R/TBU TBD ' + V, {'1': 'FBX_B_T', '2': 'FBX_B'}, FP['F1206'])
TVSb(P, 'SMAJ30CA', 'FBX_A', 'GND', FP['SMA']); TVSb(P, 'SMAJ30CA', 'FBX_B', 'GND', FP['SMA'])
P.put(DIP4_, s.ref('SW'), 'FB TERM120/TERM600/BIAS_A/BIAS_B, default OFF', {'1': 'FBX_A', '8': 'FBX_T120', '2': 'FBX_A', '7': 'FBX_T600', '3': 'FBX_A', '6': 'FBX_BA', '4': 'FBX_B', '5': 'FBX_BB'}, FP['DIP4'])
R(P, '120R 0805', 'FBX_T120', 'FBX_B', FP['R08']); R(P, '604R 1% 0805', 'FBX_T600', 'FBX_B', FP['R08']); R(P, '560R', '+3V3', 'FBX_BA'); R(P, '560R', 'FBX_BB', 'GND')
P.put(C04, s.ref('J'), 'J_BUS3A 3.81mm (A, B, COM, SHLD) NOT ETHERNET / NO PoE', {'1': 'FBX_A_T', '2': 'FBX_B_T', '3': 'GND', '4': 'SHLD3'}, FP['P381_4'])
P.put(C04, s.ref('J'), 'J_BUS3B 3.81mm daisy-chain', {'1': 'FBX_A_T', '2': 'FBX_B_T', '3': 'GND', '4': 'SHLD3'}, FP['P381_4'])
P.put(PTC_, s.ref('F'), 'PTC 0.2A hold (field 24V)', {'1': '24V_RAIL_X', '2': '24V_FIELD3_P'}, FP['F1206'])
DIO(P, DS_, 'SS110 (no back-feed)', '24V_FIELD3', '24V_FIELD3_P', FP['SMA'])
P.put(C02, s.ref('J'), 'J_AUX3 5.08mm (24V_FIELD, 0V)', {'1': '24V_FIELD3', '2': 'GND'}, FP['P508_2'])
PFLAG(P, '24V_FIELD3')
# IR head: 24 V via PTC, LED low-side switch, receiver open-collector input
P.put(PTC_, s.ref('F'), 'PTC 0.1A hold (IR head 24V)', {'1': '24V_RAIL_X', '2': '24V_IR'}, FP['F1206'])
R(P, '100R', 'IR_TX', 'IR_G'); R(P, '100k', 'IR_G', 'GND')
P.put(NMOS_, s.ref('Q'), '2N7002 (IR LED sink, LED+R in head) ' + V, {'1': 'IR_G', '2': 'GND', '3': 'IR_LED_K'}, FP['SOT23'])
DIO(P, DZ_, 'SMAJ30A (IR sink clamp)', 'IR_LED_K', 'GND', FP['SMA'])
R(P, '1k (24V-tolerant)', 'IR_RX_T', 'IR_RX'); R(P, '10k', '+3V3', 'IR_RX'); DIO(P, DS_, 'BAT54WS (clamp)', '+3V3', 'IR_RX', FP['SOD323'])
P.put(C04, s.ref('J'), 'J_IR remote IR head (24V, LED_K, RX, 0V) ' + V, {'1': '24V_IR', '2': 'IR_LED_K', '3': 'IR_RX_T', '4': 'GND'}, FP['P381_4'])
PFLAG(P, '24V_IR')
for n in ('FBX_A', 'FBX_B', 'FB_DE', 'IR_TX', 'IR_RX'): TPt(P, n)

s.write(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'svc_expansion.kicad_sch'), comments=(
    'Generated from docs/svc100_din_r8/schematic/gen/expansion.py - edit the generator, not the file',
    'Basis: R8_SCH_CORRECTIONS_C6.md + R8_BUILDING_BUS_PHY_REVIEW.md Rev B',
    'PCB fabrication NO-GO / Energizing NO-GO / No production tag',
    'Pull-ups for OUT_FAULT_N, IOX_INT_N and I2C are on the Core'))
print('parts', len(s.parts), 'pins', len(s.intended))
