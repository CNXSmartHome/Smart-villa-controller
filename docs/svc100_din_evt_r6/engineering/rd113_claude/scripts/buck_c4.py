"""buck_c4.py IN OUT : AP63203 bootstrap layout correction (RD-101, datasheet p.15 / Fig.25): move C4 (100 nF BST-SW)
next to U1 BST/SW pins and replace the ~14 mm SW/BST detour by short stubs. Only C4 placement and SW/BST copper change."""
import re, sys, uuid
src, dst = sys.argv[1:3]; t = open(src).read()
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
# 1. move C4 to (84.4, 102.35) rot 0: pad1 BST at x 83.625, pad2 SW at x 85.175 (directly above U1 BST/SW pins)
m = re.search(r'\n\t\(footprint "[^"]+"\n(?:(?!\n\t\(footprint).)*?\(property "Reference" "C4"', t, re.S)
a = m.start() + 2; e = bal(t, a); fp = t[a:e]
old = re.search(r'\n\t\t\(at [-\d.]+ [-\d.]+(?: [-\d.]+)?\)', fp).group(0)
fp2 = fp.replace(old, '\n\t\t(at 84.4 102.35)', 1)
# rotate text/pad angles consistently: KiCad stores absolute pad angle in (at x y angle) of pads

t = t[:a] + fp2 + t[e:]
# 2. remove BST copper and the SW branch to the old C4 position
DROP_SW = {((85.9, 102.6), (89.6, 102.6)), ((89.6, 102.6), (90.5, 103.5)), ((90.5, 103.5), (90.5, 109.8)), ((90.5, 109.8), (90.3, 110)), ((90.3, 110), (90.1, 110))}
out = []; i = 0; pat = re.compile(r'\n\t\(segment\n'); n = 0
while True:
    mm = pat.search(t, i)
    if not mm: out.append(t[i:]); break
    s0 = mm.start() + 2; e = bal(t, s0); blk = t[s0:e]; out.append(t[i:mm.start()])
    net = re.search(r'\(net "([^"]*)"\)', blk).group(1)
    st = tuple(map(float, re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', blk).groups())); en = tuple(map(float, re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', blk).groups()))
    if net == 'BST' or (net == 'SW' and ((st, en) in DROP_SW or (en, st) in DROP_SW)): n += 1
    else: out.append(t[mm.start():e])
    i = e
t = ''.join(out)
seg = lambda p, q, w, net: '\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "F.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q[0], q[1], w, net, uuid.uuid4())
new = seg((84.55, 103.86), (83.625, 102.35), 0.3, 'BST') + seg((85.175, 102.35), (85.8, 102.35), 0.6, 'SW')
k = t.find('\n\t(zone') + 1; t = t[:k] + new + t[k:]
open(dst, 'w').write(t); print('removed', n, 'segments; C4 moved to (84.4, 102.35) r0; BST + SW stubs')
