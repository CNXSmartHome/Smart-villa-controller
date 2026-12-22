"""Model-level courtyard check used during scripted placement: same-side SMD pairs and any pair involving a THT connector."""
import sys
board, pcb, ext = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.argv = ['x', board, pcb, '/tmp/_chk.kicad_pcb', '/tmp/_chk.md'] + ext
src = open(__file__.replace('a8_overlap_check.py', 'a8_place.py')).read().replace("print('\\n'.join(rep))", "")
g = {}; exec(src, g)
FP = g['FP']; R = {r: (g['occ_rect'](r), FP[r]['side'], r.startswith('J')) for r in FP if FP[r]['pos']}
L = list(R.items()); bad = []
for i, (a, (ra, sa, ta)) in enumerate(L):
    for b, (rb, sb, tb) in L[i + 1:]:
        if (sa == sb or ta or tb) and not (ra[2] <= rb[0] + 0.01 or rb[2] <= ra[0] + 0.01 or ra[3] <= rb[1] + 0.01 or rb[3] <= ra[1] + 0.01):
            bad.append((a, b))
print(board, 'model courtyard overlaps:', len(bad), bad[:10])
