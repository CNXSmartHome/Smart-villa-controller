"""R7I: schematic netlist (kicad-cli XML) vs PCB pad nets, per (ref,pin). Usage: netparity.py <sch.net> <board.kicad_pcb>"""
import sys,re,xml.etree.ElementTree as ET
def schnets(p):
    d={}
    for n in ET.parse(p).getroot().iter('net'):
        name=n.get('name').lstrip('/')
        for x in n.iter('node'): d[(x.get('ref'),x.get('pin'))]=name
    return d
def blocks(s,head):
    out=[];i=0
    while True:
        i=s.find('('+head,i)
        if i<0: return out
        c=s[i+len(head)+1]
        if c not in ' \n\t)': i+=1; continue
        d=0
        for j in range(i,len(s)):
            if s[j]=='(':d+=1
            elif s[j]==')':
                d-=1
                if d==0: break
        out.append(s[i:j+1]); i=j+1
def pcbnets(p):
    s=open(p).read(); d={}; boardonly=set()
    for f in blocks(s,'footprint'):
        ref=re.search(r'"Reference" "([^"]+)"',f).group(1)
        a=re.search(r'\(attr ([^)]*)\)',f)
        if a and 'board_only' in a.group(1): boardonly.add(ref); continue
        for pd in blocks(f,'pad'):
            num=re.match(r'\(pad "([^"]*)"',pd).group(1)
            if not num: continue
            m=re.search(r'\(net "([^"]*)"\)',pd); d.setdefault((ref,num),m.group(1) if m else '')
    return d,boardonly
S=schnets(sys.argv[1]); P,bo=pcbnets(sys.argv[2])
def unc(n): return n.startswith('unconnected-') or n==''
bad=[]
for k,v in S.items():
    if k not in P: bad.append(('missing on PCB',k,v)); continue
    pv=P[k]
    if unc(v) and unc(pv): continue
    if v!=pv: bad.append(('net differs',k,v,pv))
for k,v in P.items():
    if k not in S and v: bad.append(('pad net not in schematic',k,v))
print('schematic pins',len(S),'pcb pads',len(P),'board-only footprints',sorted(bo))
for b in bad[:50]: print('MISMATCH',b)
print('RESULT','PASS' if not bad else f'FAIL ({len(bad)})')
sys.exit(1 if bad else 0)
