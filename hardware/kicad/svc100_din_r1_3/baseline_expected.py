#!/usr/bin/env python3
"""EVT-R5 RD-50: write the approved R4b expected pin/net baseline from the native KiCad netlist and prove that,
against the previous baseline, only the reviewer-approved interface changes differ.
usage: baseline_expected.py native.net old.csv new.csv"""
import csv,sys,xml.etree.ElementTree as ET
net,old,new=sys.argv[1:4]
nat={}
for n in ET.parse(net).getroot().iter('net'):
    for nd in n.iter('node'):
        nm=n.get('name'); nat[(nd.get('ref'),nd.get('pin'))]=None if nm.startswith('unconnected-') else nm
O={(r['ref'],r['pin']):r['net'] for r in csv.DictReader(open(old))}
APPROVED_REFS={'U18','C63','R124','R125','R126','R127'}            # RD-49 additions
APPROVED_PINS={('J9',str(p)) for p in range(1,17)}|{('R121','1')}   # RD-50 J9 V1.0 pinout, RD-49 R121 to +3V3
intended=[];unexpected=[]
for k in sorted(set(O)|{k for k,v in nat.items() if v}):
    a,b=O.get(k),nat.get(k)
    if a==b: continue
    (intended if (k in APPROVED_PINS or k[0] in APPROVED_REFS) else unexpected).append((k,a,b))
refs_old={k[0] for k in O}; refs_new={k[0] for k,v in nat.items()}
removed=sorted(refs_old-refs_new)
with open(new,'w',newline='') as h:
    w=csv.writer(h); w.writerow(['ref','pin','net'])
    for (r,p),n in sorted(nat.items(),key=lambda x:(x[0][0],x[0][1].zfill(4))):
        if n: w.writerow([r,p,n])
print('old rows %d, new rows %d'%(len(O),sum(1 for v in nat.values() if v)))
print('refs removed vs old baseline:',removed)
print('intended differences (approved RD-49/RD-50): %d'%len(intended))
for (r,p),a,b in intended: print('   %s.%s  %s -> %s'%(r,p,a,b))
print('UNEXPECTED differences: %d'%len(unexpected))
for (r,p),a,b in unexpected: print('   %s.%s  %s -> %s'%(r,p,a,b))
print('RESULT','PASS' if not unexpected and not removed else 'FAIL')
