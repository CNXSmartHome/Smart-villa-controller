"""RD-191 DC single-fault model of the relay-gate / HMI-cable coupling (SELV, 3.3 V logic).
Nodal solve; ESP32 push-pull output modelled as ideal source + Rout (high 3.3V / low 0V).
Not a substitute for bench measurement. AO3400A Vgs(th) 0.65..1.45 V (datasheet range)."""
import numpy as np, itertools, json
VDD=3.3; ROUT=30.0; RG=100.0; RPD=4700.0; RLED=1000.0; VF=1.9
VTH_MIN,VTH_MAX=0.65,1.45
def solve(nodes,branches,fixed):
    idx={n:i for i,n in enumerate(nodes)}; N=len(nodes)
    G=np.zeros((N,N)); I=np.zeros(N)
    for a,b,r in branches:
        g=1/r
        for x,y in ((a,b),(b,a)):
            if x in idx:
                G[idx[x],idx[x]]+=g
                if y in idx: G[idx[x],idx[y]]-=g
                else: I[idx[x]]+=g*fixed[y]
    return dict(zip(nodes,np.linalg.solve(G,I)))
def case(opt,fault,states):
    # nodes per channel k: G{k} gpio pin, T{k} gate, C{k} cable conductor (main-board J6 side)
    fixed={'VDD':VDD,'GND':0.0}; br=[]; nodes=[]
    for k in (1,2):
        fixed[f'S{k}']=VDD if states[k] else 0.0
        nodes+= [f'G{k}',f'T{k}',f'C{k}']
        br+= [(f'S{k}',f'G{k}',ROUT),(f'G{k}',f'T{k}',RG),(f'T{k}','GND',RPD)]
        if opt=='current': br.append((f'G{k}',f'C{k}',0.001))
        elif opt=='A_series_1k': br.append((f'G{k}',f'C{k}',1000.0))
        elif opt=='C_NC': br.append((f'C{k}','GND',1e9))   # floating conductor
        elif opt=='B_buffer':  # buffer: cable driven from a separate source, input isolated
            fixed[f'B{k}']=VDD if states[k] else 0.0; br.append((f'B{k}',f'C{k}',30.0)); br.append((f'G{k}','GND',1e9))
        # HMI LED load approximated as 1k to (VF) when on: ignore (worst case for gate coupling is no load)
        br.append((f'C{k}','GND',1e7))
    if fault=='adjacent_short': br.append(('C1','C2',0.05))
    elif fault=='short_to_3V3': br.append(('C2','VDD',0.05))
    elif fault=='short_to_GND': br.append(('C2','GND',0.05))
    v=solve(nodes,br,fixed)
    i_g1=(fixed['S1']-v['G1'])/ROUT; i_g2=(fixed['S2']-v['G2'])/ROUT
    return v,i_g1,i_g2
rows=[]
for opt in ('current','A_series_1k','B_buffer','C_NC'):
    for fault in ('none','adjacent_short','short_to_3V3','short_to_GND'):
        for st in ({1:1,2:0},{1:0,2:1}):
            v,i1,i2=case(opt,fault,st)
            for k in (1,2):
                cmd=st[k]; vg=v[f'T{k}']
                if cmd==0 and vg>=VTH_MIN: verdict='UNINTENDED ON POSSIBLE' if vg<VTH_MAX else 'UNINTENDED ON LIKELY'
                elif cmd==1 and vg<VTH_MAX+1.0: verdict='COMMANDED ON MAY FAIL (fail-safe direction)'
                else: verdict='OK'
                rows.append(dict(option=opt,fault=fault,ch=k,cmd=cmd,Vgate=round(vg,3),Igpio_mA=round(1000*(i1 if k==1 else i2),1),verdict=verdict))
bad=[r for r in rows if r['verdict'].startswith('UNINTENDED')]
over=[r for r in rows if abs(r['Igpio_mA'])>28]
print(f"{'option':12} {'fault':15} ch cmd  Vgate  Igpio_mA verdict")
for r in rows: print(f"{r['option']:12} {r['fault']:15} {r['ch']}  {r['cmd']}  {r['Vgate']:6.3f} {r['Igpio_mA']:8.1f} {r['verdict']}")
print('\nUnintended-ON cases by option:',{o:sum(1 for r in bad if r['option']==o) for o in ('current','A_series_1k','B_buffer','C_NC')})
print('GPIO >28 mA (ESP32 sink abs-max class) cases by option:',{o:sum(1 for r in over if r['option']==o) for o in ('current','A_series_1k','B_buffer','C_NC')})
json.dump(rows,open('rd191_fault_sim.json','w'),indent=1)
