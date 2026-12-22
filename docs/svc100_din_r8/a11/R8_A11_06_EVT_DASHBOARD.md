# RD-A11-06 — EVT blocker dashboard (Prototype × 5)

Baseline 031c134 → A11. Status meanings:
- **PASS** = pre-fabrication evidence is complete (still not a bench result).
- **CONDITIONAL** = the direction is accepted, but closure depends on a listed item.
- **OPEN** = not closed.

**Gates: Schematic Freeze, fabrication, energizing, fault injection, 230 VAC, production tag/release and external upload remain NO-GO.**

| # | Blocker | Status | Evidence (A11) | Remaining (pre-fab) |
|---|---|---|---|---|
| E0 | BOM integrity + IR-AVL-01 | **PASS (data only)** | `a11/R8_A11_01_BOM_CLOSE_IR_AVL_01.md`; 40/40 mutations incl. the clone case; A11 netlists 0 failures | reviewer acceptance; LUTE PTC F5/F8/F9 OPEN |
| E1 | V-7 RS-485 protection | OPEN | `R8_A11_V7_PROTECTION_CONVERGENCE.md`; dynamic model; candidate rev 3 (TBU + TISP4070H3BJR-S) ERC 0 errors | 78 V impulse V(BO) vs THVD ±70 V; VDRM 58 V vs 57 V margin and temperature; GDT 2036-15 sourcing + footprint |
| E2 | RoomBus bias policy | CONDITIONAL | unchanged | RoomBus spec text (Codex/system) |
| E3 | OVP / 5× rule | OPEN | `R8_A11_POWER_SPLIT_OVP.md` (peak 3.55–3.86 V) | guaranteed clamp response ≤ 1 µs, or an input-side limiter (TPS26624) / bench proof |
| E4 | +3V3 capacity / split rail | OPEN | same; 27 cross-rail nets; interlock on 3V3_PERIPH | reviewer decision: split + second OVP vs single rail; back-feed series R; DDA/TLS850 not in JLC DB |
| E5 | ECO-DEC-1 | **PASS (CAD)** | merged into the engineering schematic (UUIDs kept), ERC 0/0 in project, parity 0/1152, BOMs regenerated | placement re-work: 54 courtyard overlaps, 4 caps > 5 mm from the pin |
| E6 | Pre-existing DRC errors | OPEN | unchanged | footprint/CM decision (no rule relaxation) |
| E7 | Routing, DRC, Schematic Freeze | OPEN | — | after E1, E3–E6 |
| E8 | KEFA/B2B mating, THT DFM | OPEN | `a11/R8_A11_05_MECH_ASSEMBLY.md` | PO drawings/STEP; CM keep-out |
| E9 | EVT sourcing | CONDITIONAL | see the table below | PO approval for consignment/RFQ |
| E10 | Enclosure width | OPEN | stack: 100 mm worst −0.8 mm interference → 98.5–99 mm candidate | CM outline tolerance, printed sample, move 5–10 edge parts |

## Sourcing (JLC parts DB snapshot 2026-12-22; not a quote; EVT5 ≈ 10–12 pcs per position incl. spares)

| Part | Code | Maker check | Stock | EVT5 | R100/R500 |
|---|---|---|---|---|---|
| TBU-CA065-200-WH | C913221 | Bourns | 2,089 | OK | OK for R100; R500 needs 2,000–3,000 → RFQ |
| TBU-CA065-100-WH | C840527 | Bourns | 490 | OK | short for R500 |
| TISP4070H3BJR-S | C911387 | Bourns | **91** | OK (≈ 40–60 needed) | **short** → Bourns distribution RFQ |
| P0640SCLRP | C223948 | Littelfuse | 103 | n/a (VS 77 V > 70 V) | — |
| "P0640SC" | C2901312 | **TECH PUBLIC clone — rejected (IR-AVL-01)** | 7,619 | — | — |
| GDT 2036-09-SM-RPLF | C720652 | Bourns | 9,521 | OK | OK, but holdover vs 57 V not shown |
| GDT 2036-15-SM-RPLF | — | not in DB | — | consignment | RFQ |
| MAX13442EASA+ | C1544035 | ADI/Maxim | 70 | fallback only | short |
| TPS7B8633QDDARQ1 / TLS850B0TEV33 | C2871868 / C3750823 | not in DB | — | consignment | RFQ |
| TPS26624DRCR | C1879891 | TI | 122 | candidate | short |
| 100 nF X7R 0603 ×25 (ECO-DEC-1) | C14663 | Yageo | basic part | OK | OK |

## Prototype-5 blockers in priority order
1. E3 OVP response proof direction (it decides the split/C9/clamp design).
2. E1 V-7 secondary choice (the impulse V(BO) question).
3. E4 split decision.
4. E10/E8 mating drawings.
5. E5 placement re-work.
6. E6/E7.

## Evidence index (A11)
- Commits: ae7dca1 (A11-01), ec8b5be (A11-02), d06a92a (A11-03), 9564cab and e4120c9 (A11-04), c2c0e9b (A11-05), this commit (A11-06).
- ERC (KiCad 10, Mac):
  - svc_pwr with ECO-DEC-1: 0/0.
  - V-7 rev 3: 0 errors, 3 warnings (GDT footprint not yet created).
- Netlists in `reports/a11/`.
- Pad-net parity: 0/1152.
- SHA-256: `A11_SHA256_MANIFEST.txt`.
