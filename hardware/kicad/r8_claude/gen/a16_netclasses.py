"""A16-06 Rev B: apply the reviewed net classes and custom rules to a board project (rules are only ADDED; Default
0.2/0.2 and the board minimums stay). Explicit net lists (no wildcards), every name checked against the native netlist.
Usage: a16_netclasses.py pwr|cpu  -> writes svc_<b>.kicad_pro net_settings, svc_<b>.kicad_dru, and a mapping report."""
import json, os, sys, xml.etree.ElementTree as ET
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
board = sys.argv[1]
NET = {'pwr': 'reports/a16/a16_svc_pwr_net.xml', 'cpu': 'reports/a16/a16_svc_cpu_net.xml'}[board]
nets = {n.get('name') for n in ET.parse(os.path.join(B, NET)).getroot().iter('net')}
# name, track (default routing width), clearance (applies on all layers = stricter than the outer-only spec), min width rule
CLS = {
    'PWR_MAIN':  (1.85, 0.6, 1.85),
    'OUT_CH':    (0.55, 0.6, 0.55),
    'RB_PWR':    (0.35, 0.6, 0.35),
    'BUCK':      (0.50, 0.3, 0.50),
    'FIELD_PWR': (0.30, 0.6, 0.30),
    'FIELD_SIG': (0.30, 0.6, 0.30),
    'SAFETY':    (0.20, 0.2, 0.20),
    'USB':       (0.20, 0.2, 0.20),   # 90 ohm geometry set from the fab stackup before PCB B routing
}
# RD-A16-07: every net is classified (audit CSV); explicit names, reason per group.
SAFETY_PWR = ['KA_EN1', 'KA_EN2', 'KA_CLR', 'KA_ARM', 'KA_DLY_RC', 'KA_DLY_N', 'KA_TRG', 'KA_TRG_B', 'KA_BOTH', 'KA_KILL_N',
    'SFL_OK', 'SFL_CLK', 'SFL_CLR_N', 'SFL_D', 'SEEN_A', 'SEEN_B', 'SEEN_K', 'SEEN_A_N', 'SEEN_B_N', 'SEEN_K_N', 'ARM_SEEN_A',
    'ARM_SEEN_B', 'DROPN_A', 'DROPN_B', 'DROPN_K', 'MS1_CX', 'MS1_RCX', 'MS2_CX', 'MS2_RCX',
    'PWR_OK', 'CPU_PRESENT', 'CPU_PRES1_N', 'CPU_PRES2_N', 'PRES_OK', 'GND_OK', 'GSENSE', 'GSENSE_F', 'TPS3700_INA', 'TPS3700_OUTA',
    'OUT_FAULT_N', 'RAIL_OK', 'RAIL_OK_A', 'RAIL_OK_B', 'TRIP_OK', 'FR_OK', 'FLT_REL', 'FLT_REL_F', 'FLT_REL_N', 'EN_A', 'EN_B',
    'RAIL_G', 'RAIL_G_X', 'RAIL_DRV', 'RAIL_DRV_X', 'RAIL_B', 'RAIL_B_X', 'RAILA_CLK', 'RAILA_CLKN', 'RAILA_CT', 'RAILA_SNS',
    'RAILB_CLK', 'RAILB_CLKN', 'RAILB_CT', 'RAILB_SNS', 'REV_G',
    'OV_LATCH', 'OVLATCH_OUTA', 'OV_TRIP_N', 'OV_POR_N', 'OV_SNS', 'OVEN_B', 'CROWBAR_G', 'CLAMP_G', 'CLAMP_D', 'CLAMP_REF',
    'LATCH_OK', '+5V_LATCH', 'PG_3V3', 'PG_24V', 'UV_SENSE', 'BUCK_EN',
    'OUT1_CMD', 'OUT2_CMD', 'OUT3_CMD', 'OUT4_CMD', 'OUT5_CMD', 'OUT6_CMD', 'DRV_IN1', 'DRV_IN2', 'DRV_IN3', 'DRV_IN4', 'DRV_IN5',
    'DRV_IN6', 'DRV_IN_U3', 'DRV_IN_U4', 'AND_OUT1', 'AND_OUT2', 'AND_OUT3', 'AND_OUT4', 'AND_OUT5', 'AND_OUT6',
    'OR12', 'OR34', 'OR56', 'OR1234', 'FOFF1', 'FOFF2', 'FOFF3', 'FOFF4', 'FOFF5', 'FOFF6',
    'DRV_FLT', 'DRV_FLT_X', 'DRV_THER', 'DRV_THER_X', 'DRV_CL', 'DRV_CL_X']
MAP = {'pwr': {
    'PWR_MAIN': ['24V_IN', '24V_F', '24V_RAIL', 'RAIL_S', 'RAIL_S_X', '24V_OUT_SW', '24V_OUT_SW_X'],
    'OUT_CH': ['OUT1', 'OUT2', 'OUT3', 'OUT4', 'OUT5', 'OUT6'],
    'RB_PWR': ['24V_RB'],
    'BUCK': ['BUCK_SW', 'BUCK_CB', '24V_BUCK', '+5V_BUCK'],
    'FIELD_PWR': ['24V_FIELD', '24V_FIELD_P', '24V_FIELD3', '24V_FIELD3_P', '24V_IR', 'IR_LED_K'],
    'FIELD_SIG': ['RB_A', 'RB_B', 'FA_A', 'FA_B', 'FB_A', 'FB_B', 'FA_A_T', 'FA_B_T', 'FB_A_T', 'FB_B_T', 'DI1_T', 'DI2_T',
                  'DI3_T', 'DI4_T', 'KEYCARD_T', 'WATER1_T', 'WATER2_T', 'IR_RX_T', 'SHLD2', 'SHLD3'],
    'SAFETY': SAFETY_PWR,
}, 'cpu': {
    'FIELD_SIG': ['RB_A', 'RB_B', 'FA_A', 'FA_B', 'FB_A', 'FB_B', 'RB_BA', 'RB_BB', 'FA_BA', 'FA_BB', 'FB_BA', 'FB_BB',
                  'RB_T120', 'RB_T600', 'FA_T120', 'FA_T600', 'FB_T120', 'FB_T600'],
    'SAFETY': ['KA_ARM', 'KA_KILL_N', 'CPU_PRES1_N', 'CPU_PRES2_N', 'GSENSE', 'OUT_FAULT_N', 'FLT_REL',
               'OUT1_CMD', 'OUT2_CMD', 'OUT3_CMD', 'OUT4_CMD', 'OUT5_CMD', 'OUT6_CMD'],
    'USB': ['USB_DP', 'USB_DN'],
}}[board]
REASON = {'PWR_MAIN': 'F1 input path, 5 A design', 'OUT_CH': 'TPS4H160B output, I_LIM max 2 A, field terminal',
          'RB_PWR': 'TPS26600 RoomBus 24 V output', 'BUCK': 'buck power loop', 'FIELD_PWR': 'field 24 V after/before PTC, terminal',
          'FIELD_SIG': 'field-facing bus/input (57 V miswire)', 'SAFETY': 'hardware safety chain (KA/SFL/OVP/rail/ground/presence/output enable)',
          'USB': 'USB 2.0 pair', 'Default': None}
DEFAULT_REASON = {  # every remaining net must be listed here with its reason; anything else fails
    'GND': 'reference, L2 plane + pours', '+3V3': 'logic supply, pour/plane on L3', 'I2C_SCL': 'I2C logic', 'I2C_SDA': 'I2C logic',
    'IOX_INT_N': 'IO expander interrupt (diagnostic)', 'MODEL_ID0': 'variant strap', 'MODEL_ID1': 'variant strap',
    'DI1_IN': 'DI after series R + clamp', 'DI2_IN': 'DI after series R + clamp', 'DI3_IN': 'DI after series R + clamp',
    'DI4_IN': 'DI after series R + clamp', 'KEYCARD_IN': 'input after series R + clamp', 'WATER1': 'input after series R + clamp',
    'WATER2': 'input after series R + clamp', 'IN_ANY': 'input summary to IOX (diagnostic)', 'IR_RX': 'IR receiver logic', 'IR_TX': 'IR logic',
    'IR_G': 'IR LED FET gate', 'SVC_BTN': 'service button', 'V24_SENSE': '24 V divider to ADC (high-impedance)',
    'BUCK_FB': 'buck feedback (keep short, away from SW)', 'OUT1_RB': 'output readback divider (diagnostic)',
    'OUT2_RB': 'output readback divider (diagnostic)', 'OUT3_RB': 'output readback divider (diagnostic)', 'OUT4_RB': 'output readback divider (diagnostic)',
    'OUT5_RB': 'output readback divider (diagnostic)', 'OUT6_RB': 'output readback divider (diagnostic)', 'RAIL_RB': 'rail readback (diagnostic)',
    'RAIL_RB_X': 'rail readback (diagnostic)', 'DRV_CS': 'driver current sense (diagnostic)', 'DRV_CS_X': 'driver current sense (diagnostic)',
    'DRV_DIAG': 'driver diag enable', 'DRV_DIAG_X': 'driver diag enable', 'RB_DVDT': 'eFuse local', 'RB_ILIM': 'eFuse local',
    'RB_MODE': 'eFuse local', 'RB_SHDN': 'eFuse local enable', 'RB_PWR_FLT': 'eFuse fault (diagnostic)', 'RB_UVLO': 'eFuse local',
    'BOOT_N': 'ESP32 strap', 'ESP_EN': 'ESP32 enable/reset', 'FA_DE': 'transceiver logic', 'FA_RX': 'transceiver logic',
    'FA_TX': 'transceiver logic', 'FB_DE': 'transceiver logic', 'FB_RX': 'transceiver logic', 'FB_TX': 'transceiver logic',
    'RB_DE': 'transceiver logic', 'RB_RX': 'transceiver logic', 'RB_TX': 'transceiver logic', 'GPIO3_STRAP': 'ESP32 strap',
    'LED_PW_A': 'LED', 'LED_ST_A': 'LED', 'STATUS_LED': 'LED', 'RTC_CHG': 'RTC', 'RTC_VDD': 'RTC', 'RTC_XI': 'RTC crystal (short)',
    'RTC_XO': 'RTC crystal (short)', 'U0RXD': 'debug UART', 'U0TXD': 'debug UART', 'USB_CC1': 'USB CC', 'USB_CC2': 'USB CC',
    'USB_VBUS': 'USB 5 V (service)'}
nets = {n.lstrip('/') for n in nets}
missing = [n for v in MAP.values() for n in v if n not in nets]
if missing: sys.exit(f'nets not in the native netlist: {missing}')   # e.g. KA_KILL_N lives on PCB B only
dup = [n for n in nets if sum(n in v for v in MAP.values()) > 1]
assert not dup, dup
p = os.path.join(B, f'svc_{board}.kicad_pro'); j = json.load(open(p)); ns = j['net_settings']
base = next(c for c in ns['classes'] if c['name'] == 'Default')
ns['classes'] = [base] + [dict(base, name=n, track_width=t, clearance=c, priority=i, diff_pair_width=0.2)
                          for i, (n, (t, c, _)) in enumerate(CLS.items()) if n in MAP]
# The PCB stores net names WITHOUT the schematic sheet prefix '/', so patterns use the board names and every one must exist
# on the board (first version used '/NAME' patterns, matched nothing, and DRC silently ran with Default only).
import re
pcb_nets = set(re.findall(r'\(net "([^"]+)"\)', open(os.path.join(B, f'svc_{board}.kicad_pcb')).read()))
miss_pcb = [n.lstrip('/') for v in MAP.values() for n in v if n.lstrip('/') not in pcb_nets]
if miss_pcb: sys.exit(f'nets not on the board: {miss_pcb}')
ns['netclass_patterns'] = [{'netclass': c, 'pattern': n} for c, v in MAP.items() for n in v]
import csv
cls_of = {n: c for c, v in MAP.items() for n in v}
rows, unclassified = [], []
for n in sorted(nets):
    if n in cls_of: rows.append((n, cls_of[n], REASON[cls_of[n]]))
    elif n.startswith('unconnected-'):
        kind = 'NC pin (no internal connection)' if '-NC-' in n else 'UNUSED FUNCTIONAL pin (left open by design; no copper, no via)'
        rows.append((n, 'Default', kind))
    elif n in DEFAULT_REASON: rows.append((n, 'Default', DEFAULT_REASON[n]))
    else: unclassified.append(n)
# reviewer: unnamed nets are never auto-accepted; PCB and schematic net names must match in both directions
pcb_all = {n for n in pcb_nets if n}
sch_all = set(nets)
only_pcb, only_sch = sorted(pcb_all - sch_all), sorted(sch_all - pcb_all)
if only_pcb or only_sch: sys.exit(f'net name parity PCB vs schematic failed: only PCB {only_pcb[:10]}, only schematic {only_sch[:10]}')
if unclassified: sys.exit(f'unclassified nets (add a class or a Default reason): {unclassified}')
with open(os.path.join(B, f'reports/a16/NET_CLASS_AUDIT_{board}.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Net', 'Class', 'Reason']); w.writerows(rows)
json.dump(j, open(p, 'w'), indent=2)
rules = ['(version 1)', '# A16-06 Rev B (reviewed): rules ADDED only; board minimums and Default unchanged.']
for n, (t, c, w) in CLS.items():
    if n in MAP:
        rules.append(f'(rule "{n}_min_width"\n  (condition "A.NetClass == \'{n}\'")\n  (constraint track_width (min {w}mm)))')
rules.append('(rule "SAFETY_vs_switching"\n  (condition "A.NetClass == \'SAFETY\' && (B.NetClass == \'BUCK\' || B.NetClass == \'OUT_CH\' || '
             'B.NetClass == \'PWR_MAIN\' || B.NetClass == \'FIELD_PWR\' || B.NetClass == \'FIELD_SIG\')")\n  (constraint clearance (min 0.6mm)))')
# RD-A16-07: candidate clearance exceptions, ONLY for the reviewed adjacent pad pairs of the TPS4H160B (HTSSOP-28, 0.65 mm
# pitch). Each pair is named by reference and pad numbers (no same-footprint wildcard). Later rules take precedence in KiCad.
# U1 pads 4-5 (BUCK_EN / 24V_BUCK) are NOT excepted: FIND-RT-2 stays an open DRC error until its focused review.
EXC = {'pwr': {'U41': [(16, 17), (18, 19), (19, 20), (23, 24), (24, 25), (26, 27)], 'U45': [(19, 20), (23, 24), (24, 25), (26, 27)]}}.get(board, {})
for ref, pairs in EXC.items():
    cond = ' || '.join(f"(A.Pad_Number == '{a}' && B.Pad_Number == '{b}') || (A.Pad_Number == '{b}' && B.Pad_Number == '{a}')" for a, b in pairs)
    rules.append(f'(rule "EXC_{ref}_adjacent_pins"\n  (condition "A.Type == \'Pad\' && B.Type == \'Pad\' && A.Parent == \'{ref}\' && B.Parent == \'{ref}\' && ({cond})")\n  (constraint clearance (min 0.25mm)))')
open(os.path.join(B, f'svc_{board}.kicad_dru'), 'w').write('\n'.join(rules) + '\n')
print(f'{board}: {sum(len(v) for v in MAP.values())} nets mapped to {len(MAP)} classes; all present in {NET}')
for c, v in MAP.items(): print(f'  {c}: {len(v)}')
