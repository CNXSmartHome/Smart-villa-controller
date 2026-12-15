#!/usr/bin/env python3
"""Netlist diff between two KiCad XML netlists (exported by KiCad). usage: netlist_diff.py old.net new.net"""
import sys,xml.etree.ElementTree as ET
def load(f):
    r=ET.parse(f).getroot(); c={x.get('ref'):(x.findtext('value'),x.findtext('footprint'),' '.join(p.get('value','') for p in x.iter('property') if p.get('name')=='MPN')) for x in r.iter('comp') if not x.get('ref').startswith('#')}
    pin={}
    for n in r.iter('net'):
        for x in n.iter('node'): pin[(x.get('ref'),x.get('pin'))]=n.get('name')
    return c,pin
(oc,op),(nc,np_)=load(sys.argv[1]),load(sys.argv[2])
print('# Netlist diff %s -> %s\n'%(sys.argv[1].split('/')[-1],sys.argv[2].split('/')[-1]))
print('Components: %d -> %d\n'%(len(oc),len(nc)))
print('## Removed parts'); [print('- %s %s (%s)'%(r,oc[r][0],oc[r][1].split(':')[-1])) for r in sorted(set(oc)-set(nc))]
print('\n## Added parts'); [print('- %s %s (%s)'%(r,nc[r][0],nc[r][1].split(':')[-1])) for r in sorted(set(nc)-set(oc))]
print('\n## Changed value / footprint'); [print('- %s: %s / %s -> %s / %s'%(r,oc[r][0],oc[r][1].split(':')[-1],nc[r][0],nc[r][1].split(':')[-1])) for r in sorted(set(oc)&set(nc)) if oc[r][:2]!=nc[r][:2]]
print('\n## Pin moved to another net (parts present in both)')
u=lambda n:'(unconnected)' if n is None or n.startswith('unconnected') else n
for k in sorted(set(op)&set(np_)):
    if u(op[k])!=u(np_[k]): print('- %s.%s: %s -> %s'%(k[0],k[1],u(op[k]),u(np_[k])))
on={v for v in op.values()}; nn={v for v in np_.values()}
print('\n## Nets removed:',', '.join(sorted(x for x in on-nn if not x.startswith('unconnected'))) or 'none')
print('## Nets added:',', '.join(sorted(x for x in nn-on if not x.startswith('unconnected'))) or 'none')
