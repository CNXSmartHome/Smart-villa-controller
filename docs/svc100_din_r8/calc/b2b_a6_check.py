"""A5 B2B (2x36, 2.54 mm) adjacency single-fault matrix. Adjacent = same row +-1 position or the opposite pin of the same column
(solder bridge / bent pin / contamination). Diagonal neighbours reported separately (lower likelihood, still listed)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../hardware/kicad/r8_claude/gen'))
from a6_common import B2B
SAFETY = {'KA_ARM', 'KA_KILL_N', 'FLT_REL', 'OUT_FAULT_N'} | {f'OUT{k}_CMD' for k in range(1, 7)}
PRES = {'CPU_PRES1_N', 'CPU_PRES2_N', 'GSENSE'}
N = len(B2B)
def adj(p):
    r = [q for q in (p - 2, p + 2) if 1 <= q <= N]
    r.append(p + 1 if p % 2 else p - 1)
    return r
def diag(p):
    o = p + 1 if p % 2 else p - 1
    return [q for q in (o - 2, o + 2) if 1 <= q <= N]
fails = []
print('| pin | net | adjacent nets | diagonal nets | rule | result |\n|---|---|---|---|---|---|')
for p in range(1, N + 1):
    n = B2B[p]; a = [B2B[q] for q in adj(p)]; d = [B2B[q] for q in diag(p)]
    if n in SAFETY: rule, ok = 'all adjacent = GND', all(x == 'GND' for x in a)
    elif n in PRES: rule, ok = 'all adjacent = NC', all(x == 'NC' for x in a)
    elif n == '+3V3': rule, ok = 'no adjacent safety/PRES', not any(x in SAFETY | PRES for x in a)
    else: rule, ok = '-', True
    if not ok: fails.append(p)
    print(f'| {p} | {n} | {", ".join(a)} | {", ".join(d)} | {rule} | {"OK" if ok else "FAIL"} |')
print(f'\nRule failures: {fails or "none"}')
dg = [(p, B2B[p], B2B[q]) for p in range(1, N + 1) if B2B[p] in SAFETY | PRES for q in diag(p) if B2B[q] not in ('GND', 'NC')]
print('Diagonal non-GND/NC neighbours of safety/PRES pins (residual, layout/assembly):', dg or 'none')
