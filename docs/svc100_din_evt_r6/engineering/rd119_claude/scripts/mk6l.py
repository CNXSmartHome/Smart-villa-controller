#!/usr/bin/env python3
"""mk6l.py IN OUT : RD-119/120/121 - convert the 4-layer C3b board into the six-layer trial board.
Stack (JLCPCB JLC06161H-7628, finished 1.55 mm +/-10 %, retrieved 2026-12-18 from the JLCPCB impedance-template API):
  L1 F.Cu  SIG   1 oz   | PP 7628 0.2104 mm Er 4.4
  L2 In1   GND   0.5 oz | core 0.40 mm Er 4.36
  L3 In2   SIG   0.5 oz | PP 7628 0.2028 mm Er 4.4
  L4 In3   +3V3  0.5 oz | core 0.40 mm Er 4.36
  L5 In4   GND   0.5 oz | PP 7628 0.2104 mm Er 4.4
  L6 B.Cu  SIG   1 oz
Changes, nothing else: layer table, stack-up, +3V3 pour In2 -> In3, new GND pour on In4 (copy of the In1 outline/settings),
MAINS_ISO keep-out extended to all six copper layers, zone fills dropped (native refill regenerates them).
Footprints, pads, MAINS copper, tracks, vias, nets and every other zone are copied unchanged."""
import re, sys, uuid
s = open(sys.argv[1]).read()

def bal(t, i):
    d = 0
    for j in range(i, len(t)):
        if t[j] == '(': d += 1
        elif t[j] == ')':
            d -= 1
            if d == 0: return j + 1

# 1. layer table
old = '''		(0 "F.Cu" signal)
		(4 "In1.Cu" power "In1.GND")
		(6 "In2.Cu" mixed "In2.PWR")
		(2 "B.Cu" signal)'''
new = '''		(0 "F.Cu" signal)
		(4 "In1.Cu" power "In1.GND")
		(6 "In2.Cu" signal "In2.SIG")
		(8 "In3.Cu" power "In3.PWR")
		(10 "In4.Cu" power "In4.GND")
		(2 "B.Cu" signal)'''
assert old in s; s = s.replace(old, new, 1)

# 2. stack-up
i = s.index('(layer "F.Cu"\n\t\t\t\t(type "copper")'); i = s.rindex('\t\t\t(layer "F.Cu"', 0, i + 20)
j = s.index('\t\t\t(layer "B.Mask"')
def cu(n, t): return '\t\t\t(layer "%s"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness %s)\n\t\t\t)\n' % (n, t)
def de(k, typ, t, mat, er): return ('\t\t\t(layer "dielectric %d"\n\t\t\t\t(type "%s")\n\t\t\t\t(thickness %s)\n\t\t\t\t(material "%s")\n'
                                    '\t\t\t\t(epsilon_r %s)\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n') % (k, typ, t, mat, er)
stack = (cu('F.Cu', '0.035') + de(1, 'prepreg', '0.2104', '7628', '4.4') + cu('In1.Cu', '0.0152') +
         de(2, 'core', '0.4', 'FR4', '4.36') + cu('In2.Cu', '0.0152') + de(3, 'prepreg', '0.2028', '7628', '4.4') +
         cu('In3.Cu', '0.0152') + de(4, 'core', '0.4', 'FR4', '4.36') + cu('In4.Cu', '0.0152') +
         de(5, 'prepreg', '0.2104', '7628', '4.4') + cu('B.Cu', '0.035'))
s = s[:i] + stack + s[j:]

# 3./4./5. zones
zones = [m.start() + 1 for m in re.finditer(r'\n\t\(zone\n', s)]
out = []; last = 0; gnd_in1 = None
for z in zones:
    e = bal(s, z); blk = s[z:e]
    blk = re.sub(r'\n\t\t\(filled_polygon\n(?:\t\t\t.*\n)*?\t\t\)', '', blk)
    name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
    if name == '3V3_In2Cu':
        blk = blk.replace('(layer "In2.Cu")', '(layer "In3.Cu")', 1).replace('(name "3V3_In2Cu")', '(name "3V3_In3Cu")', 1)
    if name == 'MAINS_ISO':
        blk = blk.replace('(layers "F.Cu" "B.Cu" "In1.Cu" "In2.Cu")', '(layers "F.Cu" "B.Cu" "In1.Cu" "In2.Cu" "In3.Cu" "In4.Cu")', 1)
        assert '"In4.Cu"' in blk
    if name == 'GND_In1Cu':
        gnd_in1 = blk
    out.append(s[last:z]); out.append(blk); last = e
out.append(s[last:]); s = ''.join(out)
assert gnd_in1
g4 = gnd_in1.replace('(layer "In1.Cu")', '(layer "In4.Cu")', 1).replace('(name "GND_In1Cu")', '(name "GND_In4Cu")', 1)
g4 = re.sub(r'\(uuid "[^"]+"\)', '(uuid "%s")' % uuid.uuid4(), g4, 1)
k = s.index('\n\t(zone\n') + 1
s = s[:k] + g4 + '\n' + s[k:]
s = s.replace('(thickness 1.6)\n\t\t(legacy_teardrops no)', '(thickness 1.555)\n\t\t(legacy_teardrops no)', 1)
open(sys.argv[2], 'w').write(s)
print('ok')
