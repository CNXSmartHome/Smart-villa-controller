#!/usr/bin/env python3
"""Replace all segments/vias of the given nets in BASE with those from ROUTED. usage: netsync.py base routed out NET..."""
import sys,re
base,rt,out=sys.argv[1:4];N=set(sys.argv[4:])
def items(t):
    for m in re.finditer(r'\n\t\((segment|via|arc)\b',t):
        s=m.start()+1;d=0;k=s
        while True:
            c=t[k]
            if c=='(':d+=1
            elif c==')':
                d-=1
                if d==0:break
            k+=1
        yield s,k+1,t[s:k+1]
def net(b): m=re.search(r'\(net "([^"]*)"\)',b);return m.group(1) if m else None
tb=open(base).read();tr=open(rt).read()
keep=[];last=0;rm=0
for s,e,b in items(tb):
    if net(b) in N: keep.append(tb[last:s].rstrip('\t'));last=e;rm+=1
out_t=''.join(keep)+tb[last:]
new=[b for s,e,b in items(tr) if net(b) in N]
out_t=out_t.rstrip();out_t=out_t[:-1]+''.join('\t'+b+'\n' for b in new)+')\n'
open(out,'w').write(out_t);print('removed',rm,'added',len(new))
