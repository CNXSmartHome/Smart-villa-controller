"""A16: candidate PCB B for ECO-VAR-1 (R30/R31 100k +3V3 -> RB_RX / FA_RX). Copies the baseline svc_cpu.kicad_pcb unchanged and
inserts two 0603 resistors cloned from the baseline R29 footprint block (same library footprint, B.Cu like every 0603 on PCB B),
with new UUIDs, new reference/value and pad nets. Placement: free B.Cu area between U4/U5 (THVD2410 RO) and U1 (ESP32 IO15/IO18),
outside the U1 courtyard/antenna keep-out and outside the M3 mounting-hole keep-out at (168.0, 103.5) (Edge.Cuts r1.6, Cmts.User r3.5). Baseline PCB is not modified. Board stays unrouted."""
import re, uuid, os
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
SRC = f'{B}/svc_cpu.kicad_pcb'; DST = f'{B}/candidates/a15_var1/svc_cpu_var1.kicad_pcb'
NEW = [('R30', 168.000, 108.500, '+3V3', 'RB_RX', '100k (RB_RX idle high, populated all variants, ECO-VAR-1)'),
       ('R31', 168.000, 111.000, '+3V3', 'FA_RX', '100k (FA_RX idle high, populated all variants, ECO-VAR-1)')]
s = open(SRC).read()
parts = re.split(r'(?=\n\t\(footprint )', s)
tpl = [p for p in parts if '(property "Reference" "R29"' in p]; assert len(tpl) == 1; tpl = tpl[0]
assert '(at 140.780 105.030)' in tpl and tpl.count('(net "') == 2
for ref, *_ in NEW: assert f'(property "Reference" "{ref}"' not in s, ref
for n in ('+3V3', 'RB_RX', 'FA_RX'): assert f'(net "{n}")' in s, n
out = []
for ref, x, y, n1, n2, val in NEW:
    f = re.sub(r'\(uuid "[0-9a-f-]+"\)', lambda m: f'(uuid "{uuid.uuid4()}")', tpl)
    f = f.replace('(at 140.780 105.030)', f'(at {x:.3f} {y:.3f})', 1)
    f = f.replace('(property "Reference" "R29"', f'(property "Reference" "{ref}"', 1)
    f = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{val}"', f, count=1)
    f = f.replace('(net "CPU_PRES2_N")', f'(net "{n1}")', 1).replace('(net "GND")', f'(net "{n2}")', 1)
    assert f.count(f'(net "{n1}")') == 1 and f.count(f'(net "{n2}")') == 1
    out.append(f)
last = s.rfind('\n\t(footprint ')
end = s.find('\n\t)', last) + 3            # end of the last footprint block
res = s[:end] + ''.join(out) + s[end:]
assert res.count('(footprint ') == s.count('(footprint ') + 2
open(DST, 'w').write(res)
print(f'{DST}: +{len(NEW)} footprints, {res.count("(footprint ")} total; baseline untouched')
