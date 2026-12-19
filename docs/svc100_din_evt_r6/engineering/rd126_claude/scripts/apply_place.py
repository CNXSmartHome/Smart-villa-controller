"""apply_place.py BASE place.json OUT : apply placement (movefp semantics) and strip all SELV copper except MAINS and the
accepted buck SW/BST/+5V-CIN copper (RD-107). Zones and footprints otherwise untouched."""
import sys, os, re, json, subprocess
H = os.path.dirname(os.path.abspath(__file__))
KEEP = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4','SW','BST'}
base, pj, out = sys.argv[1:4]
pl = json.load(open(pj))['place']
specs = ['%s=%.3f,%.3f,%d' % (r, x, y, rot) for r, (x, y, rot) in pl.items()]
tmp = out + '.mv'
subprocess.run([sys.executable, H + '/movefp.py', base, tmp] + specs, check=True, capture_output=True)
t = open(tmp).read(); os.remove(tmp)
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
res = []; i = 0; pat = re.compile(r'\n\t\((segment|arc|via)\n'); kept = rm = 0
while True:
    m = pat.search(t, i)
    if not m: res.append(t[i:]); break
    s0 = m.start() + 2; e = bal(t, s0); blk = t[s0:e]; res.append(t[i:m.start()])
    n = re.search(r'\(net "([^"]*)"\)', blk); n = n.group(1) if n else ''
    if n in KEEP: res.append(t[m.start():e]); kept += 1
    else: rm += 1
    i = e
open(out, 'w').write(''.join(res)); print('moved', len(specs), 'kept copper', kept, 'removed', rm)
