#!/usr/bin/env python3
"""RD-22 item 9: build two independent manufacturing projects (Main PCB, HMI PCB) from the single schematic source
gen_schematic.py (R1.3c baseline, unchanged). The combined project svc100_din_r1_3 stays the verification master
(check_netlist.py runs there); check_split.py proves both split netlists equal the master split at the HMI cable."""
import os,shutil,sys
SRC=os.path.dirname(os.path.abspath(__file__)); code=open(os.path.join(SRC,'gen_schematic.py')).read()
old="HERE=os.path.dirname(os.path.abspath(__file__)); PROJ='svc100_din_r1_3'"; assert old in code
anchor="root=U(); allnets=collections.defaultdict(list)"; assert anchor in code
for proj,keep in (('svc100_din_main_evt',lambda n:not n.startswith('06')),('svc100_din_hmi_evt',lambda n:n.startswith('06'))):
    d=os.path.join(os.path.dirname(SRC),proj); os.makedirs(os.path.join(d,'sheets'),exist_ok=True); os.makedirs(os.path.join(d,'bom'),exist_ok=True)
    c=code.replace(old,"HERE=%r; PROJ=%r"%(d,proj)).replace(anchor,"sheets[:]=[s for s in sheets if KEEP(s['name'])]\n"+anchor)
    g={'__name__':'__main__','__file__':os.path.join(d,'gen.py'),'KEEP':keep}
    print('==',proj); exec(compile(c,proj,'exec'),g)
    if os.path.isdir(os.path.join(d,'svc_din.pretty')): shutil.rmtree(os.path.join(d,'svc_din.pretty'))
    shutil.copytree(os.path.join(SRC,'svc_din.pretty'),os.path.join(d,'svc_din.pretty'))
