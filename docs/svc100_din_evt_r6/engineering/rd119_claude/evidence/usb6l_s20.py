src=open('/home/claude/r6/fd_diffpair.py').read().split("H,T=0.2104,0.035")[0]
ns={}; exec(src, ns); z=ns['z']; H,T=0.2104,0.035
for W in (0.34,0.36,0.38,0.40):
    print('JLC06161H-7628 L1/L2 (and L6/L5) Er 4.40 W %.2f S 0.20 Zdiff %.1f'%(W,2*z(W,0.20,H,T,4.4)), flush=True)
