"""postfix.py IN OUT : RD-143 fixes applied after routing: solid zone connection for J5 shield pads, J6.6, R56.2
(starved thermals), remove LAN_3V3 stub left at the old R122.1 position."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); import ed
E = ed.Ed(sys.argv[1])
print('J5 SH', ed.pad_zone_connect(E, 'J5', 'SH'), 'J6.6', ed.pad_zone_connect(E, 'J6', '6'), 'R56.2', ed.pad_zone_connect(E, 'R56', '2'))
n = E.delete(segs=lambda d: d['net'] == 'LAN_3V3' and d['layer'] == 'F.Cu' and abs(min(d['p'][1], d['q'][1]) - 114.6) < 0.05 and 128.0 < min(d['p'][0], d['q'][0]) < 129.5 and max(d['p'][0],d['q'][0]) < 129.6)
print('LAN_3V3 stub segs removed', n)
E.save(sys.argv[2])
