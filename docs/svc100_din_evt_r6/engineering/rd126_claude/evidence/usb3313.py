src=open('/home/claude/r6/fd_diffpair.py').read().split("H,T=0.2104,0.035")[0]
ns={}; exec(src, ns); z=ns['z']; H,T=0.0994,0.035
for W,S in [(0.12,0.15),(0.15,0.15),(0.15,0.20),(0.18,0.20)]:
    print('JLC06161H-3313 L1/L2 PP3313 0.0994 Er 4.1 W %.2f S %.2f Zdiff %.1f'%(W,S,2*z(W,S,H,T,4.1)), flush=True)
