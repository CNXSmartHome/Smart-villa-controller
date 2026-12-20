import re,sys,json,csv,hashlib,collections,glob,os
MAINS={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
def blocks(s,head):
    out=[];i=0
    while True:
        i=s.find('('+head,i)
        if i<0:break
        if s[i+1+len(head)] not in ' \n\t':
            i+=1;continue
        d=0
        for k in range(i,len(s)):
            c=s[k]
            if c=='(':d+=1
            elif c==')':
                d-=1
                if d==0:break
        out.append(s[i:k+1]);i=k+1
    return out
def netof(b):
    m=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',b);return m.group(1) if m else None
def norm(b):return re.sub(r'\(uuid "[^"]*"\)|\(tstamp [^)]*\)','',re.sub(r'\s+',' ',b))
def mains_items(path):
    s=open(path).read();items=collections.Counter()
    for h in ('segment','arc','via'):
        for b in blocks(s,h):
            if netof(b) in MAINS: items[norm(b)]+=1
    for b in blocks(s,'zone'):
        if netof(b) in MAINS:
            b2=re.sub(r'\(filled_polygon.*','',norm(b));items['ZONE '+b2]+=1
    for fp in blocks(s,'footprint'):
        ref=re.search(r'"Reference" "([^"]*)"',fp).group(1)
        at=re.search(r'\(at ([^)]*)\)',fp).group(1)
        for p in blocks(fp,'pad'):
            if netof(p) in MAINS:
                num=re.match(r'\(pad "([^"]*)"',p).group(1)
                g=' '.join(re.findall(r'\((?:at|size|drill|shape|layers) [^)]*\)',p))
                items[f'PAD {ref} @{at} {num} {g} {netof(p)}']+=1
    return items
if __name__=="__main__":
  a=mains_items(sys.argv[1]);b=mains_items(sys.argv[2])
  only_a=a-b;only_b=b-a
  print('MAINS items R7E:',sum(a.values()),' R7F:',sum(b.values()))
  print('only in R7E:',sum(only_a.values()),' only in R7F:',sum(only_b.values()))
  for k in list(only_a)[:5]:print(' -',k[:200])
  for k in list(only_b)[:5]:print(' +',k[:200])
