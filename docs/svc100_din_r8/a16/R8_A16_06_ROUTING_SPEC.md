# A16-06 — Routing specification, Standard PCB A (svc_pwr) and PCB B (svc_cpu)

**Status:** proposal for Independent Review, written before any routing.
- Today both boards carry only the KiCad "Default" net class (0.2 mm clearance / 0.2 mm track) and **no stackup**.
- Routing with that setup would not meet the 57 V miswire requirement or the current ratings. This spec adds rules; it never relaxes the existing ones.
- Calculator: `routing_rules_calc.py` → `.out` (IPC-2221B, ΔT 20 K).

## 1. Stackup (proposal)
4 layers, 1.6 mm FR-4 (Tg ≥ 150).
- Outer layers: 1 oz.
- Inner layers: 0.5 oz [ASSUMED fab standard; VERIFY at order — ordering is a PO decision].
- Layer use: L1 signal + power pours, L2 **solid GND**, L3 3V3 / signal, L4 signal + power pours.
- In the stackup the inner layers are 0.5 oz, so all high-current paths run on the outer layers or as pours.

## 2. Net classes
| Class | Nets (pattern) | Track min | Clearance to other nets | Basis |
|---|---|---|---|---|
| PWR_MAIN | 24V_IN, 24V_F, 24V_RAIL, 24V_OUT_SW, 24V_OUT_SW_X, RAIL_* switch nodes | **1.85 mm outer** or pour; inner not used for this current | 0.6 mm | F1 4.5 A → 5 A design |
| OUT_CH | OUT1…OUT6 | 0.55 mm outer / 2.7 mm inner (use outer) | 0.6 mm | TPS4H160B I_LIM max 2.0 A |
| RB_PWR | 24V_RB | 0.35 mm outer / 1.8 mm inner | 0.6 mm | TPS26600 I_OL ≈ 1.2 A → 1.5 A |
| BUCK | BUCK_SW, 24V_BUCK, +5V_BUCK | 0.5 mm, short loop, pour preferred | 0.2 mm (SW node 0.3 mm) | 1 A, EMI |
| FIELD | every net on a field terminal J1–J7 (24V_FIELD*, 24V_IR, RB_A/B, FA/FB_*_T, DI*_T, KEYCARD_T, WATER*_T, IR_*_T, IR_LED_K, SHLD*) **and** RB/FA/FB A/B on PCB B | 0.3 mm | **0.6 mm outer**, 0.1 mm inner | 57 V miswire requirement (IPC-2221B B2 31–150 V uncoated) |
| USB | USB_DP/USB_DN (PCB B) | pair, 90 Ω diff [width/gap from fab stackup calculator] | 0.2 mm | USB 2.0 FS |
| Default | rest (3V3 logic, I²C, safety logic) | 0.2 mm | 0.2 mm | fab min unchanged |

- The 0.6 mm clearance applies from FIELD/power-class nets to **any other net**, on the outer layers. The existing board rules (min 0.2 mm, edge 0.5 mm, hole 0.25 mm) stay as they are.
- GND: return currents for PWR_MAIN and OUT_CH go through the L2 plane plus outer pours. Every pin carrying more than 1 A gets ≥ 2 vias of 0.3 mm drill, each via ≈ 1 A conservative [VERIFY with fab via current tables].

## 3. Layout rules (from the safety design)
1. **GSENSE** is a Kelvin trace from its own measuring via in the CPU ground field. It carries no current and must not join the ground plane except at its measuring point (RL-R1 §8).
2. **Safety-logic nets** (KA_*, PWR_OK, CPU_PRESENT, GND_OK, SFL_OK, OUT_FAULT_N, RAIL_OK_*, OV_LATCH, LATCH_OK): no stubs or test-point branches beyond the existing TPs. Route them away from BUCK_SW and from the OUT_CH inductive-clamp loops.
3. **TPS4H160 / TPS26600 exposed pads:** thermal via arrays to L2/L4 per the TI layout guidelines (datasheet §11).
4. **Buck loop:** input C → switch → GND as small as possible, on L1 only, with no field nets underneath.
5. **ESP32 (PCB B):** antenna keep-out zone stays as in the CNX footprint, with no copper on any layer.
6. **RS-485 pairs:** route A/B as pairs; TVS/PTC go at the terminal side, before any branch.
7. **B2B J8 (PCB A) ↔ J2 (PCB B):** pin assignments unchanged. GND pins carry the return; the safety-signal pins keep their existing GND neighbours.
8. **Silkscreen:** clean the 408 (PCB A) and 66 (PCB B) silk warnings by moving labels, not by changing rules.

## 4. Method
- PCB B first (61 parts): apply the net classes, route (Freerouting for signals, power and USB by hand), then DRC.
- PCB A afterwards: power nets and pours by hand, then signals.
- Every step: native DRC 0 errors with the added rules, and a pad-net parity check against the native netlist.
- No DRC rule may be waived, and no footprint changed.
- PCB B routing waits for the decision on the USB-C position (MECH-USB-1). Doing PCB A first is also possible.
