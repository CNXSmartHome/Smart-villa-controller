"""R7G RD-185/188 offline manufacturing checks. Usage: python3 rd185.py <repo> <pkgdir>"""
import re,sys,os,csv,json,math,glob,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'../../../r7f/evidence/scripts'))
from chk import blocks,netof
R,PKG=sys.argv[1],sys.argv[2]
BOARDS={'main':('hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb','main/main_bom_raw.csv','main/main_cpl_all.csv','main/gerber'),
        'lan_adapter':('hardware/kicad/svc100_lan_adapter/svc100_lan_adapter.kicad_pcb','lan_adapter/lan_adapter_bom_raw.csv','lan_adapter/lan_adapter_cpl.csv','lan_adapter/gerber'),
        'hmi':('hardware/kicad/svc100_din_hmi_evt/svc100_din_hmi_evt.kicad_pcb','hmi/hmi_bom_raw.csv','hmi/hmi_cpl.csv','hmi/gerber')}
MFR=['Phoenix Contact','Analog Devices','Lite-On','Murata','Yageo','Panasonic','Diodes','Littelfuse','Schurter','Nexperia','Omron','Mean Well','Espressif','WCH','TI','ST','Semtech','AOS','Coilcraft','GCT','JST','Amphenol','Wurth','Keystone','WIZnet','Kingbright','Everlight','Samsung','Vishay','ROHM','Lite-On']
def split(m):
    for k in sorted(set(MFR),key=len,reverse=True):
        if m.startswith(k+' '): return k,m[len(k)+1:]
    return '',m
def expand(r):
    out=[]
    for p in r.split(','):
        p=p.strip(); m=re.match(r'([A-Za-z_]+)(\d+)-([A-Za-z_]*)(\d+)$',p)
        out+= [m.group(1)+str(i) for i in range(int(m.group(2)),int(m.group(4))+1)] if m else [p]
    return out
def fps(pcb):
    s=open(pcb).read(); d={}
    for f in blocks(s,'footprint'):
        ref=re.search(r'"Reference" "([^"]*)"',f).group(1)
        at=re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',f)
        attr=re.search(r'\(attr ([^)]*)\)',f); attr=attr.group(1) if attr else ''
        d[ref]=dict(lib=re.match(r'\(footprint "([^"]*)"',f).group(1),val=re.search(r'"Value" "([^"]*)"',f).group(1),
          layer=re.search(r'\(layer "([^"]*)"\)',f).group(1),x=float(at.group(1)),y=float(at.group(2)),rot=float(at.group(3) or 0),attr=attr,
          pads=[(re.match(r'\(pad "([^"]*)" (\w+)',p).groups(),netof(p),re.search(r'\(size ([\d.]+) ([\d.]+)',p).groups() if re.search(r'\(size',p) else None) for p in blocks(f,'pad')])
    edge=[tuple(map(float,m)) for g in blocks(s,'gr_line')+blocks(s,'gr_rect') if '"Edge.Cuts"' in g for m in re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)',g)]
    return d,edge,s
rep={}
for name,(pcb,bom,cpl,ger) in BOARDS.items():
    F,edge,S=fps(os.path.join(R,pcb)); r={}
    B={}; lines=[]
    for row in csv.DictReader(open(os.path.join(PKG,bom))):
        refs=expand(row['Reference']); mf,mpn=split(row['MPN']); dnp=bool(row['DNP'].strip())
        lines.append(dict(refs=','.join(refs),qty=len(refs),value=row['Value'],footprint=row['Footprint'].split(':')[-1],manufacturer=mf,mpn=mpn,dnp='DNP' if dnp else ''))
        for x in refs: B[x]=dnp
    with open(os.path.join(PKG,bom.replace('_bom_raw','_bom')),'w',newline='') as fh:
        w=csv.DictWriter(fh,fieldnames=list(lines[0].keys())); w.writeheader(); w.writerows(lines)
    board_dnp={k for k,v in F.items() if 'dnp' in v['attr']}; bom_dnp={k for k,v in B.items() if v}
    r['dnp_bom']=sorted(bom_dnp); r['dnp_board']=sorted(board_dnp); r['dnp_match']=bom_dnp==board_dnp
    real={k for k,v in F.items() if 'board_only' not in v['attr']}
    r['bom_not_on_board']=sorted(set(B)-real); r['board_not_in_bom']=sorted(real-set(B)-{k for k,v in F.items() if 'exclude_from_bom' in v['attr']})
    C={row['Ref']:row for row in csv.DictReader(open(os.path.join(PKG,cpl)))}
    exp={k for k,v in F.items() if not any(a in v['attr'] for a in ('dnp','exclude_from_pos_files','board_only'))}
    r['cpl_rows']=len(C); r['cpl_missing']=sorted(exp-set(C)); r['cpl_extra']=sorted(set(C)-exp)
    bad=[]
    for k in exp&set(C):
        c=C[k]; f=F[k]; side='bottom' if f['layer']=='B.Cu' else 'top'
        if c['Side']!=side or abs(((float(c['Rot'])-f['rot'])+180)%360-180)>0.01: bad.append(k)
    r['cpl_side_rot_mismatch']=bad
    # MPN missing on fitted parts (excluding test points)
    r['fitted_without_mpn']=sorted(k for k,l in [(x,l) for l in lines for x in l['refs'].split(',')] if not l['mpn'] and not l['dnp'] and not k.startswith('TP'))
    # fiducials / tooling
    r['fiducials']=sorted(k for k,v in F.items() if 'Fiducial' in v['lib'] or k.startswith('FID'))
    r['mounting_holes']=sorted(k for k,v in F.items() if 'MountingHole' in v['lib'])
    # board size and part-to-edge
    if edge:
        xs=[p[0] for p in edge]; ys=[p[1] for p in edge]; x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
        r['outline_mm']=(round(x1-x0,2),round(y1-y0,2))
        near=sorted((round(min(v['x']-x0,x1-v['x'],v['y']-y0,y1-v['y']),2),k) for k,v in F.items() if 'board_only' not in v['attr'] and not k.startswith('H'))
        r['parts_origin_within_3mm_of_edge']=[(d,k) for d,k in near if d<3.0]
    # test points
    tps={k:v for k,v in F.items() if k.startswith('TP')}
    r['testpoints']={k:dict(net=v['pads'][0][1],side='bottom' if v['layer']=='B.Cu' else 'top',x=v['x'],y=v['y'],d=float(v['pads'][0][2][0])) for k,v in sorted(tps.items(),key=lambda t:int(re.sub(r'\D','',t[0]) or 0))}
    pts=list(r['testpoints'].items()); md=min((math.dist((a[1]['x'],a[1]['y']),(b[1]['x'],b[1]['y'])),a[0],b[0]) for i,a in enumerate(pts) for b in pts[i+1:]) if len(pts)>1 else None
    r['tp_min_pitch']=(round(md[0],2),md[1],md[2]) if md else None
    # nearest non-TP part to each TP (pogo clearance), centre-centre
    r['tp_nearest_part']={k:min((round(math.dist((v['x'],v['y']),(w['x'],w['y'])),2),kk) for kk,w in F.items() if kk!=k and w['layer']==('B.Cu' if v['side']=='bottom' else 'F.Cu')) for k,v in r['testpoints'].items()} if tps else {}
    # drill
    def drl(p):
        t={};c=collections.Counter();cur=None
        for L in open(p).read().splitlines():
            m=re.match(r'^T(\d+)C([\d.]+)',L)
            if m: t[m.group(1)]=float(m.group(2)); continue
            m=re.match(r'^T(\d+)$',L)
            if m: cur=m.group(1); continue
            if re.match(r'^X[-\d.]+Y[-\d.]+',L) and cur: c[round(t[cur],3)]+=1
        return dict(sorted(c.items()))
    g=os.path.join(PKG,ger)
    r['drill_pth']=drl(glob.glob(g+'/*-PTH.drl')[0]); r['drill_npth']=drl(glob.glob(g+'/*-NPTH.drl')[0])
    r['min_drill']=min(list(r['drill_pth'])+list(r['drill_npth']))
    job=json.load(open(glob.glob(g+'/*.gbrjob')[0])); gs=job['GeneralSpecs']; r['job']=dict(size=gs.get('Size'),layers=gs.get('LayerNumber'),thickness=gs.get('BoardThickness'))
    ds=job.get('DesignRules',[]); r['design_rules']=ds
    r['gerbers_end_M02']=all(open(f).read().rstrip().endswith('M02*') for f in glob.glob(g+'/*.gbr'))
    # paste/side counts
    r['smd_top']=sum(1 for k in exp if F[k]['layer']=='F.Cu' and any(p[0][1]=='smd' for p in F[k]['pads']))
    r['smd_bottom']=sum(1 for k in exp if F[k]['layer']=='B.Cu' and any(p[0][1]=='smd' for p in F[k]['pads']))
    r['tht']=sorted(k for k in exp if any(p[0][1]=='thru_hole' for p in F[k]['pads']))
    rep[name]=r
# Wi-Fi / LAN variant BOMs for the main board
LAN_ONLY={'J9','U17','U18','C61','C62','C63','R122','R124','R125','R126','R132'}
rows=list(csv.DictReader(open(os.path.join(PKG,'main/main_bom.csv'))))
for var in ('wifi','lan'):
    out=[]
    for l in rows:
        refs=l['refs'].split(','); fit=[x for x in refs if not (var=='wifi' and x in LAN_ONLY)]; dnpv=[x for x in refs if x not in fit]
        for grp,flag in ((fit,l['dnp']),(dnpv,'DNP (Wi-Fi variant)')):
            if grp: out.append(dict(l,refs=','.join(grp),qty=len(grp),dnp=flag))
    with open(os.path.join(PKG,f'main/main_bom_{var}.csv'),'w',newline='') as fh:
        w=csv.DictWriter(fh,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
rep['variant_rule']=dict(lan_only_refs=sorted(LAN_ONLY),note='Wi-Fi variant: these refs DNP; R121/R123 stay fitted (U2-side defaults)')
json.dump(rep,open(os.path.join(PKG,'R7G_RD185_checks.json'),'w'),indent=1)
for n,r in rep.items():
    if n=='variant_rule': continue
    print('==',n,{k:v for k,v in r.items() if k not in ('testpoints','tp_nearest_part','design_rules')})
