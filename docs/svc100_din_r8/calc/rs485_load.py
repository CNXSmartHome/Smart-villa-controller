# DC differential model of one floor segment (worst case: transmitter at one end, receiver at the other end)
import itertools
UL=12e3; NODE_R=8*UL            # 1/8 UL per THVD2410 node -> 96 kOhm differential-ish load (approx.)
def vod_far(L, rpm, Rs, n=32, Rt=100.0, Rbias=None, tx_end='GW', V0=None, Rout=None):
    # driver Thevenin: VOD(54 ohm) = 1.5 V min [ASSUMPTION Rout=20 ohm]
    Rout = 20.0 if Rout is None else Rout
    V0 = 1.5*(54+Rout)/54 if V0 is None else V0
    seg = L/(n)                  # node spacing (n rooms + gateway)
    rloop = 2*rpm*seg            # A+B conductor resistance per segment
    # build ladder from far end back to the driver. Nodes 0..n; node0 = GW (no series protection), nodes 1..n rooms with Rs per line in their tap
    def tap_load(is_gw, term):
        z = NODE_R
        if term: z = 1/(1/z+1/Rt)
        if Rbias and is_gw: z = 1/(1/z+1/(2*Rbias+0.0) ) if False else z  # bias pulls both lines to rails: no DC diff load in symmetric model
        return z if is_gw else z+2*Rs
    order = list(range(n+1)) if tx_end=='GW' else list(range(n,-1,-1))
    far = order[-1]
    # ladder impedance seen from driver side going to far end, computing voltages
    # compute from far end: Z_k = tap_k || (rloop + Z_{k+1})
    taps = {k: tap_load(k==0, term=(k in (0,n))) for k in range(n+1)}
    drv = order[0]
    # driver node: its own tap terminated? (term at driver node is on its transceiver side, parallel to driver after Rs)
    Z=None; Zs=[]
    for k in reversed(order[1:]):
        Z = taps[k] if Z is None else 1/(1/taps[k]+1/(rloop+Z))
        Zs.append((k,Z))
    Zs=dict(Zs)
    Ztrunk = rloop + Zs[order[1]]
    drv_is_gw = (drv==0)
    Rs_d = 0 if drv_is_gw else 2*Rs
    term_d = (drv in (0,n))
    # driver: source -> (term at driver pins) || (Rs_d + Ztrunk)
    Zline = Rs_d + Ztrunk
    Zload = Zline if not term_d else 1/(1/Rt+1/Zline)
    Vpins = V0*Zload/(Zload+Rout)
    V = Vpins*Ztrunk/Zline          # at trunk point of driver node
    # walk to far end
    for i,k in enumerate(order[1:]):
        Zk = Zs[k]; V = V*Zk/(rloop+Zk)
    vt = V
    far_rs = 0 if far==0 else 2*Rs
    tapz = taps[far]
    v_rx = vt if far==0 else vt*(tapz-2*Rs)/tapz
    return Vpins, v_rx, Zload
rows=[]
for cable,rpm in (('CAT6 23AWG',0.066),('CAT5e 24AWG',0.084)):
  for L in (50,100,200):
    for Rs in (0,2.5,5,10):
      for tx in ('GW','ROOM32'):
        vp,vr,zl=vod_far(L,rpm,Rs,tx_end='GW' if tx=='GW' else 'END')
        rows.append((cable,L,Rs,tx,zl,vp,vr))
print('cable|L m|Rs/line ohm|TX at|Z seen by driver ohm|VOD at driver V|VID at far receiver V')
for r in rows: print('%s|%d|%.1f|%s|%.1f|%.2f|%.2f'%r)
