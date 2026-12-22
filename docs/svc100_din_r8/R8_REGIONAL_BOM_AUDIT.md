# R8 A8 — Regional BOM audit (RD-A8-BOM-REVIEW)

| | |
|---|---|
| Review baseline | 688dd6d (`hardware/svc100-din-r8-claude`) |
| Date / evidence date | 2026-12-22 |
| Standard | `docs/standards/CNX-RSC-001.md` (draft rev 1.0) |
| Gates | Schematic Freeze, PCB fabrication, energizing, 230 VAC and production tag all stay **NO-GO**. No BOM was uploaded to any factory. R7I was not touched |

Evidence classes follow CNX-RSC-001 §7: **Verified / Candidate / Rejected / Not Verified.**
"Verified" means the vendor documents match the requirement. It does not mean a bench test. Every line below has its URL, stock and date in `R8_APPROVED_VENDOR_LIST.csv` or `R8_COMPONENT_ALTERNATIVES.csv`.

## Rev 2 — response to reviewer disposition on d72a7be (ACCEPT WITH REQUIRED CHANGES, Engineering GO only)

| # | Item | Done in this round | Status | Evidence |
|---|---|---|---|---|
| 1 | IR-BOM-01 | Test rev 2 checks capacitance and tolerance, resistor voltage against the rail, and power. Identity is proven from two sources independent of the catalog: listing records (`gen/lcsc_identity.csv`, 100 rows read from the JLC DB through the Mac on 2026-12-22) and the MPN decode (`gen/mpn_decode.py`). It also checks duplicate, missing and extra refs against the KiCad netlists, and FIT/DNP + MPN/LCSC/Value parity for both variants. 24 mutations over the main BOM, both variant BOMs and the identity table: **24/24 caught**, including the reviewer's C10 case | Closed, pending reviewer | `test_bom_integrity.py`, `test_bom_mutations.py` |
| 1a | Findings from the identity check | Catalog MPNs were wrong for C49678 (YAGEO CC0805KRX7R9BB104), C105175 (Taiyo MSASU31LBB5106KTNA01) and C105480 (FH 1206X226K160NT). C328421 is 100 V. Parts not in the JLC assembly DB or low on stock were replaced by in-DB parts of the same or better rating: C95841, C90540, C137796, C131054 | Done | commit 74fd4b2 |
| 2 | IR-BOM-02 | Unresolved FIT refs are now counted exactly: **SVC-100 = 11, SVC-200 = 17** (TBD included), with an allowlist and reasons. The cost study no longer costs them | Closed, pending reviewer | OPEN_REFS |
| 3 | V-7 | Full matrix: 16 DIP states × 7 sources × 4 series options. Sub-trip faults overload 11–14 of 16 states at 24 V with **any** series element. PTC at 57 V puts 2–10 J into the TVS (rated about 0.4 J). The 50 V DIP does not cover the fault. RB needs a series element | **OPEN**, nothing qualified | `R8_A8_V7_SERIES_PROTECTION_REVIEW.md` rev 2 |
| 4 | C9/C7 | TPS7B86 SBVS362D (Rev E not found). Inductor Isat margin is 2.6 %. The 3V3 coincident peak (about 501 mA) is above the 500 mA LDO rating. Thermal, ESR and charge sharing were screened. 120 µF + 10 µF stays a candidate | **OPEN** | `R8_A8_C9_LDO_COUT_REVIEW.md` rev 2 |
| 5 | DMPH6050SSDQ-13 | Kept for EVT. LCSC 17,210 in stock (MOQ 1) but not in the JLC DB. DigiKey about 2.1–2.3k (€0.628 @100), 40-week manufacturer lead time. RFQ text prepared, **not sent** | **OPEN** (quote) | `R8_A8_EVT_SOURCING_ACTIONS.md` |
| 6 | KEFA / B2B 2x36 | Kept for EVT. Drawing, mating stack-up and incoming inspection listed | **OPEN** | same |
| 7 | AVL | Exact MPN, stock type, MOQ, lead time, quote and quote date. Every missing field is OPEN | Done | `R8_APPROVED_VENDOR_LIST.csv` |
| 8 | CNX-RSC-001 | Rev 1.0 + amendments A1–A8 (wording for the reviewer to confirm) | Pending PO | `docs/standards/CNX-RSC-001.md` |
| 9 | Placement | Reserved zones for V-7 and C9/C7. Found: protection parts 20–60 mm from the terminals, and C10/C9 14–25 mm from U2 OUT. No moves this round | Partial | `a8/R8_A8_PLACEMENT_STATUS_P0.md` |
| 10 | Stale schematic fields | Edited in place, no UUID or connectivity change. KiCad 10 ERC 0/0. Netlist, PCB and B2B parity proven | Done | `reports/a8/A8_FIELD_REFRESH_PARITY.md` |
| 11 | Cost | 500-unit design-to-cost basis. Estimate and quote tables kept separate (all quotes OPEN) | Done | `R8_COST_OPTIMIZATION.md` rev 2 |
| 12 | Quote-only BOM | `R8_QUOTE_BOM_SVC-100/200.csv`, **not uploaded** | Done | `calc/quote_bom_a8.py` |

LCSC-only parts in the BOM (consignment or global sourcing): C5273044 DMPH6050, C5252682 (22 µF 16 V X7R 1206; no X7R 16 V 1206 found in the JLC DB), C667134 (76.8k 0.1 %; none found in the JLC DB).

Low-stock items to watch:

- R23 → C131054 (resolved);
- C2686443 18.7k 0.1 %: 2,171 in stock;
- B2B socket: 17 in stock;
- TPS7B8633: 30 in stock.

---

## 1. P0 — BOM integrity (rev 1, done on d72a7be)

### 1.1 Root cause and fix
`gen/partdb.py` picked the first rule whose value-prefix matched. Because of that, "10k 0.1%" matched the "10k" rule and inherited a 1 % part, and the same happened for package and dielectric.

The fix:

- New `gen/passive_match.py` matches on value, tolerance, package, voltage, dielectric and power.
- If no part meets every attribute, the line stays **UNASSIGNED** and the reason is recorded.
- Unstated MLCC voltage requires ≥ 2× the netlist rail. An unknown rail requires 50 V.
- Unstated dielectric must be X7R, X7S or C0G.
- Non-passive stems must be a prefix of the value's first token, and the MPN's package code must match the footprint.

### 1.2 Reviewer items

| Ref | Requirement | Was | Now | Status | Evidence |
|---|---|---|---|---|---|
| R9/R14 | 10k 0.1 % 0603 | C25804 (1 %) | **C328421** RESI PTFR0603B10K0P9, 0.1 % 25 ppm, 9,107 in stock. C39050 kept as alternate | Verified (C39050: Candidate, LCSC "Not available now") | LCSC C328421 / C39050 |
| R12 | 4.7k 0805 | C23162 (0603) | **C17673** 0805W8F4701T5E, 1 %, 125 mW | Verified | LCSC C17673 |
| C10 | 10µF 16V X7R 0805 | C15850 (X5R) | **C141287** Taiyo EMK212BB7106MG-T, X7R ±20 %, 14,420 in stock | Verified | LCSC C141287 |
| F1 | JFC1206-1450FS | Mfr "Brightking" | Mfr **Shenzhen JDT Fuse**, C136350, 4.5 A 63 V, 50 A breaking | Verified | LCSC C136350 |
| R7 | 13k 1 % 0603 | — | Reviewer code **C2780040 not found** → C144700 YAGEO AC0603FR-0713KL | Verified (reviewer code: Not Verified) | LCSC C144700 |
| R8 | 18.7k 0.1 % 0603 | — | Reviewer code **C860168 not found** (C860169 is 18k) → C2686443 Viking ARG03BTC1872 | Verified | LCSC C2686443 |
| R13 | 76.8k 0.1 % 0603 | — | Reviewer code **C1729419 not found** → C667134 FH TD03G7682BT | Verified | JLC C667134 |
| C8 | 2.2µF 16V X7R 0805 | — | **C28234** CL21B225KOFNNNE, 151,300 in stock | Verified | LCSC C28234 |
| C9 | 220µF 6.3V polymer | TBD | **UNASSIGNED**. C128504 has ESR 15 mΩ (inside the 1 mΩ–2 Ω window), but its package (6.3×6) does not match the footprint, and the **total +3V3 capacitance of 242 µF exceeds the TPS7B86 maximum** | **Rejected as specified** | `R8_A8_C9_LDO_COUT_REVIEW.md` |
| C14 | 1nF C0G | no LCSC | **C163508** CL10C102JB8NNNC 50V C0G, 141,000 in stock | Verified | LCSC C163508 |
| U21/U24 | SN74LVC2G14DCKR | no LCSC | **C37361** TI, SC-70-6 (DCK) | Verified | LCSC C37361 |

### 1.3 Further defects the new matcher and test found

| Item | Finding | Action |
|---|---|---|
| C17/C19 220nF | C21120 was listed as `CL10B224KO8NNNC` (16 V). LCSC C21120 is **CL10B224KA8NNNC (25 V)** | MPN corrected. Catalog code-decode test added |
| C3/C11/C13 1µF, cpu C1 10µF | Value states neither voltage nor dielectric. The old match was X5R | X7R parts assigned using the netlist rail rule (C5199872 50 V, C141287 16 V) |
| C7 22µF, C35/39/61 10µF 50V | Dielectric unstated; old match X5R | X7R C5252682 / C89632 |
| R11 1R 1206, R101… 220R, R23 499k | Unassigned, or code not re-verified | C17928 / C22962 / C325645 Verified |
| Logic package rule | `74LVC1G02GW` is SOT353 and would not fit a SOT-23-5 pad | Package-code rule added (not used in A8) |
| Schematic fields | The MPN/LCSC fields inside `svc_*.kicad_sch` still carry the old values. Regenerating changes symbol UUIDs, which would break the PCB link | The BOM CSV is authoritative and has a column listing stale fields. The fields refresh at the next KiCad 10 regen with PCB re-sync |

### 1.4 Regression test
`gen/test_bom_integrity.py` runs:

- known-bad cases;
- an MPN-code decode against the catalog attributes (Samsung CL, Uni-Royal, Yageo CC/RC, FH);
- a check that every assigned BOM line meets the requirement parsed from its value, footprint and rail;
- checks on the reviewer-named refs.

Result: **0 failures on the new BOM, 52 failures on the 688dd6d BOM.** A mutation (old C21120 MPN) is caught.

### 1.5 Bias / termination network (604R, 560R, 120R)
These stay **UNASSIGNED**, as the reviewer instructed. `R8_A8_V7_SERIES_PROTECTION_REVIEW.md` shows that every DIP-ON state overloads the 0805 resistors (9×–55×) and the DIP contacts at a 24 V miswire. It also shows that **the RB bus has no series element at all**. V-7 stays OPEN.

## 2. P1 — supply chain

| Part | Primary (stock 2026-12-22) | R5 | R100 | R500/1000 | Alternate / study | Status |
|---|---|---|---|---|---|---|
| B2B socket 2x36 8.5 mm | C49569848 (17) | ok (≤ 8 units) | **no** | no | 2× Hong Cheng HC-PM254-8.5H-2x18PZ C22373923 (489) | Candidate (study §2.1) |
| B2B header 2x36 | C2883970 (983) | ok | ok | tight | Amphenol 861400722YO10LF C464661 (40) | Verified / Candidate |
| KEFA 5.08 2x2P / 2x3P / 2x6P | C577720 (97) / C577721 (54) / C577724 (54) | ok | **no** | no | DEGSON / KANGNEX 2-level: **none found on LCSC this round**. Single-level parts exist (DEGSON 2EDGR C699495, KANGNEX WJ15EDGRC C8406) | Not Verified (needs a vendor 2-level drawing, or a PO decision on single-level with a longer edge) |
| KEFA 3.81 2x4P | C577686 (956) | ok | ok | no | same | Verified |
| TPS7B8633QKVURQ1 | C2864823 (30); DigiKey HK 4,688 | ok | Thai/HK distributor buy | same | TPS7B8633QDDARQ1 (HSOIC-8, footprint change); TPS7B88 Rejected (no EN pin) | Candidate |
| DMPH6050SSDQ-13 | LCSC page exists, **not in the JLC assembly DB**; DigiKey about 2,300; 12 wk | consigned only | consigned | consigned | none found | **P0 sourcing blocker** (rail switch, ECO-7: focused review) |
| DIP switch | C126850 (734–2,304), 24 V / 25 mA | ok | ok | ok | BXCONN DSIC-4P-TP C54582439 (50 V / 100 mA), preferred for V-7 | Candidate |
| Inductor 22 µH, Isat 2 A | C168080 (13,972) | ok | ok | ok | SWPA6045S220MT C83454 has **Isat 1.8 A → Rejected**; SOREDE C2827405 Not Verified | Verified primary |
| Bulk Al 220 µF 50 V | C134819 Lelon (59,825), 105 °C / 5000 h | ok | ok | ok | second maker not read | Verified |
| Polymer C9 | — | — | — | — | Nichicon PCS0J221MCL1GS C2875233 (5000 h). C9 value must change first | Candidate |
| Restricted ICs (TPS4H160B, TPS26600, THVD2410, TPS3700, TPS3808) | all in JLC stock (1,088–14,904) | ok | ok | THVD2410 tight at 500 | THVD2450, TLV6700, TPS26602: Candidate, each needs a **focused review** | Verified primary, alternates unapproved |

### 2.1 B2B: one 2x36 vs two 2x18 (study, no change)

| Criterion | 2x36 (A8) | 2 × 2x18 end to end |
|---|---|---|
| Pin map, GND contacts, guard pins, CPU_PRESENT | unchanged | Same 72 pins only if the second part continues the numbering. Every GND, guard and CPU_PRESENT pin must keep its position. **No reduction allowed.** The B2B-1 parity check (`b2b_parity.py`) must stay 72/72 |
| Mechanical mating | one housing | Two housings: alignment tolerance between them, and the press/unmate force is shared. A drawing check of both parts plus the header is needed |
| Supply | socket stock 17 | C22373923 has 489 (THT, 8.5 mm, gold, square hole) |
| Footprint | one | Two footprints with a fixed 45.72 mm pitch between pin 1s (36 × 2.54 / 2). A PCB change on both boards |

Result: **Candidate for R100 sourcing only.** It needs a focused mechanical review against the real connector drawings. No change in this round.

## 3. P2 — later / nice to have
- Second makers for the 10 µF 50 V X7R 1206 and the 220 µF 50 V bulk capacitor.
- Vendor drawing for a DEGSON or KANGNEX 2-level header.
- JLC Basic consolidation (cost lever L1).
- Thai 3D-print quotes for the enclosure.

## 4. Open decisions for PO / Reviewer
1. V-7: Option A (TBU) or Option B (≥ 60 V PTC + 50 V DIP + bias default OFF). In either case, a series element for **RB** (ECO).
2. C9/C7: a focused power review of the screened pair (C9 120 µF + C7 10 µF), or another solution.
3. DMPH6050SSDQ-13: consignment, or a sourcing review for a JLC-assemblable rail switch.
4. KEFA 5.08 stock below R100: buy ahead, or qualify an alternate maker from a drawing.
5. Approval to upload the BOM to the JLC BOM tool for a real quote (not done).
6. CNX-RSC-001 rev 1.0 approval.
