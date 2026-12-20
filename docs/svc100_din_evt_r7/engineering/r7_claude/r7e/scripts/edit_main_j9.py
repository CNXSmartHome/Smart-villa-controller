"""R7E RD-166: J9 2x8 2.54 mm -> 2x8 1.27 mm (Amphenol 20021511-00016T4LF) at (146.6, 92.4). SELV only; no MAINS copper touched.
Old J9 pad sites become 0.6/0.3 through vias where tracks met; signals fan out to the new pads on F.Cu (pins 1-7) and B.Cu (9-13, 12)."""
import sys, re, uuid
sys.path.insert(0, 'pipe'); import pcbgeom as P
src, dst, lib = sys.argv[1:4]
t = open(src).read()
U = lambda: str(uuid.uuid4())
# ---- 1. new J9 footprint block
i = t.find('(property "Reference" "J9"'); s = t.rfind('(footprint ', 0, i)
s0, e0, old = next(b for b in P.blocks(t, 'footprint') if b[0] == s)
uid = re.search(r'\(uuid "([^"]+)"\)', old).group(1)
L = open(lib).read()
NAME = re.match(r'\(footprint "([^"]+)"', L).group(1)
NET = {1: 'LAN_3V3', 2: 'GND', 3: 'LAN_SCLK', 4: 'GND', 5: 'LAN_MOSI', 6: 'GND', 7: 'ETH_MISO', 8: 'GND', 9: 'LAN_CS', 10: 'GND', 11: 'ETH_INT', 12: 'LAN_RST', 13: 'LAN_3V3', 14: 'GND'}
body = L[L.index('\t(attr'):L.rstrip().rindex(')')]
def addnet(m):
    n = int(m.group(1)); blk = m.group(0)
    net = '\t\t(net "%s")\n' % NET[n] if n in NET else ''
    return blk[:-2] + net + '\t\t(uuid "%s")\n\t)' % U()
body = re.sub(r'\t\(pad "(\d+)"[\s\S]*?\n\t\)', addnet, body)
body = re.sub(r'\t\(fp_line\n([\s\S]*?)\t\t\(layer "([^"]+)"\)\n\t\)', lambda m: '\t(fp_line\n' + m.group(1) + '\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)' % (m.group(2), U()), body)
props = '''	(property "Reference" "J9"
		(at 0.635 -5.185 0)
		(layer "F.SilkS")
		(uuid "%s")
		(effects
			(font
				(size 0.8 0.8)
				(thickness 0.12)
			)
		)
	)
	(property "Value" "LAN EXP 2x8 1.27mm keyed"
		(at 0.635 14.075 0)
		(layer "F.Fab")
		(uuid "%s")
		(effects
			(font
				(size 0.8 0.8)
				(thickness 0.12)
			)
		)
	)
	(property "Datasheet" ""
		(at 0 0 0)
		(layer "F.Fab")
		(hide yes)
		(uuid "%s")
		(effects
			(font
				(size 1.27 1.27)
			)
		)
	)
	(property "Description" ""
		(at 0 0 0)
		(layer "F.Fab")
		(hide yes)
		(uuid "%s")
		(effects
			(font
				(size 1.27 1.27)
			)
		)
	)
''' % (U(), U(), U(), U())
new = '(footprint "svc_din:%s"\n\t(layer "F.Cu")\n\t(uuid "%s")\n\t(at 146.6 92.4)\n' % (NAME, uid) + props + body + '\t(embedded_fonts no)\n)'
new = new.replace('\n\t', '\n\t\t').replace('\n)', '\n\t)')
t = t[:s0] + new + t[e0:]
# ---- 2. delete stubs that ended in old J9 pads (no longer needed)
DEL = [('LAN_3V3', 'B.Cu', (141.0, 108.24), (140.563, 108.24)), ('GND', 'B.Cu', (143.54, 93.0), (142.2763, 91.9396)),
       ('GND', 'B.Cu', (143.54, 93.0), (144.1042, 91.4498)), ('GND', 'F.Cu', (143.54, 108.24), (142.7152, 109.6687)),
       ('ETH_MISO', 'B.Cu', (141.0, 100.62), (142.354, 101.974)), ('ETH_MISO', 'B.Cu', (142.354, 101.974), (144.931, 101.974))]
def segkey(sg):
    a = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', sg); b = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', sg)
    p = (round(float(a.group(1)), 4), round(float(a.group(2)), 4)); q = (round(float(b.group(1)), 4), round(float(b.group(2)), 4))
    return (P._net(sg), re.search(r'\(layer "([^"]+)"\)', sg).group(1), min(p, q), max(p, q))
want = {(n, l, min(a, b), max(a, b)) for n, l, a, b in DEL}
cut = []
for ss, se, sg in P.blocks(t, 'segment'):
    if segkey(sg) in want: cut.append((ss, se))
assert len(cut) == len(DEL), (len(cut), len(DEL))
for ss, se in sorted(cut, reverse=True):
    ws = ss
    while t[ws - 1] in ' \t\n': ws -= 1
    t = t[:ws] + t[se:]
# ---- 3. vias at the old pad sites + new tracks
def seg(net, layer, p, q, w):
    return '\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q[0], q[1], w, layer, net, U())
def via(net, p):
    return '\t(via\n\t\t(at %g %g)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], net, U())
V = [('LAN_3V3', (141, 93)), ('LAN_SCLK', (141, 95.54)), ('LAN_MOSI', (141, 98.08)), ('LAN_CS', (141, 103.16)),
     ('ETH_INT', (141, 105.7)), ('LAN_3V3', (141, 108.24)), ('LAN_RST', (143.54, 105.7))]
def path(net, layer, pts, w): return ''.join(seg(net, layer, a, b, w) for a, b in zip(pts, pts[1:]))
X1, X2 = 146.6, 147.87; Y = lambda k: round(92.4 + 1.27 * k, 3)
T = ''.join(via(n, p) for n, p in V)
T += path('LAN_3V3', 'F.Cu', [(141, 93), (145.5, 93), (X1, Y(0))], 0.4)
T += path('LAN_SCLK', 'F.Cu', [(141, 95.54), (142.87, Y(1)), (X1, Y(1))], 0.2)
T += path('LAN_MOSI', 'F.Cu', [(141, 98.08), (144.14, Y(2)), (X1, Y(2))], 0.2)
T += path('ETH_MISO', 'F.Cu', [(141, 100.62), (145.41, Y(3)), (X1, Y(3))], 0.2)
T += path('ETH_MISO', 'F.Cu', [(140.5, 99.96), (141, 100.62)], 0.2)          # old F.Cu end was inside the old 1.7 mm pad
T += path('ETH_MISO', 'F.Cu', [(141, 100.62), (144.931, 101.974)], 0.2)       # replaces the removed B.Cu branch to the In2 via
T += path('LAN_CS', 'B.Cu', [(141, 103.16), (141, 101.56), (145.08, Y(4)), (X1, Y(4))], 0.2)
T += path('ETH_INT', 'B.Cu', [(141, 105.7), (142.27, 104.43), (142.27, 101.1), (144.62, Y(5)), (X1, Y(5))], 0.2)
T += path('LAN_3V3', 'B.Cu', [(141, 108.24), (142.85, 106.39), (142.85, 104.95), (144.2, 103.6), (145.7, 103.6), (145.7, 100.9), (X1, Y(6))], 0.3)
T += path('LAN_RST', 'B.Cu', [(143.54, 105.7), (145.6, 105.7), (148.9, 102.4), (148.9, Y(5)), (X2, Y(5))], 0.2)
k = t.rfind('\t(zone')
k = t.rfind('\n', 0, k) + 1
t = t[:k] + T + t[k:]
import re as _re
m=_re.search(r'\(gr_text "LAN"\s*\(at 148.27 94.89', t); assert m
t=t[:m.start()]+'(gr_text "LAN"\n\t\t(at 147.2 106.6'+t[m.end():]
open(dst, 'w').write(t)
print('ok', NAME)
