"""whyrip.py BOARD NET [margin] : one A* link (smallest comp -> rest) with soft costs; prints the other-net items it would rip."""
import sys, os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
inp,net=sys.argv[1],sys.argv[2]; m=float(sys.argv[3]) if len(sys.argv)>3 else 10
sys.argv=['neglib','x','y']
import neglib as N
N.a.soft=float(os.environ.get('SOFT','200')); N.a.margin=m
b=N.load(open(inp).read()); cs=N.comps(b,net)
cs.sort(key=lambda c:(len([x for x in c if x.kind=='pad']),len(c))); A=cs[0]; B=[x for c in cs[1:] for x in c]
r=N.route(b,net,A,B,{})
if r is None: print('none',N.LAST); sys.exit()
for x in b.tracks+b.vias:
    if x.uuid in r[2]: c=x.geom.centroid; print('RIP',x.net,x.kind,x.layers[0] if x.kind=='track' else 'via','(%.2f,%.2f)'%(c.x,c.y))
for s in r[0]: print(' ',s[0],s[1],s[2])
print('vias',r[1])
