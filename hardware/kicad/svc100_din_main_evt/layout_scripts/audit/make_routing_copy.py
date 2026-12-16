#!/usr/bin/env python3
"""make_routing_copy.py — build the TEMPORARY routing board (never committed as canonical):
MAINS_ISO rule area -> tracks/vias not_allowed on all its layers; optional extra F.Cu keepouts (e.g. the USB corridor
reservation) given as NAME=x1,y1;x2,y2;... usage: make_routing_copy.py canonical.kicad_pcb out.kicad_pcb [NAME=pts ...]"""
import sys, uuid
src, dst = sys.argv[1:3]
t = open(src, encoding='utf-8').read()
i = t.index('(name "MAINS_ISO")'); j = t.index('(keepout', i); k = t.index(')\n\t\t)', j)
blk = t[j:k]; nb = blk.replace('(tracks allowed)', '(tracks not_allowed)').replace('(vias allowed)', '(vias not_allowed)')
t = t[:j] + nb + t[k:]
def ko(name, pts):
    return ('\t(zone\n\t\t(net 0)\n\t\t(net_name "")\n\t\t(layers "F.Cu")\n\t\t(uuid "%s")\n\t\t(name "%s")\n\t\t(hatch edge 0.5)\n'
            '\t\t(connect_pads\n\t\t\t(clearance 0)\n\t\t)\n\t\t(min_thickness 0.25)\n\t\t(filled_areas_thickness no)\n'
            '\t\t(keepout\n\t\t\t(tracks not_allowed)\n\t\t\t(vias not_allowed)\n\t\t\t(pads allowed)\n\t\t\t(copperpour allowed)\n\t\t\t(footprints allowed)\n\t\t)\n'
            '\t\t(placement\n\t\t\t(enabled no)\n\t\t\t(sheetname "")\n\t\t)\n\t\t(fill\n\t\t\t(thermal_gap 0.5)\n\t\t\t(thermal_bridge_width 0.5)\n\t\t)\n'
            '\t\t(polygon\n\t\t\t(pts\n\t\t\t\t%s\n\t\t\t)\n\t\t)\n\t)\n') % (uuid.uuid4(), name, ' '.join('(xy %g %g)' % p for p in pts))
add = ''
for arg in sys.argv[3:]:
    name, pts = arg.split('=', 1)
    add += ko(name, [tuple(map(float, p.split(','))) for p in pts.split(';')])
t = t.rstrip(); open(dst, 'w', encoding='utf-8').write(t[:-1] + add + ')\n')
