"""movefp.py IN OUT REF=x,y,rot [...] : move/rotate footprints (pad absolute angles and text angles follow the rotation delta).
Also removes every track/via of non-plane SELV nets that touched a moved footprint's pads is NOT done here (global reroute rips)."""
import re, sys
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
t = open(sys.argv[1]).read()
for spec in sys.argv[3:]:
    ref, v = spec.split('='); x, y, r = map(float, v.split(','))
    m = re.search(r'\n\t\(footprint "[^"]+"\n(?:(?!\n\t\(footprint ).)*?\(property "Reference" "%s"' % re.escape(ref), t, re.S)
    a = m.start() + 2; e = bal(t, a); fp = t[a:e]
    at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', fp); r0 = float(at.group(3) or 0); d = r - r0
    fp = fp[:at.start()] + '\n\t\t(at %g %g %g)' % (x, y, r) + fp[at.end():]
    def rot_child(mm):
        # (point (at x y)) anchors take no angle in KiCad 10; leave them unchanged
        if fp[:mm.start()].rstrip().endswith('(point'):
            return mm.group(0)
        ang = float(mm.group(3) or 0) + d
        ang = (ang + 180) % 360 - 180
        return '%s(at %s %s %g)' % (mm.group(0)[:mm.group(0).index('(at')], mm.group(1), mm.group(2), ang)
    fp = re.sub(r'\n\t\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', rot_child, fp)
    t = t[:a] + fp + t[e:]
    print('moved', ref, '->', (x, y, r))
open(sys.argv[2], 'w').write(t)
