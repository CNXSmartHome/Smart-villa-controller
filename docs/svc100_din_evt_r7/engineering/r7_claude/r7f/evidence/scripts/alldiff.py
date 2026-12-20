import re,sys,collections
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from chk import blocks,netof,norm
def items(path):
    s=open(path).read();it=collections.Counter()
    for h in ('segment','arc','via'):
        for b in blocks(s,h): it[norm(b)]+=1
    for b in blocks(s,'zone'): it['ZONE '+re.sub(r'\(filled_polygon.*','',norm(b))]+=1
    for fp in blocks(s,'footprint'):
        ref=re.search(r'"Reference" "([^"]*)"',fp).group(1);at=re.search(r'\(at ([^)]*)\)',fp).group(1)
        for p in blocks(fp,'pad'):
            num=re.match(r'\(pad "([^"]*)"',p).group(1)
            g=' '.join(re.findall(r'\((?:at|size|drill|shape|layers) [^)]*\)',p))
            it[f'PAD {ref} @{at} {num} {g} {netof(p)}']+=1
    return it
a=items(sys.argv[1]);b=items(sys.argv[2])
oa=a-b;ob=b-a
print('copper/pad items R7E',sum(a.values()),'R7F',sum(b.values()),'| removed',sum(oa.values()),'added',sum(ob.values()))
refs=collections.Counter(k.split()[1] for k in list(oa)+list(ob) if k.startswith('PAD'))
print('pads changed by ref:',dict(refs)); print('non-pad changes:',sum(1 for k in list(oa)+list(ob) if not k.startswith('PAD')))
