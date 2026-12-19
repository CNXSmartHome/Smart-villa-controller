"""RD-124 USB Zdiff on JLC06161H-7628 (L1 over L2 GND: PP 7628 0.2104 mm, Er 4.4 per JLCPCB template; outer Cu 0.035 mm).
Uses the R6 2-D FD solver unchanged (imported). No solder mask modelled (conservative-high, a few ohm)."""
import sys; sys.path.insert(0,'/home/claude/r6')
import importlib.util
spec=importlib.util.spec_from_file_location('fd','/home/claude/r6/fd_diffpair.py')
src=open('/home/claude/r6/fd_diffpair.py').read().split("H,T=0.2104,0.035")[0]
ns={}; exec(src, ns)
z=ns['z']; H,T=0.2104,0.035
print('validation single W0.35 Er4.4 Z0 = %.1f'%z(0.35,0,H,T,4.4,single=True), flush=True)
for er in (4.4,):
    for W,S in [(0.30,0.15),(0.28,0.15),(0.32,0.15),(0.30,0.13),(0.30,0.17)]:
        zo=z(W,S,H,T,er); print('JLC06161H-7628 L1/L2 Er %.2f W %.2f S %.2f Zdiff %.1f'%(er,W,S,2*zo), flush=True)
