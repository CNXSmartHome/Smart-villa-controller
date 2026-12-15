#!/usr/bin/env python3
"""EVT-R3 DSN preparation for Freerouting (SELV only). MAINS copper frozen (protect); MAINS_ISO keep-outs kept on all layers
(R 8.5 mm reinforced is therefore enforced geometrically, not by Freerouting clearances). Changes vs the KiCad export:
- outer GND pours and the In2 +3V3 pour removed (KiCad fills them after routing); In1 GND stays a power plane (vias = return path)
- B.Cu enclosure-rib keep-outs removed (they forbid footprints only, tracks under the ribs are allowed)
- signal via 0.6/0.3 mm; widths: default 0.2, FIELD 0.25, POWER 0.4 (GND/+3V3/+5V...); clearance 0.2 (unchanged)
- optional: keep only a subset of nets in the network (stage A = critical circuits) and add earlier wiring as protect.
usage: prep_dsn.py in.dsn out.dsn [nets.txt|-] [protect.ses ...]"""
import re,sys
src,dst=sys.argv[1],sys.argv[2]; keep=None
if len(sys.argv)>3 and sys.argv[3]!='-': keep=set(open(sys.argv[3]).read().split())
s=open(src).read()
s=re.sub(r'\n\s*\(plane GND \(polygon (F|B)\.Cu[^)]*\)\)','',s)
s=re.sub(r'\n\s*\(plane \+3V3 \(polygon In2\.PWR[^)]*\)\)','',s)
def rib(m):
    pts=[float(x) for x in m.group(2).split()[1:]]; ys=pts[1::2]; xs=pts[0::2]
    a=0.5*abs(sum(xs[i]*ys[i-1]-xs[i-1]*ys[i] for i in range(len(xs))))/1e6
    return '' if a<200 else m.group(0)
s=re.sub(r'\n\s*\(keepout "" \(polygon (B\.Cu) ([^)]*)\)\)',rib,s)
s=s.replace('Via[0-3]_800:400_um','Via[0-3]_600:300_um')
for L in ('F.Cu','In1.GND','In2.PWR','B.Cu'): s=s.replace('(circle %s 800)'%L,'(circle %s 600)'%L)
def width(cls,w):
    global s
    i=s.index('(class %s '%cls); j=s.index('(width',i); k=s.index(')',j); s=s[:j]+'(width %d'%w+s[k:]
import os
width('POWER',int(os.environ.get('WPOW','400'))); width('FIELD',250)
if os.environ.get('WDEF'):
    i=s.index('(class kicad_default '); j=s.index('(width',i); k=s.index(')',j); s=s[:j]+'(width %s'%os.environ['WDEF']+s[k:]
for n in ('AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'):
    s=s.replace('(net %s)(type route)'%n,'(net %s)(type protect)'%n)
if keep is not None:
    MA={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
    def net(m):
        return m.group(0) if (m.group(1) in keep or m.group(1) in MA) else ''
    s=re.sub(r'\n\s*\(net (\S+)\s*\n\s*\(pins [^)]*\)\s*\)',net,s)
extra=[]
MAINSN={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
for ses in sys.argv[4:]:
    t=open(ses).read(); t=t[t.index('(network_out'):]
    for nb in re.split(r'\n\s*\(net ',t)[1:]:
        n=nb.split()[0]
        if n in MAINSN: continue
        for m in re.finditer(r'\(path (\S+) (\d+)\s+([-\d\s]+)\)',nb):
            lay,w,pts=m.groups(); P=[int(v)//10 for v in pts.split()]
            extra.append('    (wire (path %s %d  %s)(net %s)(type protect))'%(lay,int(w)//10,' '.join(map(str,P)),n))
        for m in re.finditer(r'\(via "([^"]+)" (-?\d+) (-?\d+)',nb):
            ps,x,y=m.groups(); extra.append('    (via "%s"  %d %d (net %s)(type protect))'%(ps,int(x)//10,int(y)//10,n))
if extra:
    i=s.index('(wiring')+len('(wiring'); s=s[:i]+'\n'+'\n'.join(extra)+s[i:]
open(dst,'w').write(s); print('written',dst,'protect items',len(extra),'nets',len(re.findall(r'\(net \S+\s*\n\s*\(pins',s)))
