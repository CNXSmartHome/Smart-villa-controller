#!/usr/bin/env python3
"""Bottom-side height check, SVC-100 DIN EVT main board. Space under the PCB = ZB - FL = 7.5 - 2.5 = 5.0 mm (gen_case.py R1.2).
Heights are package maximums. Class: D = manufacturer drawing max checked earlier in this project, A = generic package max (to be confirmed with the
chosen part / supplier DFM), M = 3D model measured. Required air gap to the base floor for EVT: >= 1.0 mm (assembly tolerance + PCB bow 0.75 %)."""
import json,collections,xml.etree.ElementTree as ET
GAP=5.0; MIN_AIR=1.0
H={'R_0603_1608Metric':(0.55,'A'),'C_0603_1608Metric':(1.0,'A'),'C_0805_2012Metric':(1.45,'A'),'C_1206_3216Metric':(1.8,'A'),
   'R_2512_6332Metric':(0.75,'A'),'R_1206_3216Metric':(0.7,'A'),'D_SOD-323':(1.1,'A'),'SOT-23-5':(1.45,'A'),'LED_0805_2012Metric':(1.1,'A'),'L_0603_1608Metric':(1.0,'A'),'TestPoint_Pad_D1.5mm':(0.05,'A'),'SOT-23':(1.12,'A'),'SOT-23-6':(1.45,'A'),'D_SOD-123':(1.35,'A'),
   'D_SOD-123F':(1.1,'A'),'D_SOD-323F':(1.0,'A'),'D_SMA':(2.44,'A'),'Fuse_1206_3216Metric':(1.0,'A'),'TSSOP-8_3x3mm_P0.65mm':(1.1,'A'),
   'SOIC-8_3.9x4.9mm_P1.27mm':(1.75,'A'),'SMDIP-4_W9.53mm':(4.0,'A'),'SW_SPST_B3U-1000P':(2.5,'A'),
   'BatteryHolder_Keystone_3000_1x12mm':(None,'M')}
P=json.load(open('positions_evt.json')); fp={c.get('ref'):c.findtext('footprint').split(':')[-1] for c in ET.parse('main.net').getroot().iter('comp')}
try: bt=3.38   # M: Keystone 3000 KiCad STEP model, z max 3.38 mm (CadQuery)
except Exception: bt=None
rows=[];by=collections.defaultdict(list)
for r,(x,y,a,b) in sorted(P.items()):
    if not b or r not in fp: continue
    h,c=H.get(fp[r],(None,'?'))
    if fp[r].startswith('Battery'): h=bt
    by[fp[r]].append(r); rows.append((r,fp[r],h,c))
out=['| Package | Qty | Max height mm | Class | Air to floor mm | Result |','|---|---|---|---|---|---|']
worst=99
for f,refs in sorted(by.items(),key=lambda k:-(H.get(k[0],(0,))[0] or bt or 0)):
    h,c=H[f]; h=bt if f.startswith('Battery') else h
    air=GAP-h if h is not None else None; worst=min(worst,air) if air is not None else worst
    res='UNKNOWN' if air is None else ('OK' if air>=MIN_AIR else 'FAIL')
    out.append('| %s | %d | %s | %s | %s | %s |'%(f,len(refs),'%.2f'%h if h else '?', c,'%.2f'%air if air is not None else '?',res))
open('bottom_height_check.md','w').write('\n'.join(out)+'\n\nWorst air gap: %.2f mm (criterion >= %.1f mm)\n'%(worst,MIN_AIR)); print('\n'.join(out)); print('worst',worst)
