#!/usr/bin/env python3
"""Placement plot: courtyards (F red, B blue), refs, ratsnest (MST per net, GND/+3V3 omitted), total ratsnest length.
usage: placeplot.py board.kicad_pcb out.png [movejson]"""
import re,sys,math,json,collections
sys.path.insert(0,'/home/claude/r4docs')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
t=open(sys.argv[1]).read()
def blocks(t,head):
    i=0
    while True:
        i=t.find('('+head,i)
        if i<0: return
        if t[i+1+len(head)] not in ' \n\t': i+=1; continue
        d=0;j=i
        while True:
            c=t[j]
            if c=='(': d+=1
            elif c==')':
                d-=1
                if d==0: break
            j+=1
        yield t[i:j+1]; i=j+1
MV=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}
fps={};pads=collections.defaultdict(list)
for fp in blocks(t,'footprint'):
    at=re.search(r'\(at ([-\d.]+) ([-\d.]+)\s*([-\d.]*)\)',fp); x,y,r=float(at.group(1)),float(at.group(2)),float(at.group(3) or 0)
    ref=re.search(r'\(property "Reference" "([^"]+)"',fp).group(1)
    side=re.search(r'\(layer "([^"]+)"\)',fp).group(1)[0]
    ox,oy=x,y
    if ref in MV: x,y=MV[ref][0],MV[ref][1]; r=MV[ref][2] if len(MV[ref])>2 else r
    cx=[];cy=[]
    for m in re.finditer(r'\(fp_(?:line|rect)\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_).)*?\(layer "[FB].CrtYd"\)',fp,re.S):
        for a,b in ((m.group(1),m.group(2)),(m.group(3),m.group(4))):
            a,b=float(a),float(b); c,s=math.cos(math.radians(r)),math.sin(math.radians(r))
            cx.append(x+a*c+b*s); cy.append(y-a*s+b*c)
    fps[ref]=(x,y,side,(min(cx or[x]),max(cx or[x]),min(cy or[y]),max(cy or[y])))
    for pd in blocks(fp,'pad'):
        net=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',pd)
        if not net or not net.group(1): continue
        a=re.search(r'\(at ([-\d.]+) ([-\d.]+)',pd); px,py=float(a.group(1)),float(a.group(2))
        c,s=math.cos(math.radians(r)),math.sin(math.radians(r))
        pads[net.group(1)].append((x+px*c+py*s,y-px*s+py*c,ref))
fig,ax=plt.subplots(figsize=(20,17))
ax.add_patch(plt.Rectangle((50,40),100,85,fill=False,lw=1))
for ref,(x,y,side,(a,b,c,d)) in fps.items():
    if ref.startswith('TP'): continue
    col='r' if side=='F' else 'b'
    ax.add_patch(plt.Rectangle((a,c),b-a,d-c,fill=False,ec=col,lw=0.8,ls='-' if side=='F' else '--'))
    ax.text(x,y,ref,fontsize=6,color=col,ha='center',va='center')
tot=0
SKIP={'GND','+3V3','AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
for n,P in pads.items():
    if n in SKIP or len(P)<2: continue
    inn=[P[0]];out=P[1:]
    while out:
        best=min(((math.dist(p[:2],q[:2]),i,p) for i,q in enumerate(out) for p in inn))
        d,i,p=best; q=out.pop(i); inn.append(q); tot+=d
        ax.plot([p[0],q[0]],[p[1],q[1]],'g-',lw=0.4,alpha=0.6)
ax.set_xlim(48,152);ax.set_ylim(127,38);ax.set_aspect('equal');ax.set_title('ratsnest (signals, no GND/+3V3/MAINS) total %.0f mm'%tot)
fig.savefig(sys.argv[2],dpi=90,bbox_inches='tight'); print('ratsnest mm',round(tot))
