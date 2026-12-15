#!/usr/bin/env python3
"""EVT-R4b: replace the J9 draft footprint by the keyed WR-BHD box header footprint and place the LAN group
(U17 load switch, U18 Ioff buffer, pulls, termination) in the area freed by the removed on-board LAN.
Usage: r4_lan_place.py <board.kicad_pcb> <svc_din.pretty dir>.  Pad nets are re-assigned afterwards by
KiCad 'update PCB from schematic' (sync_schematic_to_board)."""
import re,sys,uuid
B,LIB=sys.argv[1],sys.argv[2]; t=open(B).read()
POS={'J9':(141.0,95.5,0),'U17':(134.0,96.0,0),'C60':(134.0,92.6,0),'C61':(131.6,98.6,0),'C62':(130.2,96.0,90),
     'U18':(133.0,110.0,0),'C63':(133.0,106.2,0),'R124':(133.6,114.6,0),'R125':(133.6,116.2,0),'R126':(133.6,117.8,0),
     'R127':(133.6,119.4,0),'R121':(133.6,121.0,0),'R122':(130.2,114.6,0),'R132':(130.2,116.2,0),'R123':(130.2,117.8,0)}
def blocks(t):
    out=[];i=0
    while True:
        i=t.find('\n\t(footprint ',i)
        if i<0: return out
        d=0;j=i+1
        while True:
            c=t[j]
            if c=='(': d+=1
            elif c==')':
                d-=1
                if d==0: break
            j+=1
        out.append((i+1,j+1)); i=j
def ref(b): return re.search(r'\(property "Reference" "([^"]+)"',b).group(1)
# 1) J9 footprint replacement
mod=open(LIB+'/IDC-Header_2x08_P2.54mm_Vertical.kicad_mod').read()
for s,e in blocks(t):
    b=t[s:e]
    if ref(b)!='J9' or 'CNX_LAN_2x08_DRAFT' not in b[:200]: continue
    keep=[m.group(0) for m in re.finditer(r'\n\t\t\((?:uuid|path|sheetname|sheetfile)[^\n]*\)',b)]
    body=mod[mod.index('\n'):mod.rstrip().rindex(')')]
    body=re.sub(r'\n\t\(version[^\n]*\)|\n\t\(generator[^\n]*\)|\n\t\(generator_version[^\n]*\)|\n\t\(layer "F.Cu"\)','',body)
    body=body.replace('\n\t','\n\t\t').replace('"REF**"','"J9"').replace('(property "Value" "IDC-Header_2x08_P2.54mm_Vertical"','(property "Value" "LAN EXP 2x8 keyed (Wurth 61201621621)"')
    body=re.sub(r'\(uuid "[^"]+"\)',lambda m:'(uuid "%s")'%uuid.uuid4(),body)
    new='\t(footprint "svc_din:IDC-Header_2x08_P2.54mm_Vertical"\n\t\t(layer "F.Cu")'+''.join(keep)+'\n\t\t(at 0 0)'+body+'\n\t)'
    t=t[:s]+new+t[e:]; break
# 2) placement
for s,e in reversed(blocks(t)):
    b=t[s:e]; r=ref(b)
    if r in POS:
        x,y,a=POS[r]
        b2=re.sub(r'\n(\t\t)\(at [-\d. ]+\)','\n\\1(at %g %g%s)'%(x,y,(' %g'%a) if a else ''),b,count=1)
        t=t[:s]+b2+t[e:]
open(B,'w').write(t); print('placed',len(POS))
