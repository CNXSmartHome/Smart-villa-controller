# R8 A16-02 — MODEL_ID and expander-input FMEA with the TCA9555 internal pull-up (A16 items 1, 2)

Supersedes the MODEL_ID fault table in `a15/R8_A15_01_ECO_VAR1.md` §4 and FMEA VF-8/VF-9 in `a15/R8_A15_02_VARIANT_FMEA.md`.
Corrected map: U47 at **0x21**, MODEL_ID0 = **P03**, MODEL_ID1 = **P04** (`A16_IOX_MAP_CHECK.md`, IR-A15-01).

## 1. Device fact that changes the analysis
- TI: the TCA9555 is identical to the TCA9535 except for an **internal I/O pull-up** that holds an undriven input HIGH (SCPS200E §5). A15 assumed "no internal pull" — wrong.
- TI does **not specify** the pull-up resistance: there is no row in the electrical characteristics; the only number is a "100 kΩ" label in the P-port schematic figure. Thresholds: V_IH ≥ 0.7 × VCC, V_IL ≤ 0.3 × VCC (0.99 V at 3.3 V).
- Consequence 1: an **open** input reads **1**, stably (not random).
- Consequence 2: every external pull-down / divider that must read LOW fights the internal pull-up. With R_int unspecified, the LOW margin is not proven:

| Input type (R8) | Lower resistor | Reads LOW (≤ 0.3 VCC) only if R_int > | Inputs |
|---|---|---|---|
| MODEL_ID strap pull-down | 10 kΩ | **23.3 kΩ** | MODEL_ID0 (R113), MODEL_ID1 (R116) |
| DI / keycard 10k/10k divider, input OFF | 10 kΩ (+ 10 kΩ series to an open field contact) | **23.3 kΩ** | KEYCARD_IN, DI1–DI4 |
| Output / rail readback 100k/15k divider, output OFF | 15 kΩ ‖ (100 kΩ + driver) ≈ 13 kΩ | **≈ 30 kΩ** | OUT1–6_RB, RAIL_RB, RAIL_RB_X |
At the figure value (100 kΩ) every case reads LOW with margin (MODEL strap 0.30 V, readback ≈ 0.38 V). The minimum value is the open point → **IR-A16-IOX-1** (below).

## 2. MODEL_ID single-fault table (re-rated)
Straps 10 kΩ. Code = ID1 ID0. Gate behaviour per FW-VAR-04 (§4).

| Assembled | Fault | Read (with internal pull-up) | Gate result | Effect | Detection |
|---|---|---|---|---|---|
| SVC-100 (10): R115 ↑ID1, R113 ↓ID0 | R115 open | ID1 still 1 → **10** | arm allowed | none (latent: the strap is no longer needed) | not detectable in the field; AOI/ICT at assembly |
| | R113 open | ID0 → 1 → **11** | MODEL_INVALID, no arm | outputs OFF | immediate |
| | R113 shorted to +3V3 / R114 also fitted | 11 / ≈ 1.6 V undefined | INVALID or UNSTABLE, no arm; if stable at a wrong valid code → MISMATCH | outputs OFF | immediate |
| SVC-200 (01): R116 ↓ID1, R114 ↑ID0 | R116 open | ID1 → 1 → **11** | INVALID, no arm | outputs OFF | immediate |
| | R114 open | ID0 still 1 → 01 | arm allowed | none (latent) | AOI/ICT |
| SVC-100 Lite (00): R116 ↓ID1, R113 ↓ID0 | R113 open | → **01 = SVC-200** | **MODEL_MISMATCH** (NVS = Lite), no arm | outputs OFF until repaired | immediate, via NVS |
| | R116 open | → **10 = SVC-100** | **MODEL_MISMATCH**, no arm | outputs OFF | immediate, via NVS |
| | both open | → 11 | INVALID | outputs OFF | immediate |
| any | NVS `hw_model` missing / corrupt / unknown value | — | NVS_MISSING / NVS_CORRUPT, no arm | outputs OFF until service-mode re-write at T-VAR-1 | immediate |
| any | U47 does not ACK at 0x21 | — | IOX_MISSING, no arm | outputs OFF | immediate |
| any | R_int lower than the threshold in §1 (device spread) | a pull-down strap reads 1 or toggles | INVALID / UNSTABLE / MISMATCH, no arm | outputs OFF (availability loss) | immediate |
Change vs A15: on **Lite** a single open pull-down strap now produces a **wrong but valid** code (01 or 10), not a floating input. Without the NVS cross-check this would be undetected; with FW-VAR-04 it blocks arming. That is why NVS missing/corrupt/mismatch must block KA_ARM (item 2).
Safety: MODEL_ID still feeds only U47; no MODEL_ID fault can arm an output in hardware (SFL / keep-alive / inhibit do not read it). Worst case = outputs held OFF (availability), never an unintended ON.

## 3. Other expander inputs: what an open circuit now reads
Hardware safety does not read U46/U47; these are diagnostics. With the internal pull-up an **open** trace reads 1:
| Bit | Driven by | Healthy level | Open trace reads | Diagnostic consequence |
|---|---|---|---|---|
| SFL_OK, LATCH_OK, PWR_OK, CPU_PRESENT, KA_CLR, IN_ANY | push-pull logic | 1 = OK (KA_CLR 1 = clear) | 1 | **fault masked** in firmware view (hardware still trips) |
| PG_3V3, GND_OK, RB_PWR_FLT | open-drain + 10k/100k pull-up | 1 = OK | 1 | pull-up resistor open is now harmless; driver open masked |
| PG_24V, RAIL_OK_A/B | TPS3808 push-pull + pull-up | 1 = OK | 1 | masked |
| KA_EN1, KA_EN2 | monostable output | 0 at rest | 1 | **detected** (FW-OUT-1 requires 0 before arming) |
| OUT1–6_RB, RAIL_RB(_X) | 100k/15k divider from the switched rail | 0 when OFF | 15k open → ≈ 0.5 VCC (undefined), 100k open → 0 (stuck OFF) | 15k open: UNSTABLE/1 when OFF → detected at start-up check; 100k open: commanded ON reads OFF → detected |
| U47 P14, P15 (NC) | — | — | 1 | none; firmware ignores |
Firmware rule (handed over in A16-01): a 1 on an "OK" bit is not proof that the source is alive. Where the hardware allows it, firmware should see the bit change at least once per power cycle (e.g. PWR_OK and PG_24V go 0→1 during power-up; SFL_OK goes 0 during the start-up self-check) before trusting it — Codex to define per bit.

## 4. FW-VAR-04 — MODEL_ID / NVS arming gate (new, item 2)
Executable reference: `hardware/kicad/r8_claude/gen/a16_model_gate_ref.py` → `a16/fw_vectors/fw_var04_vectors.csv` (**2 304 vectors**: I²C state × 3 reads × NVS state × mode).
Rules: arm only if both expanders ACK, three reads are identical, the code is valid (not 11), normal mode, and NVS `hw_model` is present, CRC-valid, a known value and equal to the decoded model.
NVS missing → NVS_MISSING; CRC/format bad or unknown value → NVS_CORRUPT; different model → MODEL_MISMATCH; all block KA_ARM. `hw_model` is written only in USB service mode (end-of-line T-VAR-1 or repair), and service mode never arms outputs.
Property checks in the generator (all pass): arm only in the 3 valid-match vectors; never with a fault; never on 11; never without valid NVS; Lite never enables RS-485; no arm in service mode; no NVS write outside service mode.
Codex: implement in ESP-IDF and run all vectors in a host test; any extra fault (e.g. NVS read error) must map to "no arm".

## 5. Findings for the reviewer
- **IR-A16-IOX-1** (open): TCA9555 internal pull-up minimum not specified → LOW margin of 10 kΩ straps/dividers and 15 kΩ readback dividers not proven. Options, no change made:
  (a) ask TI for the pull-up min (add to the pending TI enquiry — channel still to be confirmed by the PO);
  (b) halve the strap / divider lower resistors (MODEL straps 10k → 4.7k needs R_int > 11 kΩ) — ECO with readback divider re-calculation;
  (c) change U46/U47 to the pin-compatible **TCA9535** (no pull-up), restoring "externally defined" inputs; then U47 P14/P15 must be tied to GND and every open-fault row in §2/§3 becomes "floating" again — trade-off for the reviewer.
- **IR-A16-IOX-2** (open): several "OK" diagnostics are masked by an open trace (§3); hardware safety unaffected. Proposed handling = firmware plausibility (see §3) — Codex.
- ECO-DOC-1: U47 value text 0x25 → 0x21 (documentation only).
