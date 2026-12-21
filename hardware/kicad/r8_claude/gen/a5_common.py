"""R8-SCH-C6-A5 shared definitions: board-to-board (B2B) pin map and variant tags.
Common PCB platform (reviewer decision 2026-12-21): PCB A = Power / Output / Safety (bottom), PCB B = CPU / Communication / HMI (top),
both 4-layer, DIN 6M. SVC-100 = 4 outputs (Output 5-6 section DNP), SVC-200 = 6 outputs."""
from common import *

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
_ODD = ['CPU_PRES1_N', 'NC', 'GND'] + _blk + ['GND'] + ['RB_A', 'FA_A', 'FB_A', 'I2C_SDA', 'IOX_INT_N', 'WATER1', 'IR_TX', 'SVC_BTN', '+3V3'] + ['NC', 'CPU_PRES2_N']
_EVEN = ['NC', 'NC', 'GND'] + ['GND'] * len(_blk) + ['GND'] + ['RB_B', 'FA_B', 'FB_B', 'I2C_SCL', 'GND', 'WATER2', 'IR_RX', 'V24_SENSE', '+3V3'] + ['NC', 'NC']
assert len(_ODD) == len(_EVEN) == 34, (len(_ODD), len(_EVEN))
B2B = {}
for c in range(34):
    B2B[2*c+1] = _ODD[c]; B2B[2*c+2] = _EVEN[c]
C2x34 = libsym('Connector_Generic', 'Conn_02x34_Odd_Even')
FP['B2B_A'] = 'Connector_PinSocket_2.54mm:PinSocket_2x34_P2.54mm_Vertical'
FP['B2B_B'] = 'Connector_PinHeader_2.54mm:PinHeader_2x34_P2.54mm_Vertical'
V200 = {'Variant': 'SVC-200 only (DNP on SVC-100)'}
V100 = {'Variant': 'SVC-100 only (DNP on SVC-200)'}
def b2b_nets():
    return {str(k): (None if v == 'NC' else v) for k, v in B2B.items()}
G02_ = libsym('74xGxx', '74LVC1G02')
FP['SOT353'] = 'Package_TO_SOT_SMD:SOT-353_SC-70-5'
