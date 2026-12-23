"""A16-06/07: write the reviewed 4-layer engineering stackup into a board's (setup). Values = fab standard 1.6 mm 7628
4-layer [ASSUMED, VERIFY at order]: outer 1 oz (0.035), inner 0.5 oz (0.0175), prepreg 0.2104, core 1.065. Only the setup block
changes; refuses to run twice."""
import os, sys
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
p = os.path.join(B, f'svc_{sys.argv[1]}.kicad_pcb'); s = open(p).read()
assert '(stackup' not in s, 'stackup already present'
d = lambda n, t, th: f'\t\t\t(layer "{n}"\n\t\t\t\t(type "{t}")\n\t\t\t\t(thickness {th})\n\t\t\t\t(material "FR4")\n\t\t\t\t(epsilon_r 4.4)\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n'
c = lambda n, th: f'\t\t\t(layer "{n}"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness {th})\n\t\t\t)\n'
o = lambda n, t, th=None: f'\t\t\t(layer "{n}"\n\t\t\t\t(type "{t}")\n' + (f'\t\t\t\t(thickness {th})\n' if th else '') + '\t\t\t)\n'
blk = ('\t\t(stackup\n' + o('F.SilkS', 'Top Silk Screen') + o('F.Paste', 'Top Solder Paste') + o('F.Mask', 'Top Solder Mask', 0.01)
       + c('F.Cu', 0.035) + d('dielectric 1', 'prepreg', 0.2104) + c('In1.Cu', 0.0175) + d('dielectric 2', 'core', 1.065)
       + c('In2.Cu', 0.0175) + d('dielectric 3', 'prepreg', 0.2104) + c('B.Cu', 0.035) + o('B.Mask', 'Bottom Solder Mask', 0.01)
       + o('B.Paste', 'Bottom Solder Paste') + o('B.SilkS', 'Bottom Silk Screen')
       + '\t\t\t(copper_finish "None")\n\t\t\t(dielectric_constraints no)\n\t\t)\n')
anchor = '\t(setup\n'; assert s.count(anchor) == 1
open(p, 'w').write(s.replace(anchor, anchor + blk, 1))
print(f'{p}: stackup added (total {0.01*2+0.035*2+0.0175*2+0.2104*2+1.065:.4f} mm)')
