"""R7E RD-166: LAN adapter - board bottom 127.8 -> 119.2 (enclosure z 34.0), J1 = 2x8 1.27 mm shrouded header on B side
between the module socket columns, rows y 115.9 (odd) / 117.17 (even), pin 1 at x 110.955; hand-routed 2-layer + GND zones."""
import sys, re, uuid
sys.path.insert(0, 'pipe'); import pcbgeom as P
src, dst, lib = sys.argv[1:4]
t = open(src).read(); U = lambda: str(uuid.uuid4())
L = open(lib).read(); NAME = re.match(r'\(footprint "([^"]+)"', L).group(1)
NET = {1: 'LAN_3V3', 2: 'GND', 3: 'LAN_SCLK', 4: 'GND', 5: 'LAN_MOSI', 6: 'GND', 7: 'ETH_MISO', 8: 'GND', 9: 'LAN_CS', 10: 'GND', 11: 'ETH_INT', 12: 'LAN_RST', 13: 'LAN_3V3', 14: 'GND'}
FX, FY, ROT = 110.955, 115.565, 270  # KiCad B-side flip = local Y mirror
body = L[L.index('\t(attr'):L.rstrip().rindex(')')]
def fpline(m):
    blk = m.group(0)
    blk = re.sub(r'\((start|end) ([-\d.]+) ([-\d.]+)\)', lambda q: '(%s %s %g)' % (q.group(1), q.group(2), -float(q.group(3)) + 0.0), blk)
    blk = blk.replace('"F.SilkS"', '"B.SilkS"').replace('"F.Fab"', '"B.Fab"').replace('"F.CrtYd"', '"B.CrtYd"')
    return blk[:-2] + '\t\t(uuid "%s")\n\t)' % U()
body = re.sub(r'\t\(fp_line\n[\s\S]*?\n\t\)', fpline, body)
def pad(m):
    n = int(m.group(1)); blk = m.group(0)
    blk = re.sub(r'\(at ([-\d.]+) ([-\d.]+)\)', lambda q: '(at %s %g %d)' % (q.group(1), -float(q.group(2)) + 0.0, ROT), blk)
    net = '\t\t(net "%s")\n' % NET[n] if n in NET else ''
    return blk[:-2] + net + '\t\t(uuid "%s")\n\t)' % U()
body = re.sub(r'\t\(pad "(\d+)"[\s\S]*?\n\t\)', pad, body)
props = ''.join('''	(property "%s" "%s"
		(at %s)
		(layer "%s")
		%s(uuid "%s")
		(effects
			(font
				(size 0.8 0.8)
				(thickness 0.12)
			)
			(justify mirror)
		)
	)
''' % (k, v, at, ly, '(hide yes)\n\t\t' if hid else '', U()) for k, v, at, ly, hid in
    [('Reference', 'J1', '1.935 4.355 %d' % ROT, 'B.SilkS', 0), ('Value', 'LAN EXP 2x8 1.27mm keyed', '0.635 -14.075 %d' % ROT, 'B.Fab', 0),
     ('Footprint', 'svc_din:' + NAME, '0 0 %d' % ROT, 'B.Fab', 1), ('Datasheet', '', '0 0 %d' % ROT, 'B.Fab', 1), ('Description', '', '0 0 %d' % ROT, 'B.Fab', 1),
     ('MPN', 'Amphenol 20021511-00016T4LF', '0 0 %d' % ROT, 'B.Fab', 1)])
fp = '\t(footprint "svc_din:%s"\n\t\t(layer "B.Cu")\n\t\t(uuid "%s")\n\t\t(at %g %g %d)\n' % (NAME, U(), FX, FY, ROT) + \
     (props + body).replace('\n\t', '\n\t\t').replace('\t(property', '\t\t(property', 1) + '\t\t(embedded_fonts no)\n\t)\n'
fp = fp.replace('\t\t\t(property "Reference"', '\t\t(property "Reference"')
k = t.rfind('\t(footprint'); k = t.rfind('\n', 0, k) + 1
t = t[:k] + fp + t[k:]
def seg(net, layer, p, q, w):
    return '\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q[0], q[1], w, layer, net, U())
def path(net, layer, pts, w): return ''.join(seg(net, layer, a, b, w) for a, b in zip(pts, pts[1:]))
x = lambda k: round(FX + 1.27 * k, 3); YO, YE = FY, round(FY + 1.27, 3)
T = ''
T += path('LAN_SCLK', 'F.Cu', [(x(1), YO), (x(1), 110.62), (105.24, 110.62)], 0.2)
T += path('LAN_MOSI', 'F.Cu', [(x(2), YO), (x(2), 108.08), (105.24, 108.08)], 0.2)
T += path('ETH_MISO', 'F.Cu', [(x(3), YO), (x(3), 112.0), (124.4, 112.0), (124.4, 115.7), (125.56, 115.7)], 0.2)
T += path('LAN_CS', 'B.Cu', [(x(4), YO), (x(4), 113.16), (105.24, 113.16)], 0.2)
T += path('ETH_INT', 'B.Cu', [(x(5), YO), (x(5), 111.9), (103.5, 111.9), (103.5, 115.7), (105.24, 115.7)], 0.2)
T += path('LAN_3V3', 'B.Cu', [(x(6), YO), (x(6), 105.0), (124.3, 105.0), (125.56, 105.54)], 0.3)
T += path('LAN_3V3', 'B.Cu', [(x(0), YO), (109.7, YE), (109.7, 118.5), (101.5, 118.5), (101.5, 101.0), (124.3, 101.0), (124.3, 105.0)], 0.3)
T += path('LAN_3V3', 'B.Cu', [(125.56, 105.54), (125.56, 108.08)], 0.3)
T += path('LAN_3V3', 'F.Cu', [(120.525, 109.4), (120.35, 106.4), (120.35, 104.6), (124.6, 104.6), (125.56, 105.54)], 0.3)
T += path('LAN_RST', 'F.Cu', [(x(5), YE), (x(5), 118.5), (127.2, 118.5), (127.2, 113.16), (125.56, 113.16)], 0.2)
def zone(layer):
    return '''	(zone
		(net "GND")
		(layer "%s")
		(uuid "%s")
		(name "GND_%s")
		(hatch edge 0.5)
		(connect_pads
			(clearance 0.25)
		)
		(min_thickness 0.2)
		(filled_areas_thickness no)
		(fill
			(thermal_gap 0.3)
			(thermal_bridge_width 0.3)
		)
		(polygon
			(pts
				(xy 100.3 100.3) (xy 131.7 100.3) (xy 131.7 118.9) (xy 100.3 118.9)
			)
		)
	)
''' % (layer, U(), layer.replace('.', ''))
T += zone('F.Cu') + zone('B.Cu')
k = t.rstrip().rindex(')')
t = t[:k] + T + t[k:]
open(dst, 'w').write(t); print('ok')
