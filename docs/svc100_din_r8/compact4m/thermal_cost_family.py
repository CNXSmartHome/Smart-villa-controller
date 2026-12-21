"""Family option: SVC-100 = 4M Core (Option C), SVC-200 = 6M Core + 2-channel Expansion (Option C). [ESTIMATE]"""
h = 7.0
def rise(P, W): A = 2*(W*89.7 + W*60.0)/1e6; return P/(h*A)
P100 = 2.90
P200 = 2.90 + 0.13 + 0.15 + 0.08 + 0.05     # + 2 ch driver, Exp rail switch, 3rd transceiver, misc
print(f'SVC-100 4M: {P100:.2f} W -> +{rise(P100, 71.6):.0f} K;  SVC-200 6M: {P200:.2f} W -> +{rise(P200, 107.6):.0f} K')
# area (routable mm2, same method as partition.py / R8_COMPACT_4M_FEASIBILITY §1)
core_pwr_top_C = (3480, 3850)        # Core power board top with bottom passives, transceivers moved to B
exp_pwr_top_C = 2400 * 0.75          # Expansion power/output part, 2 ch, shared 24 V input, bottom passives [ESTIMATE]
avail_A_6m = 81.54*107.3 - 2*107.3*7.25 - 43.2*6
need = [c + exp_pwr_top_C for c in core_pwr_top_C]
print(f'6M board A available {avail_A_6m:.0f} mm2; need {need[0]:.0f}-{need[1]:.0f} -> {need[0]/avail_A_6m*100:.0f}-{need[1]/avail_A_6m*100:.0f} %')
avail_B_6m = 107.3*64 - 43.2*6
needB = 3100 + 600
print(f'6M board B available {avail_B_6m:.0f} mm2; need {needB} -> {needB/avail_B_6m*100:.0f} %')
# 24 V input fuse with one shared input (SVC-200)
for hold in (0.5, 0.1):
    I = 6*hold + 1.26 + 0.2 + 0.2 + 0.14
    print(f'SVC-200 24 V input at {hold} A hold/ch: {I:.2f} A vs F1 4.5 A usable ~3.04 A -> {"OK" if I <= 3.04 else "OVER"}')
# cost @100 [ESTIMATE]
c200 = dict(parts=17.91 + 6.5, pcb=2*1.9, smt=1.85 + 0.4, b2b=0.65, term=2.0, enc=5.0, labour=0.8)
print('SVC-200 6M @100:', ' '.join(f'{k}={v:.2f}' for k, v in c200.items()), f'| total {sum(c200.values()):.2f}')
