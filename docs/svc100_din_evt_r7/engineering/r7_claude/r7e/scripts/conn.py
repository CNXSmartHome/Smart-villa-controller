import sys, collections; sys.path.insert(0, 'pipe'); import pcbgeom as P
B = P.load(sys.argv[1]); items, comp = P.connectivity(B)
isl = collections.defaultdict(set); pads = collections.defaultdict(list)
for it, c in zip(items, comp):
    if it.kind == 'pad' and it.net: isl[it.net].add(c); pads[it.net].append(it.label)
pc = {c for it, c in zip(items, comp) if it.kind == 'pad'}
iso = collections.Counter(it.kind for it, c in zip(items, comp) if it.kind != 'pad' and it.net and c not in pc)
unc = {n: len(s) - 1 for n, s in isl.items() if len(s) > 1}
print('nets', len(isl), 'unconnected', sum(unc.values()), unc, 'isolated', dict(iso))
for n in sorted(pads): print(' ', n, sorted(pads[n]))
