"""R7I: list paste (stencil) apertures that belong to parts NOT fitted in the EVT build (DNP + Wi-Fi variant omissions)."""
import re,sys
def blocks(s,head):
    out=[];i=0
    while True:
        i=s.find('('+head,i)
        if i<0: return out
        if s[i+len(head)+1] not in ' \n\t)': i+=1; continue
        d=0
        for j in range(i,len(s)):
            if s[j]=='(':d+=1
            elif s[j]==')':
                d-=1
                if d==0: break
        out.append(s[i:j+1]); i=j+1
for label,pcb,extra in (('main (EVT Wi-Fi)',sys.argv[1],set(sys.argv[3].split(','))),('hmi',sys.argv[2],set())):
    s=open(pcb).read(); tot=0
    print('==',label)
    for f in blocks(s,'footprint'):
        ref=re.search(r'"Reference" "([^"]+)"',f).group(1); val=re.search(r'"Value" "([^"]+)"',f).group(1)
        a=re.search(r'\(attr ([^)]*)\)',f); attr=a.group(1) if a else ''
        if not ('dnp' in attr.split() or ref in extra): continue
        lay=re.search(r'\(layer "([^"]+)"\)',f).group(1)
        n=0
        for p in blocks(f,'pad'):
            ls=re.search(r'\(layers ([^)]*)\)',p).group(1)
            if 'Paste' in ls: n+=1
        typ='THT/no paste' if n==0 else f'{n} paste apertures'
        tot+=n; print(f'  {ref:6} {val[:34]:34} {lay:5} {"DNP" if "dnp" in attr.split() else "Wi-Fi variant"} | {typ}')
    print('  total paste apertures on unfitted parts:',tot)
