"""R8-SCH-C6-A6 shared definitions: board-to-board (B2B) pin map and variant tags.
Common PCB platform (reviewer decision 2026-12-21): PCB A = Power / Output / Safety (bottom), PCB B = CPU / Communication / HMI (top),
both 4-layer, DIN 6M. SVC-100 = 4 outputs (Output 5-6 section DNP), SVC-200 = 6 outputs."""
from common import *

# A6 B2B: 2 x 36 (A5 2x34 + GSENSE ground-integrity sense pin 5 with NC on every adjacent/diagonal position, D-02 rev)
# A5 B2B: 2 x 34, 2.54 mm (reviewer D-01, D-02, D-04). Rules checked by docs/svc100_din_r8/calc/b2b_a5_check.py:
#  - KA_ARM, KA_KILL_N, FLT_REL, OUT_FAULT_N, OUT1..6_CMD: odd row only, GND between them and the whole even row under the
#    block is GND -> every adjacent AND diagonal neighbour is GND (no safety-to-safety or safety-to-signal bridge possible)
#  - CPU_PRES1_N / CPU_PRES2_N: tied to PCB B GND, pulled up on PCB A; every adjacent and diagonal neighbour is NC
#  - +3V3 / non-critical signals only outside the guarded block
_CRIT = ['KA_ARM', 'KA_KILL_N', 'FLT_REL', 'OUT_FAULT_N', 'OUT1_CMD', 'OUT2_CMD', 'OUT3_CMD', 'OUT4_CMD', 'OUT5_CMD', 'OUT6_CMD']
_blk = []
for i, s_ in enumerate(_CRIT):
    _blk.append(s_)
    if i < len(_CRIT) - 1: _blk.append('GND')
_ODD = ['CPU_PRES1_N', 'NC', 'GSENSE', 'NC', 'GND'] + _blk + ['GND'] + ['RB_A', 'FA_A', 'FB_A', 'I2C_SDA', 'IOX_INT_N', 'WATER1', 'IR_TX', 'SVC_BTN', '+3V3'] + ['NC', 'CPU_PRES2_N']
_EVEN = ['NC', 'NC', 'NC', 'NC', 'GND'] + ['GND'] * len(_blk) + ['GND'] + ['RB_B', 'FA_B', 'FB_B', 'I2C_SCL', 'GND', 'WATER2', 'IR_RX', 'V24_SENSE', '+3V3'] + ['NC', 'NC']
assert len(_ODD) == len(_EVEN) == 36, (len(_ODD), len(_EVEN))
B2B = {}
for c in range(36):
    B2B[2*c+1] = _ODD[c]; B2B[2*c+2] = _EVEN[c]
C2x36 = libsym('Connector_Generic', 'Conn_02x36_Odd_Even')
FP['B2B_A'] = 'Connector_PinSocket_2.54mm:PinSocket_2x36_P2.54mm_Vertical'
FP['B2B_B'] = 'Connector_PinHeader_2.54mm:PinHeader_2x36_P2.54mm_Vertical'
V200 = {'Variant': 'SVC-200 only (DNP on SVC-100)'}
V100 = {'Variant': 'SVC-100 only (DNP on SVC-200)'}
def b2b_nets():
    return {str(k): (None if v == 'NC' else v) for k, v in B2B.items()}
G02_ = libsym('74xGxx', '74LVC1G02')
FP['SOT353'] = 'Package_TO_SOT_SMD:SOT-353_SC-70-5'

# T6 terminal system (reviewer A5: ACCEPT as A6 baseline): Phoenix PST pin strips on the PCB + PTDA double-connection push-in plugs
for _n in (2, 3, 4, 6):
    FP[f'PST50_{_n}'] = f'CNX:PST_1,3_{_n}-5,0'     # placeholder name until CNX footprint generated from Phoenix drawing
    FP[f'PST35_{_n}'] = f'CNX:PST_1,0_{_n}-3,5'
TPS3700_ = boxsym('TPS3700DDC', left=[('5', 'VDD', 'power_in'), ('3', 'INA+', 'input'), ('4', 'INB-', 'input'), ('2', 'GND', 'power_in')],
                   right=[('1', 'OUTA', 'open_collector'), ('6', 'OUTB', 'open_collector')])   # DDC: 1 OUTA, 2 GND, 3 INA+, 4 INB-, 5 VDD, 6 OUTB (TI TPS3700 Pin Functions; A14 IR-SYM-01 fix, was 3/4 swapped)
G2G14_ = libsym('74xGxx', '74LVC2G14')
FP['SOT363'] = 'Package_TO_SOT_SMD:SOT-363_SC-70-6'
# ---- A8 additions
for _n in (2, 3, 6): FP[f'KF508_{_n}'] = f'CNX:KF2EDGRH-5.08-2x{_n}P'
FP['KF381_4'] = 'CNX:KF2EDGRH-3.81-2x4P'
C2x2TB = libsym('Connector_Generic', 'Conn_02x02_Top_Bottom'); C2x3TB = libsym('Connector_Generic', 'Conn_02x03_Top_Bottom')
C2x4TB = libsym('Connector_Generic', 'Conn_02x04_Top_Bottom'); C2x6TB = libsym('Connector_Generic', 'Conn_02x06_Top_Bottom')
PMOS_ = libsym('Transistor_FET', 'AO3401A'); NMOSG_ = libsym('Transistor_FET', 'AO3400A')
TPS7B86_ = boxsym('TPS7B8633-Q1', left=[('1', 'IN', 'power_in'), ('2', 'EN', 'input'), ('3', 'GND', 'power_in')], right=[('5', 'OUT', 'power_out'), ('4', 'NC', 'no_connect')])  # KVU: 1 IN, 2 EN, 3 GND (tab), 4 FB/NC, 5 OUT (TI SBVS362D Fig 4-1)
TLV431_ = boxsym('TLV431B', left=[('1', 'REF', 'input')], right=[('2', 'K', 'passive'), ('3', 'A', 'passive')])     # DBZ: REF 1, CATHODE 2, ANODE 3 (TI SLVS139Z Table 4-1)
FP['TO252_5'] = 'Package_TO_SOT_SMD:TO-252-5_TabPin3'
FP['CPOLY'] = 'Capacitor_SMD:CP_Elec_6.3x7.7'
FP['R12'] = 'Resistor_SMD:R_1206_3216Metric'
