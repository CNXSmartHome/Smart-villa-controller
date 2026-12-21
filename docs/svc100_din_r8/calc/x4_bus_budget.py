"""SVC-X4 bus capacity and power budget (A4 interface study). Inputs: RoomBus V1 reconciliation P1/P8/L5
(115 200 8N1, reply start <= 3 ms, 16 nodes ~ 77.8 ms per polling cycle). [ESTIMATE] where marked."""
BIT = 1 / 115200; BYTE = 10 * BIT
per_node_rb = 77.8e-3 / 16                       # measured-model figure from RoomBus V1 (L5), per room node
def x4_tx(req=18, resp=22, turn=1.5e-3, gap=0.5e-3):  # X4 transaction: OUTPUT_SET/KEEPALIVE + STATUS reply [ESTIMATE frame sizes]
    return (req + resp) * BYTE + turn + gap
t_x4 = x4_tx()
print(f'RoomBus room node ~{per_node_rb*1e3:.2f} ms/transaction; X4 keep-alive transaction ~{t_x4*1e3:.2f} ms')
print('rooms nodes | X4 modules | X4 polled every cycle -> cycle ms | X4 every 2nd cycle -> cycle ms | T_COMM (3 x X4 interval) ms')
for nodes in (8, 16):
    for x4 in (0, 1, 2, 4, 8):
        c1 = nodes * per_node_rb + x4 * t_x4
        c2 = nodes * per_node_rb + x4 * t_x4 / 2
        print(f'  {nodes:5d} | {x4:3d} | {c1*1e3:6.1f} | {c2*1e3:6.1f} | {3*c1*1e3:6.0f} / {3*2*c2*1e3:6.0f}')
print('Dedicated bus (Field Bus A/B as X4 master), X4 only:')
for x4 in (1, 2, 4, 8, 16):
    c = x4 * t_x4
    print(f'  {x4:3d} modules -> cycle {c*1e3:5.1f} ms, T_COMM 3x = {3*c*1e3:5.0f} ms (floor 100 ms)')
print('--- X4 node power (logic only, from its own 24 V input) [ESTIMATE]')
logic_3v3 = {'MCU (Cortex-M0+/ESP32-C3 class, no radio)': 0.030, 'THVD2410 idle/driving avg': 0.012, 'logic + supervisors + LEDs': 0.008}
i33 = sum(logic_3v3.values()); p_in = 3.3 * i33 / 0.80 + 4 * 24 / 115e3 * 24 / 24
print(f'  3V3 load {i33*1e3:.0f} mA -> ~{p_in:.2f} W from 24 V ({p_in/24*1e3:.0f} mA)')
for hold in (0.1, 0.5):
    print(f'  outputs 4 x {hold} A hold -> X4 24 V input {4*hold + p_in/24:.2f} A (inrush 1 A/ch, staggered by Sequential Start)')
print('--- RoomBus 24 V pair (eFuse 1.14-1.26 A, nodes already ~0.74 A per RB-04): X4 must NOT be powered from it')
