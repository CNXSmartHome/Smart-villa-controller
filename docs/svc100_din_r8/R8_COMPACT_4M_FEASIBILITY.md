# SVC-100 R8 — Compact DIN 4 Module Feasibility Study

| | |
|---|---|
| Request | PO decision "SVC-100 R8 — Compact DIN 4 Module Design Study" (2026-12-21) |
| Branch | `hardware/svc100-din-r8-compact4m-study` (from `a77da32`; study only) |
| Electrical baseline | R8-SCH-C6-A3 `5734e52` **plus all A3 ECO proposals ECO-1…ECO-9** (counted as present, because the PO requires the A3 safety requirements to be kept) |
| Not changed | canonical schematic, schematic freeze, PCB fabrication, power-on, 230 VAC — all still NO-GO / not requested |
| Evidence | `compact4m/partition.py`, `compact4m/mockup_6m.py` (+ `mockup_6m.stl`, `mockup_6m_iso.png`, `placement6_PWR.png`, `placement6_CPU.png`), `compact4m/thermal_cost_family.py` (+ `_out.txt`), `compact4m/mockup.py` (+ `mockup_4m.stl`, `mockup_4m_boxes.json`, `mockup_4m_viewer.html`, `mockup_4m_iso.png`, `placement_PWR.png`, `placement_CPU.png`), `compact4m/thermal_cost.py` (+ `_out.txt`), `calc/placement_a3_out.txt` |

Words used: **FITS** = meets the number with margin; **TIGHT** = meets it with < 15 % margin or only under a stated condition; **NO** = does not meet it. All area and cost figures are estimates from the BOM and nominal courtyards, not from a layout.

## 0. Answer first

**DIN 4M is feasible only as Option C (two stacked 4-layer boards, bottom-side passives on the power board), and only if the PO accepts one installation change: RoomBus and field-bus daisy-chaining through twin-wire ferrules instead of separate terminal pairs.** Without that change the Core needs 37 terminal positions at 3.81 mm and a 4M housing offers 32 per single terminal level; no rating is reduced either way. Even with it, the board space is at the limit (power board ≈ 75–90 % routable utilisation), there are 3 spare terminals, the internal temperature rise is about twice that of 8M, and the Expansion link has no clean exit. **Recommendation: keep 4M as a layout trial target (one placement trial on the real housing STEP), and set 6M as the baseline**, which fits single-board with all terminal pairs kept.

---

## 1. Option A / B / C

Requirement (from `partition.py`, Core + ECO-1…9, terminals excluded): Power/Output/Safety (PWR) parts ≈ 256 incl. ECO adders, routable area **≈ 5 640 mm² single-side**; CPU/Comms/HMI parts ≈ 31, **≈ 2 800 mm²**. Total ≈ 8 440 mm² + terminal strips. Housing PCB envelope (Phoenix BC 71,6): **81.54 × 67 mm = 5 463 mm² per board**, 9 PCB holders (stackable).

| | Option A: one PCB, SMT both sides | Option B: two PCBs, SMT top only | **Option C: two PCBs, bottom SMT where needed** |
|---|---|---|---|
| Board(s) | 81.5 × 67 | A 81.5 × 67 + B 67 × 64 | A 81.5 × 67 + B 67 × 64 |
| Area available after terminal strips (2 × 67 × 7.25) and B2B (33 × 6) | ≈ 4 490 top + bottom | A ≈ 4 290, B ≈ 4 290 | same as B |
| PWR need | all 8 440 on one board: top ≈ 4 490 needed for bulky parts alone + bottom for everything else | A: 5 640 − 300 (transceivers moved to B) = 5 340 → **124 %** | A top ≈ 3 480–3 850 (60–80 % of small passives on bottom) → **81–90 %** |
| CPU need | — | B: 2 800 + 300 = 3 100 → 72 % | B: 72 % |
| Terminals | one level per end, same board: **NO** (see §5) | on A (both ends) | on A (both ends) |
| Verdict | **NO** — bottom side can't take bulky parts (THT terminal pins, SMA/SMB, HTSSOP with thermal vias) | **NO** — power board over 100 % | **TIGHT** — feasible on paper; needs a placement trial |

Partition used for B/C (`partition.py`, `placement_*.png`):
- **PCB A (bottom) Power / Output / Safety:** all field terminals, input fuse/TVS/reverse polarity, bulk, buck, UV/OV supervisors, ECO-5 OV inhibit, ECO-4 SHDN driver, SFL + keep-alive + AND gating (ECO-1), rail switch (ECO-7), TPS4H160 + freewheel + readbacks, TPS26600 RoomBus feed, bus TVS/PTC/termination/bias (ECO-9), TCA9555 (so every field I/O line stays local; only I²C crosses).
- **PCB B (top) CPU / Communication / HMI:** ESP32-S3 module + RF keep-out, USB-C service + ESD, buttons, LEDs, RTC + crystal, 3 × THVD2410 transceivers (bus A/B lines cross the B2B after the A-side protection), J_EXP.
- This split keeps **every safety function on A**, so A reaches the safe state alone when B is missing (§7).

## 2. Real housings that can be bought

| Housing | Outside W × H × D | PCB data | Terminals | 3D / drawing | Fit for 4M study |
|---|---|---|---|---|---|
| **Phoenix Contact BC 71,6** (DIN 43880, building automation) | 71.6 × 89.7 × 60.7 mm (with cover) | PCB 81.54 × 67 mm, 9 PCB holders (latching), PCB 1.4–1.8 mm | upper parts: 32 positions at 3.5 mm or 24 at 5 mm, one connection level per side | drawings/3D on phoenixcontact.com (per part no.) | **Primary reference used in this study** |
| **CamdenBoss CNMB/4** (kit, PC UL94-V0) | 71 × 90 × 58 mm | horizontal PCB A 86.5 × 68, B 57 × 67, C 42 × 67; up to 3 horizontal PCBs | per end: 16 poles at 3.5/3.81 mm or 12 at 5/5.08 mm | datasheet; STEP on camdenboss.com | Alternative; A slot 7 % larger, B slot smaller (57 mm) |
| **Italtronic Modulbox XTS / Compact 4M** | 72 wide × 90 | base PCB ≈ 68 × 87 (drawing M-05175-00; extraction ambiguous); Spacer 4M adds 6+6 horizontal PCB rails | terminal covers 4 / 4+3 poles | 3D after registration | Alternative; numbers to confirm from the drawing |
| Phoenix ME-IO 75,2 | 75.2 × 120.6 × 82.9 | 31 200 mm² total | 3.45 / 5 mm | yes | **Not suitable**: not DIN 43880 (too tall for a consumer unit), wider than 4M |

STEP files were **not downloaded** (vendor sites need a login/registration). Before any layout, the exact holder heights, ribs and terminal-opening positions must come from the chosen housing's STEP — the mock-up uses the published envelope only.

## 3. 3D mechanical mock-up

`compact4m/mockup.py` generates a box model (not a CAD model): `mockup_4m.stl` (import into any CAD/KiCad 3D viewer), `mockup_4m_viewer.html` (interactive, rotate / explode / hover names), `mockup_4m_iso.png`. Stack: PCB A at Z = 8 mm, PCB B at Z = 30 mm (two of the nine holders, [ASSUMPTION]). Checks from the model:
- Tallest A part (bulk capacitor 10 × 10 × 10.5) reaches Z 20.1 → **8.9 mm** gap to B (B bottom parts ≤ 1 mm).
- Pluggable 3.81 mm plugs are inserted along Z (vertical headers) and reach Z 28.8 → B had to be **shortened to 64 mm** so it ends 1 mm before the terminal zone. Wire entry is toward the housing end openings.
- Tallest B part (J_EXP header 8.5 mm) reaches Z 40.1 → **3.9 mm** below the DIN 43880 shoulder (44 mm); the 45 mm front window allows more height in its zone (USB-C, light pipes).

## 4. Preliminary placement
See `placement_PWR.png`, `placement_CPU.png`. Rules applied: power entry and protection at one end (+Y, next to J1); buck hot loop compact and on the opposite side from the antenna; safety logic grouped next to the rail switch and TPS4H160 (short gate nets); TPS4H160 on the A centre-line with thermal vias to L2/L3; bus protection directly behind its terminals; B2B 2 × 13 socket on the A centre; ESP32 module on B with its antenna at the +Y edge and a copper-free keep-out **on both boards** below it (the lower board's copper detunes the antenna if it is closer than ≈ 15 mm [VERIFY Espressif hardware design guidelines]).

## 5. Connectors and wiring access

Need (Core): J1 power 4P, J6/J7 RoomBus 4P + 4P daisy, J8/J9 field bus 4P + 4P daisy, J10 AUX 2P, J2 outputs 6P, J4 inputs 6P, J5 water pulse 3P = **37 positions** (+ USB-C on the front, J_EXP internal).

| Pitch | Positions per end, 4M | Both ends | Rating of the chosen family | Result |
|---|---|---|---|---|
| 5.08 mm (as A3) | 12 | 24 | 15 A / 300 V (KF2EDGR), 16 A (DB128V) | **NO** (37 needed) |
| 3.81 mm, one level | 16 | 32 | 8 A / 300 V UL, 7 A / 160 V IEC (WJ15EDGRC, Kangnex drawing) | **NO** (37) |
| 3.81 mm + twin-ferrule daisy on RoomBus and field bus (J7, J9 removed) | 16 | 32 | same | **29 / 32 — FITS** (top: J1 4 + J6 4 + J8 4 + J10 2 = 14; bottom: J2 6 + J4 6 + J5 3 = 15) |
| 3.5 / 2.5 mm | 16–22 | — | ≤ 4 A, 0.14–0.5 mm² wire | rejected: wire range below field practice |

Rating check at 3.81 mm: J1 carries up to the 4.5 A fuse current **plus the loop-through current to the next device** if loop-through were done in one clamp → that would exceed 8 A, so **J1 keeps 4 separate positions** (loop-through on PCB copper, as in A3). RoomBus loop current ≤ 1.26 A (eFuse limit) and bus signals are far below 7 A → twin ferrules are electrically acceptable there. Coil outputs ≤ 2 A per terminal. SELV 24 V, so 160 V IEC is ample. **Wire range drops from 2.5 mm² (5.08) to 1.5 mm² (3.81)**; twin ferrules typically 2 × 0.5 mm² [VERIFY the selected terminal accepts TWIN ferrules]. This is a change of installation practice, not of rating — **PO decision**.

Access / bend radius: wires leave at both ends of the 90 mm height into the consumer-unit wiring channel, as for every DIN 43880 device; plugs are removed from the front. No wiring passes over the front window. Standoff / tolerance: PCB holder latching per housing; ± 0.3 mm housing tolerance class (Italtronic drawing) to be applied to the terminal-opening alignment.

Expansion link: J_EXP (2 × 9) has no exit in a closed 4M housing. Options: (a) side knock-out + 20 cm ribbon to the neighbouring Expansion module, (b) Phoenix BC "HBUS" DIN-rail bus connector (8/16 positions) if both modules use BC housings — J_EXP would need to shrink from 18 to 16 pins (GND 6 → 3), (c) front-window connector. **OPEN.**

## 6. Thermal (lumped model, `thermal_cost.py`)
Dissipation at full rated load ≈ **2.9 W** (Q2 0.61, ESP32 0.49, Q1 0.46, TPS26600 0.36, F1 0.32, TPS4H160 0.26 …); typical ≈ 1 W. With h ≈ 7 W/m²K [ESTIMATE] and the side faces blocked by neighbouring contactors:

| | Effective area | Internal rise full / typical | Inside at 45 °C consumer-unit air |
|---|---|---|---|
| **4M** | 214 cm² | **19 K** / 7 K | **64 °C** |
| 6M | 322 cm² | 13 K / 4 K | 58 °C |
| 8M | 425 cm² | 10 K / 3 K | 55 °C |

ESP32-S3-WROOM-1 is rated to 85 °C ambient — 4M keeps ≈ 21 K margin at full load. Stacking traps heat between A and B (Q1/Q2/TPS26600 are on A under B): place the hot parts at the A ends, not under B, and use the A ground planes as spreaders. The 105 °C bulk electrolytic loses life by ×2 per 10 K: at 64 °C ≈ 2 000 h × 2^4.1 ≈ 34 000 h (≈ 4 years) — **a 125 °C / long-life or polymer part is needed in any size**, more so in 4M. Contactor coils next to the module add heat that this model does not include → bench thermal test B-11 in a closed consumer unit with neighbouring contactors energised.

## 7. Board-to-board interface and preliminary FMEA

B2B: 2.54 mm 2 × 13 header/socket, stacking ≈ 20 mm [part to select]. Pin plan principles: GND pins at both ends and in the middle; every safety input of A placed next to a GND pin; two **CPU_PRESENT_N** pins (one at each end, shortest/last-mate if available) shorted to GND on B.

| # | Signal | Dir | Default on A when B is absent | 
|---|---|---|---|
| 1–2, 12–13, 25–26 | GND ×6 | — | — |
| 3–4 | +3V3 ×2 (buck on A) | A→B | — |
| 5 | CPU_PRESENT_N (end 1) | B→A | 10 k pull-up on A → "absent" |
| 6 | KA_ARM | B→A | 100 k pull-down → no edges |
| 7 | KA_KILL_N | B→A | 100 k pull-down → killed |
| 8 | FLT_REL | B→A | 100 k pull-down → no release edge (ECO-1) |
| 9 | OUT_FAULT_N | A→B | — |
| 10–11 | I2C_SDA, I2C_SCL | ↔ | pull-ups on A |
| 14 | IOX_INT_N | A→B | — |
| 15 | V24_SENSE (analog) | A→B | series 10 k on A (limits backfeed into unpowered B) |
| 16–19 | RB_A, RB_B, FA_A, FA_B (after A-side protection) | ↔ | — |
| 20 | RB_PWR_FLT | A→B | — |
| 21–22 | KA_PULSE1, KA_PULSE2 (to J_EXP on B) | A→B | — |
| 23 | spare | | |
| 24 | CPU_PRESENT_N (end 2) | B→A | 10 k pull-up on A |

New hardware on A for the stack (counted in the area): **KA_CLR gets a 4th input `CPU_PRESENT` (both present pins must read LOW)** — 74LVC1G11 → 4-input AND (e.g. 74LVC21 half, or 2 gates). This is a change to the safety logic and therefore part of the focused review if 4M/stacking is chosen.

| Failure | Effect | Safe state reached by | Residual |
|---|---|---|---|
| Connector unplugged / B missing | all B→A lines float | pull-downs on A + CPU_PRESENT high → KA_CLR low → outputs OFF in < 1 µs; SFL stays tripped (ECO-1 needs an edge) | none |
| Partly inserted (one end) | some pins open | CPU_PRESENT at both ends → KA_CLR low | if both present pins make contact but a middle pin is open: each safety line defaults OFF individually |
| Pin open (single) | KA_ARM / KILL / FLT_REL open | pull-downs → OFF / killed / no release | none |
| Pin short to GND | any B→A safety line LOW | OFF | none (fail-safe direction) |
| Pin short to +3V3 | KA_ARM static HIGH → no edges → OFF after t_W; KA_KILL_N HIGH → still needs KA_ARM edges; FLT_REL HIGH → no edge (ECO-1) | keep-alive expiry ≤ 24 ms | short KA_ARM↔KA_KILL_N is covered by KA_ARM losing edges |
| Ground loss (B2B GND pins) | B floats; B signals referenced to a shifted GND | CPU_PRESENT pins are GND pins of B → read HIGH on A → OFF | none if CPU_PRESENT is its own pin pair |
| Partial power-up (B without +3V3) | ESP32 back-powered through A pull-ups / V24_SENSE | no coherent KA_ARM edges; series 10 k on V24_SENSE; FW boot requires FW-REL-1 | B unpowered but GND present is safe |
| Backfeed B→A | B powered from USB-C while A unpowered | A logic unpowered → outputs OFF; USB VBUS must not feed +3V3 of A (A3 design: VBUS only to the USB detect) [VERIFY] | — |
| Command stuck HIGH (OUTx_CMD, KA_EN) | AND path or rail path stays enabled | the other path + KA_CLR; FW-KA-3 readback | double fault |
| Watchdog / KA_ARM lost | no edges | monostables expire ≤ 24 ms | none |

## 8. BOM / manufacturing / assembly cost per board at 100 units [ESTIMATE]
Parts = A2 BOM $17.01 + ECO-1…9 adders ≈ $0.9; enclosure now included (earlier COST-1 excluded it).

| | PCB | SMT | B2B | Terminals | Enclosure | Assembly labour | Parts | **Total** |
|---|---|---|---|---|---|---|---|---|
| **4M Option C** | 3.10 (2 × 4-layer) | 1.85 (incl. bottom side) | 0.55 | 1.60 | 4.0 | 0.8 | 17.91 | **≈ 29.8** |
| 4M Option B | 3.10 | 1.50 | 0.55 | 1.60 | 4.0 | 0.8 | 17.91 | ≈ 29.5 (not feasible, §1) |
| **6M** single PCB (two-board variant ≈ +$1.6) | 1.90 | 1.20 | — | 1.40 | 5.0 | 0.4 | 17.91 | **≈ 27.8** |
| 8M single PCB | 2.20 | 1.20 | — | 1.40 | 6.0 | 0.4 | 17.91 | ≈ 29.1 |

At the 5-unit EVT: a second PCB design (stencil + setup ≈ $25) and a bottom-side SMT setup (≈ $15) add ≈ **$8 per unit** for 4M. 4M is not cheaper: the smaller enclosure is offset by two PCBs, the B2B pair, double-side assembly and stack labour.

## 9. Limits and risks (4M)
1. Terminal count: 29/32 with twin-ferrule daisy-chaining, 3 spare; any added field I/O forces 6M. Twin ferrules change installer practice (PO).
2. Power board utilisation 81–90 % (Option C) — a placement trial may fail; ECO-9 parts (2512 terminators, PTCs) and the CPU_PRESENT logic are included, but nothing else can be added.
3. Thermal: +19 K at full load, hot parts sit under B; electrolytic life needs a 125 °C/polymer part.
4. RF: ESP32 antenna above a populated power board inside a plastic module in a (possibly metal) consumer unit — range test B-12 needed; Wi-Fi is optional in R8 (Building Bus works without it).
5. Expansion link exit unresolved (side ribbon, HBUS, or front).
6. Two boards = two DFM/ICT fixtures, B2B mating tolerance (± 0.3 mm housing class), stack assembly step and a new failure class (§7).
7. Safety logic change: CPU_PRESENT input to KA_CLR (needs focused review).
8. Housing STEP not yet imported — holder heights and opening positions are assumptions.

## 10. Recommendation and evidence

| Criterion | 4M (Option C) | 6M | 8M |
|---|---|---|---|
| Terminal positions at 3.81 / 5.08 mm | 29/32 only with twin-ferrule daisy (TIGHT) | ≈ 48 at 3.81 (all 37 separate) or 36 at 5.08 (one 4P block moved to 3.81) (FITS) | FITS |
| PCB routable utilisation (same method as §1) | A 81–90 %, B 72 % (TIGHT) | one 81.5 × 103 board: ≈ 87 % with bottom passives (TIGHT); two stacked boards single-side: ≈ 61 % (FITS) | one 136 × 80 board single-side ≈ 89 % by the A3 method (TIGHT–FITS) |
| Board count | 2 + B2B | 1 (tight) or 2 (comfortable) | 1 |
| Internal rise full load | 19 K | 13 K | 10 K |
| Cost @100 | ≈ $29.8 | ≈ $27.8 | ≈ $29.1 |
| Safety | needs CPU_PRESENT logic (new review item) | no new safety logic | none |

Note on 6M: with one board it is as tight as 4M on area but has no terminal or B2B problem; with two boards it has comfortable margin. **Recommendation:** 4M is **not proven**, and is feasible on paper only with the twin-ferrule change and a successful placement trial. Proposed next step, in order: (1) PO decides on twin-ferrule daisy-chaining; (2) import the Phoenix BC 71,6 (or CNMB/4) STEP; (3) one concept placement of PCB A in KiCad on this branch with real footprints (ECO-10 footprints) to measure utilisation; (4) if A > 85 % or terminals do not line up with the housing openings → **select 6M as the R8 baseline**. Until then, **6M is the recommended fallback and the cheaper option at 100 units**.

Sources for enclosure data are listed in the study reply; all housing figures must be re-checked against the vendor drawing/STEP of the exact part number before layout.


---

## 11. Family option requested by the PO (2026-12-21): SVC-100 system = 8M, SVC-200 system = 12M

PO target (contactors are 1 module each):
- **SVC-100 system = 8M:** controller **4M** (4 outputs) + 4 contactors × 1M.
- **SVC-200 system = 12M:** controller **6M** with **6 outputs** (changed from 8) + 6 contactors × 1M.

The 8 → 6 output change for SVC-200 is a product-specification change (PO decision) and must be recorded for the reviewer.

### 11.1 SVC-200 in 6M — Core + 2-channel Expansion in one housing
Housing reference: Phoenix BC 107,6 — width 107.6, height 89.7, depth 60.7 mm, PCB 81.54 × 107.3 mm, 48 positions at 3.5 mm / 40 at 5 mm, one connection level per side. CamdenBoss CNMB/6 is the alternative (box 104.5 mm).

| Item | Result |
|---|---|
| Partition | PCB A (bottom): Core power/output/safety **plus** Expansion power/output (2 ch), all terminals, TCA9555 + TCA6416A. PCB B (top): ESP32-S3, USB-C, RTC, HMI, 3 × THVD2410, IR/curtain I/O. Expansion is inside the same housing → **J_EXP becomes the B2B (2 × 17)**; the J_EXP exit problem of the separate-module design disappears. |
| Output driver for channels 5–6 | **TPS4H160B with 2 of 4 channels used** (C471053, 8 423 pcs) recommended over TPS2H160B (C2680441, only 68 pcs at JLC): same footprint, same firmware, same fault behaviour as Core; unused INx tied low, unused OUT open. |
| Power input | one shared 24 V input (J1) — the Expansion's own J_PWR_EXP, reverse-polarity MOSFET, fuse and bulk are removed. ECO-6 (local UV + explicit re-arm) is still recommended if the Expansion rail keeps its own fuse; if there is a single fuse for both, ECO-6 can be simplified — **reviewer decision**. |
| Board A area (Option C) | need 5 280–5 650 mm² vs 6 934 available → **76–81 % — TIGHT** (`thermal_cost_family_out.txt`) |
| Board B area | 3 700 vs 6 608 → 56 % — FITS |
| Terminals | top: J1 4 + J6 4 (twin) + J8 4 (twin) + J10 2 + X4 field B 4 (twin) + X6 AUX3 2 = 20; bottom: J2 6 + J4 6 + J5 3 + X3 OUT5-6 4 + X7 IR 4 = 23; **43 positions**. Fits at 3.5 mm (48) with 5 spare; at 3.81 mm ≈ 44 positions → 1 spare (TIGHT). Twin-ferrule daisy-chaining still needed. |
| Thermal | ≈ 3.3 W full load → **+15 K** (6M) |
| 24 V input current, one fuse | 6 × 0.5 A hold → 4.8 A (**over** the 4.5 A F1); 6 × 0.1 A hold → 2.4 A (OK). **Depends on CHINT coil data** (request sent 2026-12-21). |
| Cost @100 [ESTIMATE] | ≈ **$38.9** (parts $24.4, 2 × 6M PCB $3.8, SMT $2.25, B2B $0.65, terminals $2.0, enclosure $5.0, labour $0.8) |

### 11.2 Family comparison
| | SVC-100 system | SVC-200 system |
|---|---|---|
| Controller housing | 4M (BC 71,6 at 3.5 mm or CNMB/4 at 3.81 mm) | 6M (BC 107,6 or CNMB/6) |
| Total width with contactors | **8M** | **12M** (one 12-way row) |
| Outputs | 4 (TPS4H160) | 6 (TPS4H160 + TPS4H160 with 2 ch used) |
| PCB A utilisation (Option C) | 81–90 % | 76–81 % |
| Terminal positions | 29 of 32 (3.81, CNMB/4) — or 29 of 32 at 3.5 (BC 71,6) | 43 of 48 at 3.5 mm |
| Internal rise | +19 K | +15 K |
| Cost @100 [ESTIMATE] | ≈ $29.8 | ≈ $38.9 |
| Shared design | same Core circuit; the 6M board A is a superset of the 4M board A (re-layout needed, schematic blocks reused) | |

Notes on the 4M housing at 3.81 mm: Phoenix BC 71,6 is specified for 32 positions at **3.5 mm**; at 3.81 mm it holds ≈ 29 → 0 spare. CamdenBoss CNMB/4 states 16 positions per end at 3.5 **or 3.81 mm**. Recommendation: CNMB/4 if 3.81 mm (1.5 mm², 8 A) terminals are kept; BC 71,6 only with 3.5 mm terminals after a rating check.

### 11.3 Installation notes for 8M / 12M exact-fit rows
- No module left for a heat spacer: mount the controller at the **end of the row** so only one side touches a contactor.
- 1M contactors side by side may need current derating — asked in the CHINT request (item 6).
- Loads above the 1M contactor rating (typically ~20–25 A per pole [VERIFY CHINT data]) need a 2M contactor → the row exceeds the 8M / 12M target.

### 11.4 Updated recommendation
1. Adopt the **family split 4M (SVC-100) / 6M (SVC-200, 6 outputs)** as the study target; record the 8 → 6 output change as a PO decision.
2. Both need **Option C** (two 4-layer boards, bottom-side passives on board A) and **twin-ferrule daisy-chaining** on RoomBus and field buses (PO decision on installation practice).
3. Do the placement trial on the **6M SVC-200 board A first** (it contains the 4M board A content plus the Expansion), then derive the 4M SVC-100 board A. If the 4M board A exceeds 85 % in the trial → SVC-100 also in 6M (system 10M).
4. Safety changes still needed and listed for focused review: CPU_PRESENT input to KA_CLR (stacked boards), ECO-1…ECO-9, ECO-6 scope with a single 24 V input.
5. Fuse F1 and input current for SVC-200 wait for the CHINT coil data.
