"""A5 D-05: local rail supervisors (TPS3808G01, SBVS050N: adjustable SENSE threshold 0.405 V, '0.5 % threshold accuracy for VIT <= 3.3 V'
[VERIFY min/max table for G01], SENSE input pulse width to RESET 20 us, tD with CT=100 pF 0.75/1.25/1.75 ms, tPD 30..50 us class).
Divider 430k/10k 1 %."""
vit = 0.405
for lab, k, rt, rb in (('min', 1-0.005, 430e3*0.99, 10e3*1.01), ('max', 1+0.005, 430e3*1.01, 10e3*0.99)):
    print(f'rail trip {lab}: {vit*k*(rt+rb)/rb:5.2f} V')
print('Hysteresis: TPS3808 has no specified SENSE hysteresis in the extracted data [OPEN-R1] -> chatter near threshold is possible;')
print('  harmless for safety (a trip only clears the SFL; re-arm needs firmware + FLT_REL edge), but it is a nuisance-trip risk.')
print('Coverage: a rail dip below 17.39..18.26 V lasting >= 20 us trips the SFL within ~50 us + logic (< 100 us) -> outputs OFF via KA_CLR/AND;')
print('  recovery of the rail does NOT restore outputs (fresh FLT_REL edge + FW-A4-1 needed).')
print('Uncovered: dips that stay above the trip point, or shorter than 20 us. Requirement R-D05-1: contactor drop-out voltage (CHINT NCH8 24 V')
print('  coil, pending data) must be below 17.39 V (minimum trip), so any dip that can drop a contactor is detected. [OPEN until CHINT data]')
print('Blanking requirement R-D05-2: t_blank(min) > rail ramp(max, ECO-7) + tD(max 1.75 ms) + logic. t_blank(min) depends on 1G14 VT+ (OPEN-T1).')
print('  At tau_min 4.19 ms the RC reaches 0.5*VCC after 2.9 ms and 0.7*VCC after 5.0 ms -> if VT+ >= 0.5*VCC, t_blank >= 2.9 ms.')
print('  ECO-7 provisional ramp ~0.3 ms -> 0.3 + 1.75 = 2.05 ms < 2.9 ms (margin 0.85 ms, provisional, depends on ECO-7 final + VT+).')
print('Blanking residual R-D05-3: a rail dip inside the blanking window is masked -> FW rule FW-A5-3: no ON command before 10 ms after KA_EN1/2 = 1.')
