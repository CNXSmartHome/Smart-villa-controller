import json,math,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__))); src=open('place_evt.py').read().split('# ---------------- group seeds')[0]; exec(src)
pos={k:tuple(v) for k,v in json.load(open(sys.argv[1])).items()}
ov=[]; it=[(r,p,bb(r,p,0)) for r,p in pos.items()]
for i,(r1,p1,b1) in enumerate(it):
    for r2,p2,b2 in it[i+1:]:
        if p1[3]==p2[3] and b1[0]<b2[2]-1e-6 and b2[0]<b1[2]-1e-6 and b1[1]<b2[3]-1e-6 and b2[1]<b1[3]-1e-6: ov.append((r1,r2))
mpad=[q for r,p in pos.items() for num,typ,*q in pads(r,*p) if pnet.get((r,num)) in MAINS]
md=min((math.hypot(max(m[0]-q[2],q[0]-m[2],0),max(m[1]-q[3],q[1]-m[3],0)),r,num) for r,p in pos.items() for num,typ,*q in pads(r,*p) if pnet.get((r,num)) not in MAINS and not str(pnet.get((r,num),'unconnected')).startswith('unconnected') for m in mpad)
print('overlaps',ov); print('min SELV-MAINS pad gap %.2f mm at %s.%s'%md)
