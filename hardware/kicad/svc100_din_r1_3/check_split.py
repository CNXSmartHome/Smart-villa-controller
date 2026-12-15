#!/usr/bin/env python3
"""Proves Main + HMI split projects == master netlist (R1.3c): same parts, values, footprints, and every pin on the same net name."""
import xml.etree.ElementTree as ET,sys,os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p):
    r=ET.parse(p).getroot()
    comps={c.get('ref'):(c.findtext('value'),c.findtext('footprint').split(':')[-1]) for c in r.iter('comp')}
    pins={(nd.get('ref'),nd.get('pin')):n.get('name') for n in r.iter('net') for nd in n.iter('node')}
    return comps,pins
mc,mp=load(B+'/svc100_din_r1_3/svc100_din_r1_3.net')
a,ap=load(B+'/svc100_din_main_evt/svc100_din_main_evt.net'); h,hp=load(B+'/svc100_din_hmi_evt/svc100_din_hmi_evt.net')
err=[]
if set(a)&set(h): err.append('ref in both '+str(set(a)&set(h)))
sc={**a,**h}; sp={**ap,**hp}
for r in set(mc)|set(sc):
    if mc.get(r)!=sc.get(r): err.append('comp %s master %s split %s'%(r,mc.get(r),sc.get(r)))
norm=lambda n:n if not n.startswith('unconnected') else 'NC'
for k in set(mp)|set(sp):
    if norm(mp.get(k,'?'))!=norm(sp.get(k,'?')): err.append('pin %s master %s split %s'%(k,mp.get(k),sp.get(k)))
cable=sorted({n for k,n in hp.items() if k[0]=='J7'})
print('main parts %d, hmi parts %d, master %d; HMI cable nets %s'%(len(a),len(h),len(mc),cable))
print('RESULT','PASS' if not err else 'FAIL',err[:20])
