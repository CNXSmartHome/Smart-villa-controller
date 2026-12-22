# RD-A10-06 — EVT blocker dashboard (Prototype × 5)

Baseline 1728d87 → A10. Status: PASS = the pre-fabrication evidence is complete for the item (still not a bench result); CONDITIONAL = direction accepted, closure depends on a listed item; OPEN = not closed.
**Gates: fabrication, energizing, fault injection, 230 VAC, production tag/release and external upload remain NO-GO.**

| # | Blocker | Status | Evidence | Remaining to close (pre-fab) |
|---|---|---|---|---|
| E0 | BOM data integrity (IR-BOM-01…04) | **PASS (data only)** | `a10/R8_A10_01_IR_BOM_04.md`; 38/38 mutations; clone safety-logic parts replaced with TI originals | reviewer acceptance |
| E1 | V-7 RS-485 protection | CONDITIONAL | `R8_A10_V7_TBU_REVIEW.md`, candidate rev 2 ERC 0/0 | TVS final (SMAJ54CA 1.9 V margin), anti-surge R part, DIP peak rating, CM primary protector, merge ECO |
| E2 | RoomBus bias policy | CONDITIONAL | reviewer decision recorded (failsafe receivers on all CNX nodes) | RoomBus spec text (Codex/system), AC-term value on real cable |
| E3 | ECO-PI-1 buck/LDO network | OPEN | `R8_A10_POWER_INTEGRITY_REVIEW.md` | 5× rule vs C7 22 µF → OVP proof or C8 change; L1 33 µH part; C9 part |
| E4 | +3V3 current (SVC-200 501 mA) | OPEN | same | decide split-rail study vs single 500 mA LDO + measurement |
| E5 | ECO-DEC-1 decoupling | CONDITIONAL | `a10/R8_A10_04_ECO_DEC_1.md`, ERC 0/0, parity additions only | merge with the other ECOs in one controlled schematic change |
| E6 | Pre-existing DRC errors (ESP32 0.2 mm vias, USB-C NPTH, VSSOP 0.15 mm) | OPEN | A9 trial DRC reports | footprint / CM capability decision (no rule relaxation) |
| E7 | Routing, DRC clean, Schematic Freeze gate | OPEN | — | after E1, E3–E6 |
| E8 | KEFA/B2B mating, bottom-side THT DFM | OPEN | `a10/R8_A10_05_MECH_PLACEMENT.md` | PO drawings/STEP; CM selective-solder keep-out |
| E9 | EVT sourcing | CONDITIONAL | stock check (EVT 5: 0 short of resolved parts); TBU C913221 in JLC DB (2,089) | DMPH6050 consign/RFQ (PO), C667134 stock record, Littelfuse-original PTC (LUTE listed), TVS/TBU after ECO |
| E10 | Enclosure | OPEN | `hardware/mechanical/a10_envelope/` | width tolerance (0.5 mm/side), material evaluation (R4), model after placement freeze |

## R5 (EVT 5) BOM readiness
- Resolved parts: all in stock for 5 units (×2 + spares), as of the dated listing snapshot.
- Not yet orderable: 11 / 17 unresolved FIT refs (V-7 series ×4/×6 → TBU, RS-485 network R14–R25, C9).
- New parts from the ECOs: TBU-CA065-200-WH ×4/×6, SMAJ54CA, anti-surge R, 25 × 100 nF, L1 33 µH, possibly a second LDO. Their stock checks will be done when the ECOs are accepted.

## Pre-fabrication checks vs post-fabrication bench tests

| Pre-fabrication (design/CAD, this repo) | Post-fabrication (needs a separate energizing approval) |
|---|---|
| ERC 0/0, fresh netlist parity, BOM regression | Power-up sequence, 3V3 load profile (Wi-Fi + 3 buses) |
| Fault matrices (V-7, OVP charge sharing) by calculation | Miswire tests 28.8 V / 57 V / reverse, per DIP state, powered + unpowered |
| DRC clean with unchanged rules, CM DFM sign-off | TBU trip/reset, TVS temperature, AC-term SI at 9.6–115.2 kbaud |
| Footprint vs maker drawings, mating stack-up | OVP crowbar / clamp response, LDO reverse current at power loss |
| Thermal estimate (LDO, TVS) | Thermal soak in the printed enclosure; surge to the engineering targets (lab) |

## Evidence index (A10)
- KiCad 10 ERC: baseline pwr/cpu 0/0 (after the field refresh); V-7 candidate rev 2 0/0; ECO-DEC-1 candidate 0/0.
- Fresh netlists: `reports/a10/`. Nets identical to A9; field changes only, pwr 47 / cpu 4.
- PCB pad-net parity: 0 mismatches. Baseline copper unchanged.
- BOM: 0 failures, 38/38 mutations.
- SHA-256: `A10_SHA256_MANIFEST.txt`.
