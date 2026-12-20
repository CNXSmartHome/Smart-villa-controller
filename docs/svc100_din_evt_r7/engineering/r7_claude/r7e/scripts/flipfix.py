"""R7E RD-171: rewrite bottom-side footprints from the X-mirrored storage (non-KiCad) to KiCad's own flip convention.
Absolute geometry is unchanged: rot' = rot + 180 and every footprint-local coordinate is negated (point reflection),
pad absolute angles are kept. Only footprints on B.Cu not connected to MAINS nets are touched."""
import sys, re
sys.path.insert(0, '../pipe'); import pcbgeom as P
src, dst = sys.argv[1:3]
MAINS = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
t = open(src).read(); out = t; n = 0; refs = []
def neg(m): return '(%s %s %s' % (m.group(1), fmt(-float(m.group(2))), fmt(-float(m.group(3))))
def fmt(v):
    v = round(v + 0.0, 6); s = ('%.6f' % v).rstrip('0').rstrip('.'); return '0' if s in ('-0', '') else s
for s, e, fp in reversed(list(P.blocks(t, 'footprint'))):
    if not re.search(r'^\(footprint "[^"]*"\s*\(layer "B\.Cu"\)', fp): continue
    nets = set(re.findall(r'\(net "([^"]*)"\)', fp))
    if nets & MAINS: continue
    assert 'primitives' not in fp and not re.search(r'\(zone\s', fp), 'unsupported content'
    m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', fp)
    r = float(m.group(3) or 0) + 180.0
    while r > 180: r -= 360
    while r <= -180: r += 360
    head = '\n\t\t(at %s %s%s)' % (m.group(1), m.group(2), '' if abs(r) < 1e-9 else ' ' + fmt(r))
    body = fp[m.end():]
    body = re.sub(r'\((start|end|mid|center|xy) ([-\d.]+) ([-\d.]+)', neg, body)
    body = re.sub(r'\((at) ([-\d.]+) ([-\d.]+)', neg, body)
    # pad angles: KiCad stores pad angle = fp_rot - lib_angle; fp_rot changed by 180 -> pad angle + 180 (all pads here are 180-symmetric)
    def padang(mm):
        blk = mm.group(0)
        def fix(q):
            a = float(q.group(3) or 0) + 180.0
            while a > 180: a -= 360
            while a <= -180: a += 360
            return '(at %s %s%s)' % (q.group(1), q.group(2), '' if abs(a) < 1e-9 else ' ' + fmt(a))
        return re.sub(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', fix, blk, count=1)
    body = re.sub(r'\(pad "[^"]*" \w+ \w+\s*\(at [^)]*\)', padang, body)
    nf = fp[:m.start()] + head + body
    out = out[:s] + nf + out[e:]; n += 1
    refs.append(re.search(r'"Reference" "([^"]+)"', fp).group(1))
open(dst, 'w').write(out); print('converted', n)
