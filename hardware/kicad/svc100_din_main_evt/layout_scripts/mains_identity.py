#!/usr/bin/env python3
"""Compare MAINS copper (segments + vias of AC_L AC_LF AC_N COM COM_F OUT1-4) between two boards."""
import re,sys
MA={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
def get(p):
    t=open(p).read(); S=set()
    for m in re.finditer(r'\((segment|via)\b(.*?)\n\t\)',t,re.S):
        b=m.group(2); n=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',b)
        if not n or n.group(1) not in MA: continue
        if m.group(1)=='segment':
            s=re.search(r'\(start ([-\d.]+) ([-\d.]+)\)',b).groups(); e=re.search(r'\(end ([-\d.]+) ([-\d.]+)\)',b).groups()
            w=re.search(r'\(width ([-\d.]+)\)',b).group(1); L=re.search(r'\(layer "([^"]+)"\)',b).group(1)
            S.add(('seg',n.group(1),L,w)+tuple(sorted([tuple(map(lambda v:round(float(v),4),s)),tuple(map(lambda v:round(float(v),4),e))])))
        else:
            a=re.search(r'\(at ([-\d.]+) ([-\d.]+)\)',b).groups(); S.add(('via',n.group(1))+tuple(round(float(v),4) for v in a))
    return S
A,B=get(sys.argv[1]),get(sys.argv[2])
print('A',len(A),'B',len(B),'only A',len(A-B),'only B',len(B-A),'RESULT','IDENTICAL' if A==B else 'DIFFERENT')
