#!/usr/bin/env python3
"""Copy every used footprint from the installed KiCad library into svc_din.pretty (project self-contained) and dump pad/courtyard data.
usage: vendor_footprints.py <KiCad SharedSupport/footprints> """
import csv,os,re,json,shutil,sys,glob
src=sys.argv[1]; S={r['Footprint'].split(':')[1] for r in csv.DictReader(open('svc100_din_r1_3_bom.csv',encoding='utf-8-sig'))}|{'TestPoint_Pad_D1.5mm'}
def parse(t):
    tk=re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',t); i=0
    def rd():
        nonlocal i; o=[]
        while tk[i]!=')':
            if tk[i]=='(': i+=1; o.append(rd())
            else: o.append(tk[i].strip('"'))
            i+=1
        return o
    i=1; return rd()
g=lambda n,k:[c for c in n if isinstance(c,list) and c[0]==k]; out={}; miss=[]
for n in sorted(S):
    dst='svc_din.pretty/%s.kicad_mod'%n
    if not os.path.exists(dst):
        h=glob.glob(os.path.join(src,'*.pretty',glob.escape(n)+'.kicad_mod'))
        if not h: miss.append(n); continue
        shutil.copyfile(h[0],dst)
    if 'MKDS-1,5-9' in n:   # project change: pad 2.6 round -> 1.7 x 3.0 oval: adjacent pads 3.38 mm nominal, 3.10 mm after +-0.14 mm fab tolerance (>= 3.0 F1) (functional, >=3.0)
        t=open(dst).read()
        if '(size 1.7 3.0)' not in t: open(dst,'w').write(re.sub(r'(\(pad "\d+" thru_hole )\w+(\s+\(at [^)]*\)\s+)\(size [0-9.]+ [0-9.]+\)',r'\1oval\2(size 1.7 3.0)',t))
    r=parse(open(dst).read()); pads=[]; crt=[]; fab=[]
    for a in g(r,'pad'): d=g(a,'drill'); pads.append([a[1],a[2],a[3],[float(x) for x in g(a,'at')[0][1:]],[float(x) for x in g(a,'size')[0][1:]],d[0][1:] if d else None])
    for k in ('fp_line','fp_rect'):
        for s in g(r,k):
            l=g(s,'layer')[0][1]; p=[[float(x) for x in g(s,e)[0][1:]] for e in ('start','end')]
            if l=='F.CrtYd': crt+=p
            if l=='F.Fab': fab+=p
    bb=lambda P:[min(x for x,_ in P),min(y for _,y in P),max(x for x,_ in P),max(y for _,y in P)] if P else None
    mo=[dict(path=re.sub(r'\$\{KICAD\d+_3DMODEL_DIR\}/','',m[1]),offset=[float(x) for x in g(g(m,'offset')[0],'xyz')[0][1:]] if g(m,'offset') else [0,0,0],rotate=[float(x) for x in g(g(m,'rotate')[0],'xyz')[0][1:]] if g(m,'rotate') else [0,0,0]) for m in g(r,'model')]
    out['svc_din:'+n]=dict(pads=pads,courtyard=bb(crt),fab=bb(fab),models=mo)
json.dump(out,open('footprint_data.json','w'),indent=0); print('footprints',len(out),'missing',miss)
