"""drcwarn_cmp.py REF.rpt NEW.rpt : item-by-item comparison of DRC violations (type, rule/severity line, every item line
with its position and reference). Reports multiset differences; exit text 'IDENTICAL' when none."""
import sys, collections, re
def parse(f):
    L = open(f).read().split('\n'); out = []; cur = None
    for l in L:
        if l.startswith('** Found') and 'unconnected' in l: break
        if l.startswith('['):
            if cur: out.append(tuple(cur))
            cur = [l.strip()]
        elif cur is not None and l.startswith('    '):
            cur.append(l.strip())
    if cur: out.append(tuple(cur))
    return out
a, b = parse(sys.argv[1]), parse(sys.argv[2])
ca, cb = collections.Counter(a), collections.Counter(b)
print('REF', sys.argv[1], len(a), 'violations; NEW', sys.argv[2], len(b), 'violations')
ty = lambda c: collections.Counter(re.match(r'\[(\w+)\]', x[0]).group(1) for x in c.elements())
print('by type REF', dict(ty(ca)), '\nby type NEW', dict(ty(cb)))
only_a, only_b = ca - cb, cb - ca
for x in only_a.elements(): print('ONLY IN REF:', ' | '.join(x))
for x in only_b.elements(): print('ONLY IN NEW:', ' | '.join(x))
print('IDENTICAL (type, rule, positions, references)' if not only_a and not only_b else 'DIFFERENT: %d only-in-REF, %d only-in-NEW' % (sum(only_a.values()), sum(only_b.values())))
