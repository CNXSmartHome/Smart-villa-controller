"""R8-SCH-C6-A4 shared definitions: board-to-board (B2B) pin map and variant tags.
Common PCB platform (reviewer decision 2026-12-21): PCB A = Power / Output / Safety (bottom), PCB B = CPU / Communication / HMI (top),
both 4-layer, DIN 6M. SVC-100 = 4 outputs (Output 5-6 section DNP), SVC-200 = 6 outputs."""
from common import *

# 2 x 20, 2.54 mm. CPU_PRES1 (pin 1) and CPU_PRES2 (pin 39) sit at opposite ends with GND on every row/column neighbour,
# so a single adjacent-pin short or a partly mated header cannot read as 'present'. +3V3 (30/32/34) is not next to any safety line.
# Residual: KA_ARM (5) next to KA_KILL_N (7) - see R8_SCH_A4_FMEA.md B2B-07.
B2B = {1: 'CPU_PRES1', 2: 'GND', 3: 'GND', 4: 'GND', 5: 'KA_ARM', 6: 'GND', 7: 'KA_KILL_N', 8: 'GND', 9: 'FLT_REL', 10: 'GND',
       11: 'OUT1_CMD', 12: 'OUT2_CMD', 13: 'OUT3_CMD', 14: 'OUT4_CMD', 15: 'OUT5_CMD', 16: 'OUT6_CMD', 17: 'GND', 18: 'OUT_FAULT_N',
       19: 'I2C_SDA', 20: 'I2C_SCL', 21: 'IOX_INT_N', 22: 'GND', 23: 'RB_A', 24: 'RB_B', 25: 'FA_A', 26: 'FA_B', 27: 'FB_A', 28: 'FB_B',
       29: 'V24_SENSE', 30: '+3V3', 31: 'WATER1', 32: '+3V3', 33: 'WATER2', 34: '+3V3', 35: 'SVC_BTN', 36: 'IR_TX',
       37: 'GND', 38: 'IR_RX', 39: 'CPU_PRES2', 40: 'GND'}
C2x20 = libsym('Connector_Generic', 'Conn_02x20_Odd_Even')
FP['B2B_A'] = 'Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical'
FP['B2B_B'] = 'Connector_PinHeader_2.54mm:PinHeader_2x20_P2.54mm_Vertical'
V200 = {'Variant': 'SVC-200 only (DNP on SVC-100)'}
V100 = {'Variant': 'SVC-100 only (DNP on SVC-200)'}
def b2b_nets():
    return {str(k): v for k, v in B2B.items()}
