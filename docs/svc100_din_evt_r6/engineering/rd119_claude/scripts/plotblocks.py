import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pcbgeom, blocks, collections
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
col={'BUCK':'red','PSUMON':'orange','RELAYDRV':'purple','INHIBIT':'magenta','MCU':'navy','USBUART':'cyan','RS485':'green','DI':'olive','LAN':'brown','TP':'gray','FIXED':'black','MISC':'pink'}
files=sys.argv[2:]; fig,axs=plt.subplots(1,len(files),figsize=(13*len(files),9))
if len(files)==1: axs=[axs]
for ax,f in zip(axs,files):
  b=pcbgeom.load(f); pads=collections.defaultdict(list)
  for p in b.pads: pads[p.label.split('.')[0]].append(p)
  for fp in b.footprints:
    c=col[blocks.block_of(fp['ref'])]
    for p in pads[fp['ref']]: ax.fill(*p.geom.exterior.xy,color=c,alpha=.3 if fp['layer']=='B.Cu' else .85)
    ax.text(fp['x'],fp['y'],fp['ref'],fontsize=5,ha='center',color=c)
  for z in b.zones:
    if z['name']=='MAINS_ISO': xs,ys=zip(*z['outline']); ax.plot(xs+xs[:1],ys+ys[:1],'k--')
  ax.set_xlim(50,150); ax.set_ylim(125,74); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(os.path.basename(f)+' (solid=F, faint=B)')
for k,c in col.items(): axs[0].plot([],[],'s',color=c,label=k)
axs[0].legend(fontsize=8,loc='upper left'); plt.tight_layout(); plt.savefig(sys.argv[1],dpi=55)
