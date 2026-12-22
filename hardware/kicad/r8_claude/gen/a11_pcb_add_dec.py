"""RD-A11-04 PCB: the KiCad MCP 'Update PCB from schematic' run also re-assigned nets on 9 pads that the schematic leaves
unconnected (J3-6, J4-4, J8-2/3/4 ...), so its board is NOT used. Instead: start from the pre-sync board (parity 0 mismatches)
and append only the 25 new C62-C86 footprint blocks taken from the synced board. No existing item is moved or changed.
Usage: a11_pcb_add_dec.py <pre_sync.kicad_pcb> <synced.kicad_pcb> <out.kicad_pcb>"""
import sys, re
def top(s):
    out = []; d = 0; st = None; q = False; esc = False
    for n, c in enumerate(s):
        if q:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': q = False
            continue
        if c == '"': q = True
        elif c == '(':
            d += 1
            if d == 2: st = n
        elif c == ')':
            if d == 2: out.append((st, n + 1))
            d -= 1
    return out
pre, syn, outp = sys.argv[1:4]
A = open(pre).read(); S = open(syn).read()
blk = [S[a:b] for a, b in top(S) if S[a:b].startswith('(footprint')]
new = [x for x in blk if re.search(r'\(property "Reference" "C(6[2-9]|7\d|8[0-6])"', x)]
assert len(new) == 25, len(new)
refsA = set(re.findall(r'\(property "Reference" "([^"]+)"', A))
assert not any(re.search(r'"Reference" "([^"]+)"', x).group(1) in refsA for x in new)
last_fp = max(b for a, b in top(A) if A[a:b].startswith('(footprint'))
out = A[:last_fp] + ''.join('\n\t' + x for x in new) + A[last_fp:]
open(outp, 'w').write(out)
print('added', len(new), 'footprints; nets used:', sorted(set(n for x in new for n in re.findall(r'\(net (?:\d+ )?"([^"]+)"\)', x))))
for x in new: print(re.search(r'"Reference" "([^"]+)"', x).group(1), re.search(r'\(at ([^)]*)\)', x).group(1))
