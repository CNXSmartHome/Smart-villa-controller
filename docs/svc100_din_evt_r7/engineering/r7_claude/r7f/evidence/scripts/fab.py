import re,sys,csv,json,collections,glob,os
def drl(path):
    s=open(path).read();tools={};cnt=collections.Counter();cur=None
    for line in s.splitlines():
        m=re.match(r'^T(\d+)C([\d.]+)',line)
        if m:tools[m.group(1)]=float(m.group(2));continue
        m=re.match(r'^T(\d+)$',line)
        if m:cur=m.group(1);continue
        if re.match(r'^X[-\d.]+Y[-\d.]+',line) and cur: cnt[tools[cur]]+=1
        if line.startswith('G85') or 'G00' in line: pass
    return cnt,('METRIC' in s)
def board_holes(pcb):
    s=open(pcb).read();c=collections.Counter();np=collections.Counter()
    for m in re.finditer(r'\(pad "[^"]*" (thru_hole|np_thru_hole) \w+.*?\(drill ([^)]*)\)',s,re.S):
        d=m.group(2).split()
        if d[0]=='oval':continue
        (c if m.group(1)=='thru_hole' else np)[round(float(d[0]),3)]+=1
    for m in re.finditer(r'\(via\b.*?\(drill ([\d.]+)\)',s,re.S): c[round(float(m.group(1)),3)]+=1
    return c,np
for name,pcb in (('main','hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb'),('adapter','hardware/kicad/svc100_lan_adapter/svc100_lan_adapter.kicad_pcb')):
    g=f'_review_export/R7F_fab_local/{name}/gerber'
    pth,met=drl(glob.glob(g+'/*-PTH.drl')[0]);npth,_=drl(glob.glob(g+'/*-NPTH.drl')[0])
    bp,bn=board_holes(pcb)
    print(f'== {name}: drill units metric={met}')
    print(' PTH drill file :',dict(sorted((round(k,3),v) for k,v in pth.items())))
    print(' PTH board (round only):',dict(sorted(bp.items())))
    print(' NPTH drill file:',dict(sorted((round(k,3),v) for k,v in npth.items())),' board:',dict(sorted(bn.items())))
    ok=all(abs(sum(v for k,v in pth.items() if abs(k-d)<1e-3)-n)==0 for d,n in bp.items())
    print(' round PTH counts match board:',ok)
    job=json.load(open(glob.glob(g+'/*.gbrjob')[0]))
    gs=job.get('GeneralSpecs',{}); print(' job: size',gs.get('Size'),'layers',gs.get('LayerNumber'),'thick',gs.get('BoardThickness'),'files',len(job.get('FilesAttributes',[])))
    ec=open(glob.glob(g+'/*-Edge_Cuts.gbr')[0]).read(); print(' edge cuts draw ops:',len(re.findall(r'D01\*',ec)))
    for f in sorted(glob.glob(g+'/*.gbr')):
        t=open(f).read(); print('  ',os.path.basename(f),'bytes',len(t),'ends M02' ,t.rstrip().endswith('M02*'))
