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
    pro=os.path.join(d,proj+'.kicad_pro'); keep_pro=open(pro).read() if os.path.exists(pro) else None   # board design rules live here
    print('==',proj); exec(compile(c,proj,'exec'),g)
    if keep_pro: open(pro,'w').write(keep_pro)                      # generator writes a schematic-only .kicad_pro; keep the board settings
    lib=os.path.join(d,'svc_din.pretty'); os.makedirs(lib,exist_ok=True)
    for f in os.listdir(os.path.join(SRC,'svc_din.pretty')):           # update/add master footprints, keep project-only ones (mounting holes)
        shutil.copy2(os.path.join(SRC,'svc_din.pretty',f),os.path.join(lib,f))
