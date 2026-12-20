"""lockdiff.py REF NEW : copper (tracks, vias), footprint placement and zone outline comparison; lists nets whose
track/via copper changed and asserts that none of the locked nets changed."""
import sys, re, math; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ed import Ed
LOCK = ['ARM_B','ARM_CX','ARM_Q','ARM_RC','COIL1','COIL2','COIL3','COIL4','GATE1','GATE2','GATE3','GATE4','RLY1_CTRL','RLY2_CTRL','RLY3_CTRL','RLY4_CTRL','RLY_5V','RLY_ARM','RLY_INH','RLY_INH_A','DTR','+5V','+5V_PSU','VBUS','LAN_3V3','USB_P','USB_N','GND','+3V3','SW','BST','+5V_FIELD']
A = Ed(sys.argv[1]); B = Ed(sys.argv[2])
r = lambda p: (round(p[0], 3), round(p[1], 3))
def key(E): return {(s['net'], s['layer'], round(s['w'], 3), *sorted([r(s['p']), r(s['q'])])) for s in E._segs()} | {(v['net'], 'via', round(v['size'], 3), r(v['p'])) for v in E._vias()}
ka, kb = key(A), key(B); ch = sorted({k[0] for k in ka ^ kb})
mains = sorted({n for n in ch if n.startswith('AC') or n.startswith('OUT') or n.startswith('COM')})
print('nets with changed track/via copper:', ch)
print('locked nets changed:', [n for n in ch if n in LOCK] or 'NONE')
print('MAINS-type nets changed:', mains or 'NONE')
fp = lambda E: sorted(re.findall(r'\(footprint "[^"]+"\s*\(layer "[^"]+"\)\s*\(uuid "[^"]+"\)\s*\(at [^)]+\)', E.t))
print('footprint placements identical:', fp(A) == fp(B), len(fp(A)))
zo = lambda E: sorted(re.sub(r'\s+', ' ', m) for m in re.findall(r'\(zone\s[\s\S]*?\(polygon\s*\(pts[\s\S]*?\)\s*\)', E.t))
print('zone definitions/outlines identical:', zo(A) == zo(B), len(zo(A)))
w5 = [s for s in B._segs() if s['net'] == '+5V' and s['layer'] == 'In2.Cu']
print('+5V In2: %d segs, widths %s, length %.2f mm' % (len(w5), sorted({round(s['w'], 3) for s in w5}), sum(math.dist(s['p'], s['q']) for s in w5)))
