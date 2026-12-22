# RD-A10-05 — Mechanical and placement (A10)

Baseline 1728d87. No routing; safety-critical placement not locked; baseline PCBs unchanged.

## 1. TBU/TVS footprint fit under the field terminals (bottom side)

Footprint: KiCad stock `Fuse:Fuse_Bourns_TBU-CA` (courtyard 7.0 × 4.5 mm). The TVS stays SMA (7.0 × 3.5 mm).

**Pad mapping finding (fixed in candidate rev 2):** the TBU-CA terminals are pads **1 and 3**; pad 2 is the centre pad. A 2-pin fuse symbol would put the bus net on the centre pad. The A10 candidate therefore uses a 3-pin symbol (1 = terminal side, 3 = bus side, 2 = NC).
- Netlist check: F1 pin 1 RB_A_T, pin 3 RB_A, pin 2 unconnected.
- ERC 0/0; check_netlist 54 comps / 47 nets, 0 / 0.

Geometry per two-level terminal:
- The 3.81 mm KEFA THT pads are 2.4 mm square. The free band between the two pad rows is **10.3 mm** (y 162.05–172.35).
- Proposed: row 1 = TBU_A + TBU_B (4.5 mm), row 2 = TVS_A + TVS_B (3.5 mm) → 8.0 mm total, 1.15 mm courtyard margin to each pad row.
- Width: 2 × 7.0 = 14.0 mm, inside the 17.3 mm terminal span.
- This fits J5 (RB), J6 (FA) and J7 (FB) alike, so RB gets its two TBUs in the same band.

The A9 trial board keeps the 1206 placeholders: the baseline netlist has no TBU symbol. Swapping footprints there would break pad-net parity, so the fit above is geometric.

## 2. Bottom-side SMD under THT terminals — DFM
- About 1.15 mm courtyard-to-THT-pad margin is **less than a typical selective-solder keep-out (about 2–3 mm, CM-specific)**.
  - **Hand soldering of the THT terminals:** fine for EVT 5 units.
  - **Wave soldering:** not acceptable without glue/orientation rules.
  - **Selective soldering:** needs the CM's nozzle keep-out.
- → OPEN: CM confirmation (JLC THT process). If the keep-out is ≥ 2 mm, the TVS row must move to SMF/SOD-123FL TVS packages (≈ 3.8 × 1.9 mm) or the TBU/TVS go to the top side behind J8. That second option needs J8 moved, which affects B2B-1, so it is avoided.
- Bottom-part height ≤ 2.5 mm (TBU 0.8–0.9 mm, SMA ≈ 2.3 mm) → counts in the enclosure base clearance below.

## 3. Enclosure envelope (DIN 43880 6M, CNX 3D-printed)
Model: `hardware/mechanical/a10_envelope/svc_din6m_envelope.scad` (envelope only, not a printable part).

| Item | Value |
|---|---|
| Inner envelope | 100 × 81.5 × 20.0 mm (PCB A bottom parts 2.5 + PCB A 1.6 + max(gap 11.0 + PCB B 1.6 + top 3.3, terminal 15.0 [VERIFY])) |
| Outer with 2 mm walls | 104 × 85.5 × 24 mm |
| DIN 6M | 105 mm width, 90 mm height |
| **Finding** | Width leaves **0.5 mm per side** between the PCB edge and the inner wall at a 2 mm wall. Too tight for print tolerance → either the PCB width (100 mm) or the wall (≥ 1.6 mm with ribs) must change. Decision at placement freeze (OI-A8-28). |
| Material | Evaluate the finished part (R4): wall thickness, print orientation, heat (≈ 1.5–2 W inside), flame behaviour; no claim from the material name |

## 4. KEFA and B2B mating
JLC listings give maker drawings, but no mating stack-up has been checked yet. The data needed:
- KF2EDGRH-3.81 / 5.08 two-level header + KF2EDGKC plug: height, plug body vs the PCB B edge (0.5 mm plan gap from A9), insertion direction vs the front wall opening.
- 2044-2X36G00SA socket (8.5 mm) + X6521WV header (2.5 mm body, 6.0 mm mating): seating depth for the 11.0 mm gap.

**OPEN — PO to supply the STEP/drawings** (no account passwords requested). Incoming inspection plan as in A8.

## 5. Stable-topology groups (placement may proceed)
- ESP32 + local decoupling (A9 trial)
- TCA9555 × 2
- TPS4H160B output stages + KEFA output terminals
- B2B J8/J2 (frozen B2B-1)

Not placed: the V-7 line protection (topology fixed, footprints pending CM DFM), the power block (ECO-PI-1 / split-rail open) and the ECO-DEC-1 capacitors (not merged).
