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

## 5. Rev B — reviewer disposition on e44c127 (ACCEPT WITH REQUIRED CHANGES, routing GO for PCB A first)
Accepted:
- Stackup: 4 layers, 1.6 mm, outer 1 oz; inner 0.5 oz as an assumption. **L2 solid GND is required.** USB 90 Ω to be computed from the real stackup.
- PWR_MAIN, OUT_CH, RB_PWR: accepted as preliminary values.

Changes applied in this revision:
- **A. Inner clearance:** minimum stays **0.2 mm** everywhere. The FIELD inner value of 0.1 mm is withdrawn.
- **B. FIELD split:**
  - FIELD_SIG: 0.3 mm track, 0.6 mm outer clearance. Nets: RS-485 A/B (+ *_T), DI*_T, KEYCARD_T, WATER*_T, IR_RX_T, SHLD*.
  - **FIELD_PWR:** width from the limiting part of each circuit, 0.6 mm outer clearance:
    - 24V_FIELD / 24V_FIELD3 (PTC 0.2 A hold): ≥ 0.3 mm, sized to the PTC trip current;
    - 24V_IR (PTC 0.1 A) and IR_LED_K: ≥ 0.3 mm;
    - 24V_IN: belongs to PWR_MAIN.
- **New SAFETY class** (≥ 0.2 mm track):
  - Nets: KA_*, SFL_*, TRIP / hardware inhibit, PWR_OK, CPU_PRESENT, GND_OK, GSENSE, OUT_FAULT_N, RAIL_OK_*, OV_LATCH, LATCH_OK, PG_*.
  - Clearance to FIELD_*, BUCK_SW and the OUT switching paths: **≥ 0.6 mm on the same layer, 1.0 mm target**.
  - Where this cannot be met at an IC pin, record a finding to fix the placement or assess that point. Never lower a board-wide clearance.
- **OUT_CLAMP:** the coil-energy discharge path stays short and does not share a narrow ground return with safety logic.
- **C. PWR_MAIN 5 A is a starting target only.** Still to check:
  - simultaneous pull-in on all channels;
  - fault current before F1 clears;
  - neck-downs at pads and connectors;
  - via current;
  - ground return;
  - drop against the RD-A16.1 budget;
  - heat inside the DIN cabinet.
- **D. 0.6 mm is a 57 V miswire starting value, not surge qualification.**
  - The raw field nodes before the TVS/PTC need spacing set from the real worst-case voltage between each pair of conductors.
  - V-7 is not closed by clearance.
- **Routing order (PCB A):**
  1. Stackup + net classes, with the mapping of every net checked against the native netlist (overlapping rules included).
  2. Power + ground: pours, rails, vias, returns.
  3. Safety logic by hand.
  4. Buck + field circuits.
  5. Remaining signals.
  6. Native DRC + pad-net parity after each step.

## 6. Net classes applied to the boards (commits c787684, 976b153)
`gen/a16_netclasses.py` writes the net classes into `svc_pwr.kicad_pro` / `svc_cpu.kicad_pro` and the custom rules into `svc_*.kicad_dru`.
- PCB A: 64 nets in 7 classes. PCB B: 12 nets in 2 classes.
- The net lists are explicit and checked against the native netlist and the PCB file.
- The class clearance applies on every layer, which is stricter than the outer-only spec.

**Self-check that found an error:** the first version used the schematic names ("/24V_IN"). The PCB stores the names without "/", so no pattern matched and DRC ran with Default only, reporting no change. A canary (FIELD_SIG clearance set to 3 mm in a temporary copy) produced 0 violations, which exposed the problem. After the fix the same canary produces 304 clearance errors. So the rules are proven to be active.

**PCB A DRC with the rules** (`reports/a16/a16_svc_pwr_drc_netclasses.rpt`, still unrouted): **11 clearance errors**. All are between adjacent pins of the same IC, where the package pitch is smaller than the new rule:
- **FIND-RT-1** U41 / U45 TPS4H160B (HTSSOP-28, 0.65 mm pitch, 0.25 mm pad gap): OUT1…OUT4 / OUT5…OUT6, VS (24V_OUT_SW*) and NC pins against the 0.6 mm OUT_CH / PWR_MAIN class clearance. 10 errors.
- **FIND-RT-2** U1 buck: BUCK_EN (SAFETY) pad 4 next to 24V_BUCK pad 5, 0.35 mm gap against the 0.6 mm SAFETY_vs_switching rule. 1 error.

These cannot be met at the pins without changing the part. Per the reviewer: record them, do not relax the board-wide rule.

**Proposal for review:** a local exception limited to pad-to-pad inside the same footprint for U41, U45 and U1 only, at the pitch the manufacturer specifies:
- written as a custom rule `A.Parent == B.Parent && A.Parent in (U41, U45, U1)` with clearance min 0.2 mm;
- copper leaving the pins must reach the class clearance within a fan-out of ≤ 1 mm.

Basis:
- The pins are the part's own pinout, rated by TI for this package.
- The OUT-to-OUT voltage difference is ≤ 24 V in normal operation and ≤ 57 V in a miswire.
- The 0.6 mm value is the IPC-2221B B2 bare-board spacing. The standard has a separate column for component leads/terminations (A6, external, uncoated). Its value for 31–57 V is to be read from the standard; I have not checked it [VERIFY]. Without that value the exception rests on the TI package rating only.

The rule is not added until the reviewer accepts it.
