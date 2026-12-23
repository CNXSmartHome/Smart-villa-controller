# R8 A15-02 — Variant FMEA, unpowered / miswire analysis and safety truth-table comparison (item 7)

Scope: SVC-100 Lite vs SVC-100 Standard (and SVC-200 where a variant mechanism is shared). Analysis only — no physical test or fault injection is authorized. A pass here is desk/CAD evidence, not an independent safety approval. Needed **before schematic freeze**.

## 1. Safety truth-table comparison (connectivity)
`gen/a15_safety_compare.py` → `A15_SAFETY_NET_COMPARE.md`:
- 47 core safety parts (SAFETY_REQUIRED, frozen in `test_bom_integrity.py`, minus the RB/FA/AUX2 interface groups), 116 nets touching them.
- **Signal nets with different fitted connections Lite vs Standard: 0.** Supply/return nets differ only by pins of declared Lite-DNP parts (+3V3 −1, 24V_RAIL −4, GND −18) and the MODEL_ID1 strap (+R116); undeclared supply changes: 0.
- **[A16 item 4, corrected]** Conclusion limited to connectivity: the SFL, keep-alive, seen-latch, supervisor, OVP/crowbar, inhibit, CPU_PRESENT and GND-sense nets have the same fitted connections on Lite as on Standard in the A13/A14 netlists. This is not a proof that the hardware truth table is identical: electrical effects (supply loading, sequencing, timing, thermal), the native KiCad 10 export, PCB effects and the bench truth table are outside this proof (scope list in `A15_SAFETY_NET_COMPARE.md`).
- Still required: run the existing bench truth-table procedure (DFT plan) on **one Lite unit** at EVT-Lite, after the review gate. Desk evidence does not replace it.

## 2. Variant FMEA
Severity S (1–10), occurrence O, detection D; RPN = S×O×D. "Existing" = control already in R8.

| ID | Item / function | Failure mode | Effect | S | Cause | O | Control | D | RPN | Action |
|---|---|---|---|---|---|---|---|---|---|---|
| VF-1 | Variant assembly | Lite manifest applied to a Standard work order | Standard unit ships without RS-485 | 5 | wrong BOM/CPL file at the assembler | 3 | separate BOM/CPL file names per variant; T-VAR-1 MODEL_ID = work order; FW-VAR-03 | 2 | 30 | T-VAR-1 mandatory |
| VF-2 | Variant assembly | Standard manifest on a Lite order | unit has RS-485 parts but Lite strap → FW leaves bus off | 3 | same | 3 | T-VAR-1 | 2 | 18 | — |
| VF-3 | Safety-critical part | a core safety part dropped from a variant | loss of a trip / inhibit path | 10 | manifest edit error | 2 | test V1 (frozen SAFETY_REQUIRED), V2 must-fit list, safety net compare (0 diff) | 1 | 20 | keep tests in CI for every manifest change |
| VF-4 | Interface protection | TVS / eFuse / series element DNP while terminal FIT | unprotected bus terminal (57 V miswire not survived) | 9 | partial variant edit | 2 | test V3 (group all-or-nothing, no protection DNP with terminal FIT) | 1 | 18 | — |
| VF-5 | RB_RX / FA_RX | RX floating on Lite | noise start bits, extra current, spurious UART IRQ if firmware starts UART | 3 | transceiver absent | 9 | **R30/R31 100k (ECO-VAR-1)** + FW-VAR-02 | 1 | 27 | accept ECO-VAR-1 |
| VF-6 | RB_TX / FA_TX | ESP32 TX pin with no load | none (pin stub); input buffer floating only if the pin is left as input | 2 | transceiver absent | 9 | FW-VAR-02: UART not started, GPIO output LOW; same as FB_TX on SVC-100 today | 2 | 36 | FW |
| VF-7 | RB_DE / FA_DE | DE line | none | 1 | — | — | R10/R11 FIT on all variants | 1 | — | — |
| VF-8 | RB_PWR_FLT | **[A16 correction, IR-A15-01]** without R140 the U47 internal pull-up still reads HIGH; R140 kept FIT per reviewer | weak definition only | 3 | DNP of R140 | 1 | **R140 FIT on all variants** (test V2) | 1 | 3 | — |
| VF-9 | MODEL_ID | strap open / doubled / stuck — **[A16 correction, IR-A15-01]** re-rated in `../a16/R8_A16_02_MODEL_ID_FMEA.md` (internal pull-up) | wrong model or INVALID | 5 | assembly / solder | 3 | 3-read rule, 11 = INVALID, FW-VAR-03 NVS cross-check, T-VAR-1 | 2 | 30 | — |
| VF-10 | MODEL_ID → safety | wrong code enables an output | — | — | — | — | MODEL_ID feeds U47 only; hardware safety independent (netlist) | — | — | none needed |
| VF-11 | J1.3 (AUX2) on Lite | installer wires a device to J1.3 expecting 24 V | field device not powered (no hazard) | 3 | documentation / old habit | 3 | AUX2 rear opening closed, label "not available" | 2 | 18 | label + manual |
| VF-12 | J1.3 on Lite | external 24 V applied to J1.3 | pad isolated (D32/F5 absent) → no path into 24V_RAIL; on Standard D32 blocks back-feed | 2 | miswire | 2 | no source / no sink on the net | 1 | 4 | — |
| VF-13 | J1.4 | treated as NC and used as a spare | J1.4 is 0V: a field wire landed there is grounded | 4 | wrong label | 2 | item 5: J1.4 documented as GND on all variants | 2 | 16 | label text review |
| VF-14 | J5/J6 openings | blank insert missing, plug forced into empty PCB area | no electrical contact (no header); mechanical damage to housing only | 2 | insert lost | 2 | insert part of the housing print, visual check at final test | 2 | 8 | — |
| VF-15 | B2B stubs RB_A/B, FA_A/B | copper stubs with no termination | ESD/EFT pickup into an unconnected stub; no device input on the stub on PCB B (U4/U5 absent) | 2 | Lite topology | 2 | stubs end at B2B pins + TP31/32; no external terminal → no injection path | 3 | 12 | DFT: confirm no fitted part on stubs (test V8 already shows) |
| VF-16 | 24V_RB / RB_UVLO / RB_SHDN | test points left on unpowered nets | ICT sees open nets on Lite | 2 | variant | 9 | ICT program per variant | 1 | 18 | DFT per-variant ICT list |
| VF-17 | Firmware variant gating | Lite firmware accepts BUILDING_SLAVE role / Modbus config | config succeeds on a unit with no RS-485, user believes LAN Kit works | 4 | config tool | 3 | FW-VAR-02 + FW-MB-04 refuse; commissioning shows model | 2 | 24 | FW |
| VF-18 | LAN Kit on Lite | customer orders LAN Kit with Lite | no bus to connect | 3 | sales | 3 | price list: LAN Kit requires Standard; FW-MB-04 | 2 | 18 | sales sheet |

No item above has S ≥ 9 without a control rated D = 1, and no Lite-specific mode reaches an unsafe output state.

## 3. Unpowered analysis (Lite)
| Net (Lite) | Fitted nodes left | State | Assessment |
|---|---|---|---|
| 24V_RB | TP34 | unpowered, no source | OK (eFuse and terminal absent) |
| RB_UVLO, RB_SHDN | TP36, TP35 | no node | OK |
| 24V_FIELD | J1.3 | isolated pad | OK, J1.3 = NC |
| RB_A/B, FA_A/B (both boards) | B2B pins (+TP31/32) | no driver, no load | OK (VF-15) |
| RB_RX, FA_RX | U1 + R30/R31 | HIGH | OK with ECO-VAR-1 |
| RB_TX, FA_TX | U1 only | firmware LOW | OK with FW-VAR-02 |
| RB_DE, FA_DE | U1 + R10/R11 | LOW | OK |
| RB_PWR_FLT | U47 + R140 + TP33 | HIGH | OK |
| MODEL_ID1 | U47 + R116 | LOW | OK (code 00) |
Every other net touching a core safety part is unchanged (§1). Full list: `A15_SAFETY_NET_COMPARE.md`.

## 4. Miswire analysis (Lite vs Standard)
The R8 57 V miswire requirement applies to every **terminal that exists** on a variant; it is not reduced.
| Terminal | Standard | Lite |
|---|---|---|
| J1 24V_IN / 0V | 57 V miswire per A9–A14 (OVP, clamp, crowbar) | **same circuit, unchanged** |
| J1.3 AUX2 | D32 blocks back-feed, F5 PTC limits | pad isolated, no source/sink (VF-12) |
| J1.4 | 0V | 0V (unchanged) |
| J5 RoomBus | V-7 / TVS / eFuse | terminal absent, opening closed → no miswire path |
| J6 Field A | V-7 series element (OPEN) + TVS | terminal absent, opening closed → no miswire path |
| J2/J3/J4 outputs, DI, pulse, IR | unchanged | unchanged (same parts, same nets) |
The open V-7 item (A14-03) therefore blocks Standard, not Lite; Lite still needs the reviewer to accept §1–§3 before schematic freeze.

## 5. Open
- Bench truth table on one Lite unit after the gate (DFT).
- Per-variant ICT program (VF-16) and T-VAR-1 in the DFT plan.
