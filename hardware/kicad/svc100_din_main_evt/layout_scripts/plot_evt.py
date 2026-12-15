import json,math,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); src=open('place_evt.py').read().split('# ---------------- group seeds')[0]; exec(src)
P=json.load(open('positions_evt.json'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
col={'01':'tab:red','02':'tab:orange','03':'tab:blue','04':'tab:green','05':'tab:purple'}
sh={r:next((g['sheet'] for g in GR if r in g['refs']),'03') for r in P}
fig,axs=plt.subplots(1,2,figsize=(20,9))
for ax,side in zip(axs,(False,True)):
    ax.add_patch(plt.Rectangle((CX-50,CY-42.5),100,85,fill=False,lw=2))
    for hx,hy in holesK: ax.add_patch(plt.Circle((hx,hy),4.9 if side else 4.0,fill=False,ls='--',color='k'))
    if side:
        for k in ribK: ax.add_patch(plt.Rectangle((k[0],k[1]),k[2]-k[0],k[3]-k[1],color='gray',alpha=.3))
    for r,p in P.items():
        p=tuple(p); c=crt(r,p[2],p[3])
        for num,typ,*q in pads(r,*p):
            m=pnet.get((r,num)) in MAINS
            if typ!='smd' or p[3]==side: ax.add_patch(plt.Rectangle((q[0],q[1]),q[2]-q[0],q[3]-q[1],color='red' if m else 'gray',alpha=.7 if m else .35))
        if p[3]!=side: continue
        ax.add_patch(plt.Rectangle((p[0]+c[0],p[1]+c[1]),c[2]-c[0],c[3]-c[1],fill=False,ec=col[sh[r][:2]],lw=1.3 if r in ANCH else .8))
        ax.text(p[0],p[1],r,fontsize=5 if (c[2]-c[0])*(c[3]-c[1])<30 else 7,ha='center',va='center')
    ax.set_xlim(CX-52,CX+52); ax.set_ylim(CY+45,CY-45); ax.set_aspect('equal'); ax.set_title('BOTTOM (seen from top, not mirrored)' if side else 'TOP')
plt.tight_layout(); plt.savefig(sys.argv[1] if len(sys.argv)>1 else 'evt_place.png',dpi=95)
