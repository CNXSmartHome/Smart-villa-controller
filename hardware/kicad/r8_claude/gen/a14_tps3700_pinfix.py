"""RD-A14-01 / IR-SYM-01: TPS3700DDC pin numbers were swapped in the CNX symbol (INA+ was 4, INB- was 3).
TI TPS3700 Pin Functions (DDC): 1 OUTA, 2 GND, 3 INA+, 4 INB-, 5 VDD, 6 OUTB.
In-place fix of the accepted baseline (no regeneration, UUIDs kept):
  - schematic lib_symbol CNX:TPS3700DDC: pin INA+ -> number 3, INB- -> number 4 (pin positions unchanged, so every net keeps its function)
  - intended.json: swap the :3/:4 entries of each TPS3700 instance
  - PCB: swap the nets of pad 3 and pad 4 of each TPS3700 footprint (board is unrouted: no tracks to move)
Usage: a14_tps3700_pinfix.py <sch> <pcb>"""
import re, sys, json
sch, pcb = sys.argv[1], sys.argv[2]
t = open(sch).read()
i = t.index('(symbol "CNX:TPS3700DDC"'); j = t.index('(symbol "', t.index('(symbol "TPS3700DDC_1_1"', i) + 30)
blk = t[i:j]
a = re.search(r'\(name "INA\+" \(effects \(font \(size 1\.27 1\.27\)\)\)\) \(number "4"', blk)
b = re.search(r'\(name "INB-" \(effects \(font \(size 1\.27 1\.27\)\)\)\) \(number "3"', blk)
assert a and b, 'symbol already fixed or format changed'
blk = blk.replace(a.group(0), a.group(0)[:-2] + '3"').replace(b.group(0), b.group(0)[:-2] + '4"')
t = t[:i] + blk + t[j:]
refs = sorted(set(re.findall(r'\(lib_id "CNX:TPS3700DDC"\).*?\(property "Reference" "([^"]+)"', t)))
open(sch, 'w').write(t)
ij = sch + '.intended.json'; d = json.load(open(ij))
for r in refs:
    d[f'{r}:3'], d[f'{r}:4'] = d[f'{r}:4'], d[f'{r}:3']
json.dump(d, open(ij, "w"), indent=0)
p = open(pcb).read()
for r in refs:
    m = re.search(r'\(property "Reference" "%s"' % re.escape(r), p); s0 = p.rfind('(footprint ', 0, m.start())
    d0 = 0; k = s0
    while True:
        c = p[k]; d0 += (c == '(') - (c == ')'); k += 1
        if d0 == 0: break
    fp = p[s0:k]
    pads = {n: re.search(r'(\(pad "%s" .*?)(\(net (?:\d+ )?"[^"]*"\))' % n, fp, re.S) for n in ('3', '4')}
    n3, n4 = pads['3'].group(2), pads['4'].group(2)
    fp2 = fp.replace(pads['3'].group(0), pads['3'].group(1) + '@@N4@@', 1).replace(pads['4'].group(0), pads['4'].group(1) + '@@N3@@', 1)
    fp2 = fp2.replace('@@N4@@', n4).replace('@@N3@@', n3)
    p = p[:s0] + fp2 + p[k:]
    print(r, 'pad3', n3, '<->', 'pad4', n4)
open(pcb, 'w').write(p)
print('fixed', refs)
# The project library CNX.kicad_sym (TPS3700DDC entry) was corrected the same way (INA+ -> 3, INB- -> 4) in the same commit.
