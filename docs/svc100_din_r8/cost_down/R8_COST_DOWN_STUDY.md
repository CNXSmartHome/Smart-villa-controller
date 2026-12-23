# SVC-100 / SVC-200 R8 — Competitive hardware benchmark and design-to-cost study (RD-COST-01 … 05)

| | |
|---|---|
| Baseline | e21b475 (+ A14 fixes 1cd7e07 … 1e1d0a8 on `hardware/svc100-din-r8-claude`) |
| Status | **Study only.** No baseline change, no ECO raised, no RFQ, no upload, no energising. Every candidate below needs Independent Reviewer disposition (ECO) before it can enter the schematic. |
| Study target @500 | SVC-100 PCBA $20–25, SVC-200 PCBA $25–32 — a study rate, **not** a reason to reduce fail-safe, miswire protection or the hardware keep-alive |
| Priority | Prototype-5 EVT comes first; nothing here blocks or changes the EVT build |
| Generated data | `cost_down.py` → `COST_BY_BLOCK.md`, `cost_summary.json` |

All prices are LCSC/JLC listing prices or [ESTIMATE]. JLC fees from the JLC help pages (2026): Economic PCBA setup ≈ $8 per board, **$3 per unique extended part per order**, SMT ≈ $0.0016–0.0017 per joint, hand/THT soldering **$3.5 per order + $0.0173 per joint**.

---

## 1. Competitive benchmark (public information only; no third-party PCB files or geometry used)

| Product | Supply | Outputs | Inputs / bus | Power path & protection (as published) | Safety / fail-safe features | Retail (1 pc) |
|---|---|---|---|---|---|---|
| **KinCony KC868-A4** (schematic public) | 12 V | 4 relays via ULN2003A + 74HCT125 | 4 opto DI (EL357), 4 AI (LM324), 2 DAC (TLC2262), RS-232 (SP3232), IR/433 MHz, CH340C USB | XL1509-5 buck + LM1117-3.3; SS34 series diode; no TVS or fuse identified | none beyond MCU firmware | ~$30 class |
| **KinCony KC868-A4S** (schematic public) | 12 V | 4 relays via 74AHCT125 + SS8550 | 12 opto DI (E3H7), PCF8574 ×2, PCA9685, LM224 ×5, **MAX13487E RS-485**, LAN8720A Ethernet | XL1509-5, XL1509-ADJ, TLV62565; SMBJ6.8CA TVS ×3, PPTC 10 Ω/60 V on RS-485 | none beyond firmware | ~$40–50 class |
| **Waveshare Modbus RTU Relay (B/D/4CH)** | 7–36 V (B) / 5 V (base) | 8 relays (4CH: 20 A) | RS-485, (D) 8 opto DI | power isolation, magnetic (ADI) RS-485 isolation, opto relay drive, PPTC + TVS, reverse-polarity | none described | $28.99 (8ch), $33.99 (4CH 20 A), $34.99 (D, 8DI) |
| **Eletechsup multifunction Modbus RTU relay** (nearest match found) | 12 V board | 4 × 10 A relays | 2 AI (4–20 mA / 0–10 V), 2 DI NPN/PNP, RS-485 | TVS "anti-surge" | hardware reset only | low-cost class |
| **Eletechsup R4M9B12 / N4ROC04** | — | — | — | **model numbers not found in any public source reached** (manuals.plus, eletechsup listings) | — | **NOT VERIFIED** |
| Generic CN 24 V DO / Modbus boards (Eletechsup N4DIG08, R4IOI16, 8DI/8DO NPN-PNP) | 12/24 V | open-collector / relay | RS-485 Modbus | TVS, sometimes PPTC | none | $5–20 class |

**What the benchmark shows (architecture level):**
1. Competitors use 1–3 regulator ICs, an opto or Darlington output stage and a bare transceiver. None has a hardware safety latch, independent keep-alive, eFuse, OV crowbar, per-rail supervisors or a 57 V-miswire-rated bus. Their low price comes **from not having these functions**, which SVC must keep.
2. Where competitors spend on protection it is isolation (Waveshare) or PPTC + TVS (KinCony A4S) — the same class of parts as our V-7 candidates.
3. KinCony uses **MAX13487E** (≈ $0.57–0.63 @100, LCSC C18347, > 50 k stock) — a cheap ±15 kV RS-485 with no high-voltage fault rating; it confirms MAX13442E (±80 V) is the right family member to look at for V-7, but at 3–4× the price and with very low stock.
4. Competitor retail prices ($29–35 incl. enclosure **and relays**) sit at or below our PCBA cost. SVC cannot compete on BOM; it competes on the safety architecture and RoomBus integration. Pricing/positioning is a PO decision, not a hardware lever.

Sources are listed at the end of this file.

---

## 2. RD-COST-01 — BOM by functional block (current R8, @100)

Full tables (parts, ICs, passives, connectors, unique and extended parts per block; top-15 cost lines) in `COST_BY_BLOCK.md`. Summary:

| Block (SVC-100) | parts | $ @100 | share | Comment |
|---|---|---|---|---|
| RS-485 / RoomBus + field power | 35 | 4.03 | 17 % | THVD2410 ×2, TPS26600, V-7 still open |
| Connectors (terminals, B2B, USB) | 9 | 4.02 | 17 % | 2×36 B2B pair $1.32 + 144 THT joints |
| Output drivers + rail switches | 59 | 3.62 | 15 % | TPS4H160B $2.60, DMPH6050 ×2 |
| MCU / USB / RTC | 19 | 3.60 | 15 % | ESP32-S3-WROOM-1-N8 $3.10 |
| Safety logic (SFL, keep-alive, seen latches, supervisors) | 59 | 3.11 | 13 % | 26 small ICs |
| 3V3 LDO + clamp + OV latch | 26 | 2.44 | 10 % | TPS7B86 today; **ECO-PWR-1 adds ≈ +$4.6** |
| 5 V buck | 14 | 0.86 | 4 % | |
| I/O expanders, inputs, 24 V input, decoupling, B2B | 107 | 2.03 | 9 % | |
| **Total** | **324** | **23.71** | | 87 unique LCSC, **62 unique non-basic** (proxy) |

SVC-200: 395 parts, $30.44 @100, 66 unique non-basic.

**Assembly and PCB (SVC-100):** ≈ 969 SMT joints and **184 THT joints** (B2B 144 + KEFA 40). At the JLC hand-solder rate the THT joints cost **≈ $3.2 per unit** — more than the whole SMT placement (≈ $1.7). This was under-estimated in A8 ($0.60).

Competitor comparison (counts from published schematics): KC868-A4 ≈ 12 ICs/modules, KC868-A4S ≈ 30; SVC-100 has ≈ 44 ICs/active parts, of which ≈ 26 are the safety logic and supervisors with no competitor equivalent.

---

## 3. RD-COST-02 — single-gate → multi-gate consolidation (with common-cause check)

Inventory (PCB A): 74LVC1G08 ×7, 1G11 ×6, 1G32 ×5, 1G74 ×5, 1G14 ×3, 1G123 ×2, 1G02, 2G14 ×2, 2G08, 74LVC08A, 74LVC32A; supervisors TPS3700 ×2, TPS3808 ×3, TLV803. Total logic ≈ $2.0 per unit.

**Independence rule used:** a package may only hold gates of **one** protection barrier and **one** supply. Barriers: (B1) OV latch on +5V_LATCH, (B2) system fault latch SFL + its CLR/CLK path, (B3) hardware keep-alive KA_EN1/KA_EN2 (two channels), (B4) rail-seen latches per rail A/B, (B5) CPU-presence/GND-sense, (B6) output enable AND/OR network. A single package failure must not defeat two barriers, and both failure directions (output stuck-low and **stuck-high**) are considered — a stuck-high output that sits in two barriers is the dangerous common cause.

| ID | Current | Candidate | Barrier check | Saving @500 | Risk | Verification required |
|---|---|---|---|---|---|---|
| G1 | U34 + U35 (2 × 1G14, FLT_REL → SFL_CLK chain) | 1 × SN74LVC2G14DCKR (C37361, **already in BOM**) | same barrier B2, already in series → no new common cause | ≈ $0.03 + 1 placement | none new | FMEA row update, layout |
| G2 | U16 (SFL_D) + U29 (FR_OK) (2 × 1G08, both gate OUT_FAULT_N) | 1 × SN74LVC2G08DCTR (C352973, already used on SVC-200) | B2 + trip path share OUT_FAULT_N; stuck-high of the package would set SFL_D **and** FR_OK high → masks a driver fault in two places | ≈ $0.03 | **common cause across two paths** | **Reject unless FMEA shows another independent detector** |
| G3 | U27 (KA_BOTH) + U31 (RAIL_OK) | 2G08 | B3 vs B4 | — | crosses barriers | **Reject** |
| G4 | U37/U43, U38/U44, U20/U23/U26, U21/U24, U22/U25 (A/B rail pairs) | dual-gate packages | A vs B channels | — | defeats channel independence | **Reject** |
| G5 | U11 + U14 + U17 (1G11 ×3: PWR_OK, KA_CLR, SFL_CLR_N) | 74LVC11 (triple 3-in AND) | B5/B3/B2 in one die; stuck-high defeats SFL clear and keep-alive clear | ≈ $0.10 | **common cause across three barriers** | **Reject** |
| G6 | U28 (KA delay) + G1 package | 74LVC3G14 | B3 + B2 | — | crosses barriers | **Reject** |

**FMEA delta (new rows only, for G1):** failure modes of the merged 2G14 — VCC loss / GND loss / input open / output stuck-low / stuck-high / latch-up. Effect in all cases is limited to the FLT_REL → SFL_CLK path, which is already a single path today (two series gates fail the same way). Detection: SFL release test at power-up (firmware) and FLT_REL loop-back on TCA9555. Severity and detection unchanged → RPN unchanged. G2–G6 are rejected, so no FMEA rows are needed for them.

**Result:** consolidation is worth **≈ $0.03–0.10 per unit** and only G1 is acceptable. Single-gate logic is not a cost driver (< 9 % of the BOM); keeping one barrier per package is the stronger engineering position.

---

## 4. RD-COST-03 — integrated protection and smart high-side drivers

Requirement kept from the baseline: ≥ 1.0 A inrush per output (contactor coil), current limit 1.33–2.0 A, thermal protection with latch, per-channel diagnostics (current sense), 24 V nominal with miswire margin.

| Candidate | Key data (manufacturer) | vs requirement | Price / availability | Verdict |
|---|---|---|---|---|
| **TPS4H160B-Q1** (current) | 4 ch, version B with CS/FAULT/SEL/SEH; CL resistor | meets | $2.60 @100 (LCSC listing), 8,423 stock | keep |
| **IPS4140HQ** (ST) | 0.6 A nominal, ILIM 0.7/1.0/1.7 A, QFN48L 8 × 6 | ILIM min 0.7 A **< 1.0 A inrush** | DigiKey ≈ $3.14 @500; **not on LCSC/JLC** | **Reject** (rating reduction) |
| **IPS4140HQ-1** (ST) | 1.0 A nominal, ILIM **1.1/1.5/2.6 A**, RDS(on) 0.14 Ω max, 10.5–36 V, abs max 41 V, clamp 41–52 V, **auto-restart** thermal (no latch), status = over-temperature only (**no current sense**), loss-of-GND ≤ 0.5 mA, 300 µF max cap load | inrush OK at min; ILIM max 2.6 A > 2.0 A (connector/F rating to re-check); loses CS diagnostics; auto-restart needs the latch to come from the SFL | element14 ≈ CNY 40 / S$7.7 (1 pc); not on LCSC/JLC → consignment | **Not a saving** (+$0.5–1 and loses diagnostics). Keep as second-source study only |
| TPS25926x eFuse (as cheaper ECO-PWR-1 eFuse) | 4.5–13.8 V, ILIM 2–5 A, fixed OVP clamp 15 V | ILIM far above the 0.93 A needed, OVP 15 V | ≈ $0.21–0.42 | **Reject** for ECO-PWR-1 |
| TPS26625 instead of TPS26624 | same family, auto-retry (512 ms) | auto-retry conflicts with the latched-loss rule (D-05) | $1.50 @500 vs $2.03 | **Reject** (behaviour change) |

**ECO-PWR-1 cost impact** (must be known before approval): LT3086 (LCSC family ≈ $2.6 @500, C670380 stock 26) + TPS26624 ($2.03 @500, C1879891, stock 16–122) + 2 × SP-Cap + SMBJ6.0A-Q + 50 V C7 ≈ **+$4.6 per unit @500** vs today. This single ECO costs more than all other levers save. A cheaper verified equivalent is not yet found; candidates for focused review: another adjustable LDO with ≤ 1 A programmable limit, and another latching 5 V eFuse with adjustable OVP.

---

## 5. RD-COST-04 — single-PCB vs dual-PCB

| Item | Dual PCB (today) | Single PCB (study) |
|---|---|---|
| Area | PCB A 99 × 81.5 + PCB B 99 × 35.7 ≈ 11,600 mm², both sides populated on A | ≈ 10,700 mm² after removing two B2B rows → **99 × ≈ 108 mm** at the same density |
| Fit in DIN 6M | fits today (stacked, 11 mm gap) | **does not fit** the present 6M cavity as laid out (PCB A 99 × 81.5 is today's board; cavity length [VERIFY enclosure drawing]) → needs an 8M housing or a ~25 % density increase |
| B2B pair + 144 THT joints + stack | $1.13 + $2.49 + $0.12 @500 | removed (−$3.7) |
| PCB fabrication | two 4-layer boards | one larger 4-layer board (≈ same area cost, one setup less) |
| Common platform SVC-100 / SVC-200 | shared PCB B (CPU) | two separate single boards or one board with DNP sections |
| RF (E12) | PCB A copper always under the antenna | antenna at its own board edge with nothing below → **better** |
| Test / assembly | two boards, B2B mating test | one board, simpler test |
| Risk | known | enclosure redesign, DIN width change (6M → 8M) is a product decision, thermal (drivers next to ESP32), creepage re-check |

**Intermediate option (keeps the 6M housing): SMT B2B** — replace the THT 2×36 header/socket by SMT 2.54 mm 2×36 parts placed by the pick-and-place: removes ≈ $2.25 of hand soldering, adds ≈ $0.25 part premium [ESTIMATE] → **≈ −$2.0 per unit**. Needs the mating height (11 mm), pull/shear strength and pin-1 mapping checked against manufacturer drawings; ground contact count unchanged.

---

## 6. RD-COST-05 — extended-part fees and cost by quantity

SVC-100 (from `COST_BY_BLOCK.md`, current BOM, ECO-PWR-1 and V-7 **not** included):

| qty | BOM parts | ext. fee | SMT | THT | PCB + stack | **PCBA** | plugs | enclosure | shipping | test | **delivered** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 31.70 | 37.20 | 4.85 | 4.58 | 14.40 | **92.73** | 1.64 | 9.00 | 12.00 | 15.00 | **130.37** |
| 100 | 23.71 | 1.86 | 1.81 | 3.25 | 3.38 | **34.01** | 1.24 | 6.00 | 1.20 | 2.50 | **44.95** |
| 500 | 20.27 | 0.37 | 1.68 | 3.20 | 2.04 | **27.56** | 1.11 | 4.50 | 0.60 | 1.20 | **34.97** |
| 1000 | 18.85 | 0.19 | 1.66 | 3.19 | 1.80 | **25.69** | 1.03 | 3.80 | 0.52 | 0.90 | **31.94** |

SVC-200: PCBA $104.74 / 41.47 / **33.95** / 31.66 (5 / 100 / 500 / 1000).

- **Extended-part fee dominates the 5-unit build:** 62 unique non-basic parts × $3 = **$186 per order** ($37 per unit at 5). 18 of them are resistors/capacitors; most are precision (0.1 %) or 50 V parts that must stay. Moving the ~6 that have a basic equivalent at the same rating saves ≈ $18 per order — relevant for Prototype-5, negligible at 500.
- **Feeder note:** PCB A has passives on B.Cu → two-sided placement; JLC Standard PCBA ($51 two-side setup) may be required instead of Economic — +$43 per order [VERIFY in the JLC quote].
- Enclosure, shipping, test are [ESTIMATE] (no Thai or forwarder quote).

---

## 7. Lever summary — Current / Candidate / Saving / Risk / Verification Required (@500, SVC-100)

| # | Current | Candidate | Saving @500 | Risk | Verification required |
|---|---|---|---|---|---|
| C1 | B2B 2×36 THT pair (144 hand joints) | SMT 2×36 header/socket, same pin map and ground contacts | **≈ −$2.00** | mating height, strength, coplanarity | manufacturer drawings, mating test, reviewer ECO |
| C2 | KEFA headers hand-soldered (40 joints) | pin-in-paste reflow | ≈ −$0.55 | hole fill, terminal pull-out | CM capability, cross-section |
| C3 | USB4105 ($0.45) | HRO TYPE-C-31-M-12 ($0.0975) — **already changed in A14-04 for DRC** | −$0.30 | enclosure opening | drawing vs enclosure |
| C4 | TPS4H160B via LCSC ($2.60 @100) | same MPN via Thai distributor (A8 L3) | −$0.65 (×2 on SVC-200) | consignment handling | quote (PO approval) |
| C5 | 2 × 1G14 (U34/U35) | 1 × 2G14 (G1) | −$0.03 | none new | FMEA row, layout |
| C6 | — | single PCB in 8M housing | −$1.25 beyond C1 (−$3.7 vs today) | product size change, platform split | PO decision, enclosure, thermal |
| C7 | 62 non-basic unique parts | ~6 passives → basic at equal rating | −$0.01 @500 / −$3.6 per unit @5 | none | rating check per part |
| X1 | TPS7B86 path | **ECO-PWR-1** (LT3086 + TPS26624 + SP-Caps) | **+$4.6** | — (safety improvement) | cheaper equivalent search (focused review) |
| X2 | V-7 TBD | MAX13442E or TBU/TISP network | +$1.0 (SVC-200 +$1.5) [ESTIMATE] | V-7 open | vendor answers |
| R1 | TPS4H160B | IPS4140HQ / -1 | none (+$0.5–1) | rating / diagnostics loss | rejected |

**Outcome at 500 units (SVC-100):** today $27.56 → with ECO-PWR-1 and V-7 ≈ **$33.2** → with C1–C5 ≈ **$29.4** → with a single PCB ≈ **$28.2**. SVC-200: $33.95 → ≈ $40.0 → ≈ $35.7 → ≈ $34.4.

**Neither study target is reached** without removing safety functions. The remaining gap (≈ $3–5 for SVC-100) sits in the parts that the rules protect: the safety logic (≈ $3.1), ECO-PWR-1 (≈ $4.6), the RS-485 protection and the eFuse/driver set. Realistic levers beyond this are commercial (volume pricing, Thai distributor, a cheaper verified ECO-PWR-1 equivalent), not circuit removal.

---

## 8. Recommendation

1. Do **not** let any lever touch Prototype-5. Build P5 on the reviewed baseline.
2. For review after P5: C1 (SMT B2B) and C2 (pin-in-paste) — the largest savings with no safety impact; C5 (G1) as a housekeeping ECO.
3. Before approving ECO-PWR-1, run one focused search for a cheaper latching 5 V eFuse with adjustable OVP and a cheaper ≤ 1 A programmable LDO; record the result even if LT3086/TPS26624 stay.
4. Single PCB only if the PO accepts an 8M housing; otherwise drop it.
5. Request quotes (JLC PCBA, Thai distributor, enclosure, forwarder) only after PO approval.

## Sources
- KinCony KC868-A4 schematic: https://www.kincony.com/download/KC868-A4-schematic.pdf
- KinCony KC868-A4S schematic: https://www.kincony.com/download/KC868-A4S-schematic.pdf
- Waveshare Modbus RTU Relay / (B) / (D) / 4CH product pages: https://www.waveshare.com/modbus-rtu-relay.htm, https://www.waveshare.com/modbus-rtu-relay-b.htm, https://www.waveshare.com/product/modules/others/modbus-rtu-relay-d.htm, https://www.waveshare.com/Modbus-RTU-Relay-4CH.htm
- Eletechsup multifunction Modbus relay manual: https://manuals.plus/asin/B0FXVFG6VR ; Eletechsup manual index: https://manuals.plus/category/eletechsup
- ST IPS4140HQ / -1 datasheet DS14694: https://st.com/resource/en/datasheet/ips4140hq.pdf ; DigiKey IPS4140HQ: https://www.digikey.com/en/products/detail/stmicroelectronics/IPS4140HQ/25902832 ; element14 IPS4140HQ-1: https://sg.element14.com/stmicroelectronics/ips4140hq-1/power-load-sw-high-side-qfn-ep/dp/4655143
- TI TPS25926x datasheet: https://www.ti.com/lit/ds/symlink/tps25926.pdf ; TPS2662x datasheet: https://www.ti.com/lit/ds/symlink/tps2662.pdf
- LCSC: TPS26624DRCR C1879891, TPS26625DRCR C2862873, LT3086 family C670393/C670392, MAX13487E C18347, MAX13442E C140859, TYPE-C-31-M-12 C165948
- JLC assembly pricing: https://jlcpcb.com/help/article/pcb-assembly-price ; https://jlcpcb.com/help/article/PCB-Assembly-FAQs
