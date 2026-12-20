"""R7I: per-file audit of the manufacturing package against its SHA-256 manifest + basic content checks."""
import os,hashlib,csv,re,json,sys
P=sys.argv[1]; OUT=sys.argv[2]; rows=[]
man={l.split()[1][2:]:l.split()[0] for l in open(f'{P}/R7I_SHA256SUMS.txt')}
TOOL=re.compile(r'^T\d+C',re.M)
for root,_,fs in os.walk(P):
    for f in sorted(fs):
        p=os.path.join(root,f); rel=os.path.relpath(p,P); b=open(p,'rb').read(); h=hashlib.sha256(b).hexdigest()
        ext=f.rsplit('.',1)[-1].lower(); chk=[]
        if ext=='gbr':
            t=b.decode('latin1'); chk.append('X2' if 'TF.FileFunction' in t else 'no X2'); chk.append('M02 end' if t.rstrip().endswith('M02*') else 'NO M02'); chk.append('mm' if '%MOMM*%' in t else 'units?')
        elif ext=='drl':
            t=b.decode('latin1'); n=len(TOOL.findall(t)); chk.append('METRIC' if 'METRIC' in t else 'units?'); chk.append('tools=%d'%n); chk.append('M30 end' if 'M30' in t else 'NO M30')
        elif ext=='gbrjob':
            j=json.loads(b); gs=j.get('GeneralSpecs',{}); chk.append('layers=%s thk=%s size=%s'%(gs.get('LayerNumber'),gs.get('BoardThickness'),gs.get('Size')))
        elif ext=='csv':
            n=sum(1 for _ in open(p,encoding='utf-8',errors='replace'))-1; chk.append('rows=%d'%n)
        elif ext=='pdf': chk.append('PDF' if b[:4]==b'%PDF' else 'NOT PDF')
        m='self' if rel=='R7I_SHA256SUMS.txt' else ('MATCH' if man.get(rel)==h else 'MISMATCH')
        rows.append([rel,len(b),h,'; '.join(chk),m])
w=csv.writer(open(OUT,'w',newline='')); w.writerow(['file','bytes','sha256','content_check','manifest']); w.writerows(rows)
bad=[r[0] for r in rows if r[4]=='MISMATCH']; iss=[(r[0],r[3]) for r in rows if 'NO ' in r[3] or 'units?' in r[3] or 'NOT PDF' in r[3] or 'no X2' in r[3]]
print(len(rows),'files; manifest mismatches:',bad,'; content issues:',iss)
for r in rows:
    if r[0].endswith(('gbrjob','.drl')) or r[0].endswith('.csv'): print(' ',r[0],'|',r[3])
