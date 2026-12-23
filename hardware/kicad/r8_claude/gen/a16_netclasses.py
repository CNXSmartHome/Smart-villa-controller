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
}
MAP = {'pwr': {
    'PWR_MAIN': ['/24V_IN', '/24V_F', '/24V_RAIL', '/RAIL_S', '/RAIL_S_X', '/24V_OUT_SW', '/24V_OUT_SW_X'],
    'OUT_CH': ['/OUT1', '/OUT2', '/OUT3', '/OUT4', '/OUT5', '/OUT6'],
    'RB_PWR': ['/24V_RB'],
    'BUCK': ['/BUCK_SW', '/24V_BUCK', '/+5V_BUCK'],
    'FIELD_PWR': ['/24V_FIELD', '/24V_FIELD3', '/24V_IR', '/IR_LED_K'],
    'FIELD_SIG': ['/RB_A', '/RB_B', '/FA_A_T', '/FA_B_T', '/FB_A_T', '/FB_B_T', '/DI1_T', '/DI2_T', '/DI3_T', '/DI4_T',
                  '/KEYCARD_T', '/WATER1_T', '/WATER2_T', '/IR_RX_T', '/SHLD2', '/SHLD3'],
    'SAFETY': ['/KA_EN1', '/KA_EN2', '/KA_CLR', '/KA_ARM', '/KA_DLY_RC', '/KA_TRG_B', '/KA_KILL_N', '/SFL_OK', '/PWR_OK',
               '/CPU_PRESENT', '/CPU_PRES1_N', '/CPU_PRES2_N', '/GND_OK', '/GSENSE', '/OUT_FAULT_N', '/RAIL_OK_A',
               '/RAIL_OK_B', '/OV_LATCH', '/LATCH_OK', '/PG_3V3', '/PG_24V', '/EN_A', '/RAIL_G', '/RAIL_G_X', '/REV_G',
               '/CLAMP_G', '/BUCK_EN'],
}, 'cpu': {
    'FIELD_SIG': ['/RB_A', '/RB_B', '/FA_A', '/FA_B', '/FB_A', '/FB_B'],
    'SAFETY': ['/KA_ARM', '/KA_KILL_N', '/CPU_PRES1_N', '/CPU_PRES2_N', '/GSENSE', '/OUT_FAULT_N'],
}}[board]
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
ns['netclass_patterns'] = [{'netclass': c, 'pattern': n.lstrip('/')} for c, v in MAP.items() for n in v]
json.dump(j, open(p, 'w'), indent=2)
rules = ['(version 1)', '# A16-06 Rev B (reviewed): rules ADDED only; board minimums and Default unchanged.']
for n, (t, c, w) in CLS.items():
    if n in MAP:
        rules.append(f'(rule "{n}_min_width"\n  (condition "A.NetClass == \'{n}\'")\n  (constraint track_width (min {w}mm)))')
rules.append('(rule "SAFETY_vs_switching"\n  (condition "A.NetClass == \'SAFETY\' && (B.NetClass == \'BUCK\' || B.NetClass == \'OUT_CH\' || '
             'B.NetClass == \'PWR_MAIN\' || B.NetClass == \'FIELD_PWR\' || B.NetClass == \'FIELD_SIG\')")\n  (constraint clearance (min 0.6mm)))')
open(os.path.join(B, f'svc_{board}.kicad_dru'), 'w').write('\n'.join(rules) + '\n')
print(f'{board}: {sum(len(v) for v in MAP.values())} nets mapped to {len(MAP)} classes; all present in {NET}')
for c, v in MAP.items(): print(f'  {c}: {len(v)}')
