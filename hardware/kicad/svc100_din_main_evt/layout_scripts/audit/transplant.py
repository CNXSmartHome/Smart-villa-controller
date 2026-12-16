#!/usr/bin/env python3
"""Copy segments/vias/arcs that exist in ROUTED but not in REF (by uuid) into BASE, optionally only for --nets NET...
usage: transplant.py ref routed base out [--nets NET ...]"""
import sys,re
ref,rt,base,out=sys.argv[1:5]
NETS=set(sys.argv[sys.argv.index('--nets')+1:]) if '--nets' in sys.argv else None
def items(t):
    res=[];i=0
    for m in re.finditer(r'\n\t\((segment|via|arc)\b',t):
        s=m.start()+1;d=0;k=s
        while True:
            c=t[k]
            if c=='(':d+=1
            elif c==')':
                d-=1
                if d==0:break
            k+=1
        blk=t[s:k+1];u=re.search(r'\(uuid "([^"]+)"\)',blk).group(1);res.append((u,blk))
    return res
R={u for u,_ in items(open(ref).read())}
new=[b for u,b in items(open(rt).read()) if u not in R and (NETS is None or re.search(r'\(net "([^"]*)"\)',b).group(1) in NETS)]
t=open(base).read().rstrip();t=t[:-1]+''.join('\t'+b+'\n' for b in new)+')\n';open(out,'w').write(t)
import collections;print('added',collections.Counter(b.split()[0] for b in new))
