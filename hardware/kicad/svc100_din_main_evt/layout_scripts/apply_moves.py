#!/usr/bin/env python3
"""Apply {ref:[x,y]} moves to a .kicad_pcb (footprint (at) only; rotation kept). usage: apply_moves.py board moves.json"""
import re,sys,json
B=sys.argv[1]; MV=json.load(open(sys.argv[2])); MV=MV.get('moved',MV); t=open(B).read()
out=[];i=0;n=0
for m in re.finditer(r'\n\t\(footprint "',t):
    pass
def blocks(t):
    i=0
    while True:
        i=t.find('\n\t(footprint "',i)
        if i<0: return
        s=i+1;d=0;j=s
        while True:
            c=t[j]
            if c=='(': d+=1
            elif c==')':
                d-=1
                if d==0: break
            j+=1
        yield s,j+1; i=j
for s,e in reversed(list(blocks(t))):
    b=t[s:e]; r=re.search(r'\(property "Reference" "([^"]+)"',b).group(1)
    if r in MV:
        x,y=MV[r]
        b2=re.sub(r'\n(\t\t)\(at [-\d.]+ [-\d.]+((?: [-\d.]+)?)\)',lambda m:'\n%s(at %g %g%s)'%(m.group(1),x,y,m.group(2)),b,count=1)
        t=t[:s]+b2+t[e:]; n+=1
open(B,'w').write(t); print('applied',n,'of',len(MV))
