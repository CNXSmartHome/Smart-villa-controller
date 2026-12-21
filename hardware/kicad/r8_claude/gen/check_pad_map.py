"""Symbol-pin <-> footprint-pad mapping check (RD-A8-09). Reads a KiCad netlist (libparts pins + component footprints) and the
footprint files (KiCad official library checkout + CNX.pretty). Reports per component: symbol pins without a pad, pads without a
symbol pin (e.g. exposed pads), missing footprints. Usage: check_pad_map.py <net.xml> <kicad-footprints dir> <CNX.pretty> <report.md>"""
import sys, os, re, collections, xml.etree.ElementTree as ET
net, fpdir, cnx, out = sys.argv[1:5]
r = ET.parse(net).getroot()
libpins = {}
for lp in r.iter('libpart'):
    libpins[(lp.get('lib'), lp.get('part'))] = sorted({p.get('num') for p in lp.iter('pin')})
cache = {}
def pads(fp):
    if fp in cache: return cache[fp]
    lib, name = fp.split(':', 1)
    path = os.path.join(cnx if lib == 'CNX' else os.path.join(fpdir, lib + '.pretty'), name + '.kicad_mod')
    if not os.path.exists(path): cache[fp] = None; return None
    t = open(path).read()
    ps = set(m.strip('"') for m in re.findall(r'\(pad\s+("[^"]*"|[^\s()]+)', t)); ps.discard('')
    cache[fp] = ps; return ps
rows, miss, issues = [], set(), 0
seen = set()
for c in r.iter('comp'):
    ref = c.get('ref')
    if ref.startswith('#'): continue
    fp = c.findtext('footprint') or ''
    ls = c.find('libsource'); key = (ls.get('lib'), ls.get('part'))
    sp = set(libpins.get(key, []))
    p = pads(fp)
    if p is None: miss.add(fp); rows.append((ref, fp, 'FOOTPRINT NOT FOUND', '', '')); issues += 1; continue
    a = sorted(sp - p, key=lambda x: (len(x), x)); b = sorted(p - sp, key=lambda x: (len(x), x))
    sig = (fp, key)
    if (a or b) and sig not in seen:
        seen.add(sig); issues += 1
        rows.append((ref, fp, f'{key[0]}:{key[1]}', ','.join(a) or '-', ','.join(b) or '-'))
with open(out, 'w') as f:
    f.write(f'# Symbol-pin / footprint-pad mapping check — {os.path.basename(net)}\n\n')
    f.write('Footprints: KiCad official library (GitHub KiCad/kicad-footprints, master, sparse checkout) + project CNX.pretty.\n\n')
    f.write('| first ref | footprint | symbol | symbol pins without pad | pads without symbol pin |\n|---|---|---|---|---|\n')
    for row in rows: f.write('| ' + ' | '.join(row) + ' |\n')
    f.write(f'\nUnique mismatching symbol/footprint pairs: {issues}; footprints not found: {sorted(miss) or "none"}\n')
print(f'{os.path.basename(net)}: {issues} unique issues, missing fp {len(miss)}')
