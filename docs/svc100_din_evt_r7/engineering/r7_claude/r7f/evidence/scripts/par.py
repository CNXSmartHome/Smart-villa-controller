import re,csv,json,collections,sys
def expand(r):
    out=[]
    for p in r.split(','):
        m=re.match(r'([A-Za-z_]+)(\d+)-([A-Za-z_]+)?(\d+)$',p)
        if m: out+= [m.group(1)+str(i) for i in range(int(m.group(2)),int(m.group(4))+1)]
        else: out.append(p)
    return out
def fps(pcb):
    s=open(pcb).read();pos=[m.start() for m in re.finditer(r'\(footprint "',s)];d={}
    for i,st in enumerate(pos):
        b=s[st:pos[i+1] if i+1<len(pos) else len(s)]
        lib=re.match(r'\(footprint "([^"]*)"',b).group(1)
        ref=re.search(r'"Reference" "([^"]*)"',b).group(1)
        val=re.search(r'"Value" "([^"]*)"',b).group(1)
        lay=re.search(r'\(layer "([^"]*)"\)',b).group(1)
        at=re.search(r'\(at ([^)]*)\)',b).group(1).split()
        attr=re.search(r'\(attr ([^)]*)\)',b); attr=attr.group(1) if attr else ''
        smd_layers=set(re.findall(r'\(pad "[^"]*" smd \w+.*?\(layers "([^"]*)"',b,re.S))
        d[ref]=dict(lib=lib,val=val,layer=lay,rot=float(at[2]) if len(at)>2 else 0.0,attr=attr,smd=smd_layers)
    return d
for name,pcb,bom,cpl in (('main','hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb','_review_export/R7F_fab_local/main/main_bom.csv','_review_export/R7F_fab_local/main/main_cpl.csv'),('adapter','hardware/kicad/svc100_lan_adapter/svc100_lan_adapter.kicad_pcb','_review_export/R7F_fab_local/adapter/adapter_bom.csv','_review_export/R7F_fab_local/adapter/adapter_cpl.csv')):
    F=fps(pcb); B={}
    for r in csv.DictReader(open(bom)):
        for ref in expand(r['Reference']): B[ref]=r
    C={r['Ref']:r for r in csv.DictReader(open(cpl))}
    real={k:v for k,v in F.items() if 'board_only' not in v['attr']}
    issues=[]
    for ref,f in real.items():
        if ref not in B: issues.append(f'{ref} on board, not in BOM')
        else:
            if B[ref]['Value']!=f['val']: issues.append(f'{ref} value {B[ref]["Value"]} vs {f["val"]}')
            if B[ref]['Footprint']!=f['lib']: issues.append(f'{ref} fp {B[ref]["Footprint"]} vs {f["lib"]}')
    for ref in B:
        if ref not in real: issues.append(f'{ref} in BOM, not on board')
    cpl_issue=[]
    for ref,f in real.items():
        if ref not in C: cpl_issue.append(f'{ref} missing in CPL ({f["attr"]})');continue
        c=C[ref]; side='bottom' if f['layer']=='B.Cu' else 'top'
        if c['Side']!=side: cpl_issue.append(f'{ref} side {c["Side"]} vs {side}')
        if abs(((float(c['Rot'])-f['rot'])+180)%360-180)>0.01: cpl_issue.append(f'{ref} rot {c["Rot"]} vs {f["rot"]}')
        if f['smd'] and side=='bottom' and any(not l.startswith('B.') for l in f['smd']): cpl_issue.append(f'{ref} bottom part has SMD pads on {f["smd"]}')
        if f['smd'] and side=='top' and any(not l.startswith('F.') for l in f['smd']): cpl_issue.append(f'{ref} top part has SMD pads on {f["smd"]}')
    bot=[r for r in real if real[r]['layer']=='B.Cu']
    dnp=[r for r,v in B.items() if v['DNP']]
    nompn=[r for r,v in B.items() if not v['MPN'] and not v['DNP']]
    print(f'== {name}: board fps {len(F)} (board_only {len(F)-len(real)}), BOM refs {len(B)}, CPL rows {len(C)}, bottom {len(bot)}, DNP {len(dnp)}')
    print(' BOM<->board parity issues:',issues or 'none')
    print(' CPL issues:',cpl_issue or 'none')
    print(' fitted parts without MPN:',nompn or 'none')
    print(' DNP:',','.join(sorted(dnp)))
