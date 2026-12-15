#!/usr/bin/env python3
"""RD-27 companion to the DRC rules: KiCad's creepage check works per net, so the board must not contain conductive
no-net objects other than the ones handled explicitly. Allowed: J1 pads 6 and 8 (spacers, own DRC rules), NPTH holes
(non-plated mechanical holes), unconnected pins of SELV-only parts (no-connect IC/connector pins), keep-out rule areas -
all of these are conductive or edge objects checked by the item-level 8.5 mm R clearance rule. FAIL: a no-net copper zone,
track or via, or a floating pad on a part that also has MAINS pads (other than the explicit J1 spacers)."""
MAINS={'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
import re,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); s=open(os.path.join(HERE,'svc100_din_main_evt.kicad_pcb')).read()
bad=[];ok=[];nc=[]
for m in re.finditer(r'\t\(footprint "[^"]+"(.*?)\n\t\)\n',s,re.S):
    b=m.group(1); ref=re.search(r'\(property "Reference" "([^"]+)"',b)[1]
    for p in re.finditer(r'\(pad "([^"]*)" (\w+) [^\n]*?(?:\(net "([^"]*)"\))?[^\n]*\n?',b):
        pass
    for p in re.finditer(r'\(pad "([^"]*)" (\w+)(.*?)\(uuid',b,re.S):
        num,typ,body=p.group(1),p.group(2),p.group(3)
        net=re.search(r'\(net "([^"]*)"\)',body); net=net.group(1) if net else ''
        if net: continue
        if typ=='np_thru_hole': ok.append('%s NPTH hole'%ref)
        elif ref=='J1' and num in ('6','8'): ok.append('J1.%s spacer'%num)
        elif any(n in MAINS for n in re.findall(r'\(net "([^"]*)"\)',b)): bad.append('%s.%s floating pad on a MAINS part'%(ref,num))
        else: nc.append('%s.%s'%(ref,num))
for z in re.finditer(r'\t\(zone (.*?)\(polygon',s,re.S):
    b=z.group(1); net=re.search(r'\(net "([^"]*)"\)',b); net=net.group(1) if net else ''
    name=re.search(r'\(name "([^"]*)"\)',b); name=name.group(1) if name else ''
    if net: continue
    if '(keepout' in b: ok.append('rule area %s'%name)
    else: bad.append('no-net COPPER zone %s'%name)
for t in re.finditer(r'\t\((segment|via|arc) (.*?)\n',s):
    if not re.search(r'\(net "[^"]+"\)',t.group(2)): bad.append('no-net %s'%t.group(1))
print('allowed no-net objects:',sorted(set(ok))); print('unconnected SELV pins (%d, R clearance applies):'%len(nc),' '.join(nc)); print('RESULT','PASS' if not bad else 'FAIL '+str(bad)); sys.exit(bool(bad))
