# ECO-PWR-1 candidate vs A11 baseline netlist

- added refs: ['C87', 'C88', 'C89', 'C90', 'D38', 'R147', 'R148', 'R149', 'R150', 'R151', 'R152', 'R153', 'R154', 'R155', 'R156', 'TP37', 'TP38', 'TP39', 'U49']
- removed refs: []
- value changed: [('C7', '22uF 16V (+5V_BUCK; C_5V <= C_', '22uF 50V X7R 2220 (+5V_BUCK, ECO-PWR-1 I'), ('C8', '2.2uF 16V X7R (LDO IN)', '2.2uF 50V X7R 1206 (LDO IN, after eFuse;'), ('C9', '220uF 6.3V polymer (C_3V3 >= 5', '150uF 6.3V polymer SP-Cap C9a (2 x 150 u'), ('U2', 'TPS7B8633QKVURQ1 3.3 V 500 mA ', 'LT3086EFE 3.3 V LDO (ECO-PWR-1 candidate')]
- existing refs with pin-net changes: ['C8', 'U2']
   C8 {'1': ('+5V_BUCK', '+5V_LDO')}
   U2 {'4': ('unconnected-(U2-NC-Pad4)', 'LDO_TEMP'), '8': (None, 'GND'), '14': (None, 'unconnected-(U2-CDC-Pad14)'), '11': (None, '+3V3'), '9': (None, 'GND'), '16': (None, 'GND'), '13': (None, 'LDO_RPG'), '15': (None, 'LDO_ILIM'), '2': ('+5V_BUCK', 'PG_3V3'), '1': ('+5V_BUCK', 'GND'), '10': (None, '+3V3'), '5': ('+3V3', '+5V_LDO'), '6': (None, '+5V_LDO'), '7': (None, '+5V_LDO'), '3': ('GND', 'unconnected-(U2-TRACK-Pad3)'), '17': (None, 'GND'), '12': (None, 'LDO_SET')}
