#!/usr/bin/env python3
"""EVT-R6 M1 (RD-56) hand-drawn USB pre-routing, inserted before the tool routes the pair:
- J5 USB-C: DP bridge A6-B6 in front of the pad row, DM bridge B7-A7 behind the pad row (under the receptacle body), F.Cu 0.15 mm
- D20 (B.Cu, flow-through ESD): I/O1 pin1-pin6 and I/O2 pin3-pin4 straight under the part, 0.30 mm
usage: m1_manual_stubs.py in.kicad_pcb out.kicad_pcb"""
import sys,uuid
src,dst=sys.argv[1:3]; t=open(src).read().rstrip()
segs=[('F.Cu','USB_DM',0.15,[(122.15,118.62),(122.15,119.75),(123.15,119.75),(123.15,118.62)]),
      ('F.Cu','USB_DP',0.15,[(122.65,118.62),(122.65,117.65),(123.65,117.65),(123.65,118.62)]),
      ('B.Cu','USB_DP',0.30,[(126.177,105.0875),(126.177,107.3625)]),
      ('B.Cu','USB_DM',0.30,[(128.077,105.0875),(128.077,107.3625)])]
add=''
for L,n,w,pts in segs:
    for (a,b),(c,d) in zip(pts,pts[1:]):
        add+='\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'%(a,b,c,d,w,L,n,uuid.uuid4())
assert t.endswith(')'); t=t[:-1]+add+')\n'; open(dst,'w').write(t); print('added',add.count('(segment'))
