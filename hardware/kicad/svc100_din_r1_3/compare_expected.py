#!/usr/bin/env python3
"""EVT-R4: compare a native KiCad XML netlist with ChatGPT's generator-derived EXPECTED-PIN-NETS.csv (ref,pin,net).
Automatic no-connect nets ('unconnected-(...)') and single-pin nets are reported separately, not as differences."""
import csv,sys,xml.etree.ElementTree as ET
net,exp=sys.argv[1],sys.argv[2]
r=ET.parse(net).getroot(); nat={}
for n in r.iter('net'):
    for nd in n.iter('node'): nat[(nd.get('ref'),nd.get('pin'))]=n.get('name')
E={(row['ref'],row['pin']):row['net'] for row in csv.DictReader(open(exp))}
refs={k[0] for k in E}
natc={k:v for k,v in nat.items() if k[0] in refs}
diff=[];nc=[]
for k in sorted(set(E)|set(natc)):
    a,b=E.get(k),natc.get(k)
    if b and b.startswith('unconnected-') and a is None: nc.append(k); continue
    if a!=b: diff.append((k,a,b))
extra=sorted({k[0] for k in nat}-refs)
print('expected pins %d, native pins (same refs) %d, auto no-connect pins %d'%(len(E),len(natc),len(nc)))
print('refs only in native:',extra[:20])
print('differences:',len(diff)); [print('  %s.%s expected=%s native=%s'%(k[0],k[1],a,b)) for k,a,b in diff[:40]]
print('RESULT','PASS' if not diff else 'FAIL')
