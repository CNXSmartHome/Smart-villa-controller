#!/usr/bin/env python3
"""pw_check.py BOARD : RD-115 power-width gate.
Lists every track of +5V / +5V_PSU / RLY_5V narrower than 0.8 mm, every track on In1/In2
(RD-114: inner layers are planes only; GND tracks on In1 are reported as info), and the vias of the power nets
smaller than 0.6/0.3 mm. Exit status 1 if any power track < 0.8 mm or any non-GND track on In1/In2."""
import re, sys

PW = {'+5V', '+5V_PSU', 'RLY_5V'}
s = open(sys.argv[1]).read()
seg = re.compile(r'\(segment\s+\(start ([\d.-]+) ([\d.-]+)\)\s+\(end ([\d.-]+) ([\d.-]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net "([^"]+)"\)')
via = re.compile(r'\(via\b\s+\(at ([\d.-]+) ([\d.-]+)\)\s+\(size ([\d.]+)\)\s+\(drill ([\d.]+)\).*?\(net "([^"]+)"\)', re.S)
bad = 0
for x1, y1, x2, y2, w, L, n in seg.findall(s):
    if n in PW and float(w) < 0.8 - 1e-6:
        print('NARROW-POWER %-8s w=%s %s (%s,%s)-(%s,%s)' % (n, w, L, x1, y1, x2, y2)); bad += 1
    if L in ('In1.Cu', 'In2.Cu'):
        tag = 'INFO-GND-ON-In1' if (L == 'In1.Cu' and n == 'GND') else 'INNER-TRACK'
        if tag == 'INNER-TRACK': bad += 1
        print('%s %-8s w=%s %s (%s,%s)-(%s,%s)' % (tag, n, w, L, x1, y1, x2, y2))
for x, y, d, dr, n in via.findall(s):
    if n in PW and (float(d) < 0.6 - 1e-6 or float(dr) < 0.3 - 1e-6):
        print('SMALL-POWER-VIA %s %s/%s at (%s,%s)' % (n, d, dr, x, y)); bad += 1
print('RESULT', 'FAIL' if bad else 'PASS', bad)
sys.exit(1 if bad else 0)
