"""RD-A14-04: replace one footprint on a board by a KiCad library footprint (.kicad_mod, KiCad 10 format),
keeping reference, value, position/rotation, layer and the net of every pad name. Pads of the new footprint
whose name did not exist on the old one get no net (reported). Usage:
  a14_fp_swap_lib.py <board> <ref> <lib_id> <file.kicad_mod> [new value]"""
import re, sys, uuid
board, ref, libid, modf = sys.argv[1:5]; newval = sys.argv[5] if len(sys.argv) > 5 else None
t = open(board).read()
m = re.search(r'\(property "Reference" "%s"' % re.escape(ref), t); s = t.rfind('\n\t(footprint "', 0, m.start()) + 2
d = 0; k = s
while True:
    c = t[k]; d += (c == '(') - (c == ')'); k += 1
    if d == 0: break
old = t[s:k]
at = re.search(r'\n\t\t\(at ([^)]*)\)', old).group(1)
val = newval or re.search(r'\(property "Value" "([^"]*)"', old).group(1)
nets = {}
for pm in re.finditer(r'\(pad "([^"]*)"(?:(?!\n\t\t\(pad ).)*?\(net "([^"]*)"\)', old, re.S): nets.setdefault(pm.group(1), pm.group(2))
lib = open(modf).read().strip()
lines = lib.split('\n')
assert lines[0].startswith('(footprint "')
body = [l for l in lines[1:] if not re.match(r'\t\((version|generator|generator_version) ', l)]
new = ['\t(footprint "%s"' % libid]
for l in body:
    new.append('\t' + l)
    if l == '\t(layer "F.Cu")':
        new.append('\t\t(uuid "%s")' % uuid.uuid4()); new.append('\t\t(at %s)' % at)
txt = '\n'.join(new)
txt = txt.replace('(property "Reference" "REF**"', '(property "Reference" "%s"' % ref, 1)
txt = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "%s"' % val, txt, count=1)
# nets: insert before the pad's uuid line
missing = []
def addnet(pm):
    blk = pm.group(0); name = pm.group(1)
    if name in nets: return re.sub(r'(\n\t\t\t\(uuid )', '\n\t\t\t(net "%s")\\1' % nets[name], blk, count=1)
    if name: missing.append(name)
    return blk
txt = re.sub(r'\(pad "([^"]*)"(?:(?!\n\t\t\(pad )(?!\n\t\t\(embedded).)*', addnet, txt, flags=re.S)
# rotation: lib (at) has none; footprint rotation lives in the board (at x y r) - already copied
t = t[:s] + txt.lstrip('\t') + t[k:]
open(board, 'w').write(t)
print(ref, 'replaced by', libid, 'at', at, 'nets kept for', sorted(nets), 'pads without net:', missing)
