# RD-A16-07 — Routing rule closure (PCB A) and adjacent-pin FMEA

Reviewer disposition on 884161c: ACCEPT WITH REQUIRED CHANGES, routing GO. Commit 7d4d016.

## 1. Net-class coverage
- `gen/a16_netclasses.py` classifies **every** net and stops if a net has neither a class nor a written Default reason. Output: `reports/a16/NET_CLASS_AUDIT_pwr.csv` (233 nets) and `_cpu.csv` (83 nets).
- **PCB A:**
  - PWR_MAIN 7, OUT_CH 6, RB_PWR 1, BUCK 4 (+BUCK_CB), FIELD_PWR 6 (+24V_FIELD_P / 24V_FIELD3_P);
  - FIELD_SIG 20 (+FA_A/FA_B/FB_A/FB_B after the PTC);
  - **SAFETY 117:**
    - fault latch and keep-alive: SFL_*, KA_*, SEEN_*, ARM_SEEN_*, DROPN_*, monostables MS*;
    - output enable: OUTn_CMD, DRV_INn, AND_OUTn, OR*, FOFFn, DRV_FLT/THER/CL;
    - rail and power supervision: RAIL_*/RAILA/B_*, EN_A/B, TRIP_OK, FR_OK, FLT_REL*;
    - OVP: OV_*, OVEN_B, CROWBAR_G, CLAMP_*, OVLATCH_OUTA;
    - ground and presence: GSENSE(_F), TPS3700_*, GND_OK, PRES_OK, CPU_PRES*;
    - PG_*, UV_SENSE, BUCK_EN, LATCH_OK, +5V_LATCH, REV_G.
- **PCB B:** FIELD_SIG 18 (A/B, bias and termination nets), SAFETY 13 (incl. OUTn_CMD, FLT_REL), USB 2.
- **Default with a written reason:** GND / +3V3 planes, I²C, straps, diagnostic readbacks (OUTn_RB, RAIL_RB, DRV_CS/DIAG, IN_ANY), RoomBus eFuse local pins, transceiver logic, RTC, LEDs, NC pins.
- There are no unnamed nets ("Net-(") on either board.

## 2. Candidate clearance exceptions
- **Excepted pairs:** only the 10 reviewed TPS4H160B pad pairs, named by reference + pad number:
  - U41: 16–17, 18–19, 19–20, 23–24, 24–25, 26–27;
  - U45: 19–20, 23–24, 24–25, 26–27.
- **Rule:** clearance min 0.25 mm (= actual pad gap), as the last rules in `svc_pwr.kicad_dru`. No same-footprint wildcard.
- **Not excepted:** U1 4–5. It stays a DRC error (FIND-RT-2).
- **PCB A DRC after the change** (`reports/a16/a16_svc_pwr_drc_a1607.rpt`): **1 error = U1 4–5 only**; warnings unchanged (silk).

**Negative canary** (temporary copy, not committed): an OUT1 track 0.3 mm wide from U41 pad 27, plus a via next to it. Results:
- OUT_CH clearance error track ↔ U41 pad 26 (0.30 mm);
- OUT_CH clearance error track ↔ via (0.56 mm);
- OUT_CH_min_width error (0.30 < 0.55 mm).

So tracks, vias and the width rule near the excepted pads are still enforced, and the remaining U1 error shows other pad pairs are enforced too. **Not yet shown:** copper-pour clearance, because zone filling via the scripting path is unstable (MCP warning). It will be checked after the first pour fill in the KiCad GUI.

## 3. FMEA — adjacent-pin short (solder bridge) at the excepted / open pairs
| ID | Short | Effect | Detection | Existing mitigation | Status |
|---|---|---|---|---|---|
| AP-1 | OUT ↔ OUT, true pairs only: U41 16–17 (OUT4/OUT3) and 26–27 (OUT2/OUT1); U45 26–27 (OUT6/OUT5) | Commanding one channel also energizes the neighbour's load (an unintended contactor). Both channels are then current-limited together. | Readback OUTn_RB per channel shows the neighbour HIGH while commanded OFF (firmware). Hardware: none. | Firmware fault → KA kill removes the rail (hardware path). Manufacturing: AOI on the HTSSOP, X-ray on the EP. | OPEN: hardware detection absent. Accept only with AOI + the firmware readback check as a release test. |
| AP-2 | OUT ↔ NC: U41 18–19, 24–25; U45 24–25 | NC has no internal connection and no copper; no effect. | — | NC pads must stay unconnected (no track/via), checked in DRC by net "unconnected-*" | acceptable |
| AP-3 | VS ↔ NC: U41 19–20, 23–24; U45 19–20, 23–24 | none (NC) | — | as AP-2 | acceptable |
| AP-4 | 57 V miswire on an OUT pin | TPS4H160 supply range is up to 40 V. 57 V on an OUT is a miswire fault case, not a rated operating point. A 0.25 mm pin gap at 57 V is outside the IPC-2221B A6 51–100 V value (0.50 mm). | — | V-7 / miswire protection scope | **OPEN, tied to V-7.** The exception is accepted for ≤ 30 V only (IPC A6 16–30 V = 0.25 mm). |
| AP-5 | **U1 EN (BUCK_EN, pad 4) ↔ VIN (24V_BUCK, pad 5)** | BUCK_EN is held at 24 V, so the OV latch can no longer turn the buck off through Q4. When the OV latch fires, Q4 (MMBT3904, base via 10 k) is driven against 24 V directly: collector current is roughly hFE × 0.43 mA ≈ 40–130 mA at ~24 V, far above its 350 mW rating → Q4 fails [ESTIMATE]. | none | The independent paths are the Q3 3V3 crowbar and F2 (0.5 A very fast) on 24V_BUCK. Whether F2 clears with the buck in current limit has not been shown here (see SCH-A3 FMEA CB-1a). | **OPEN, FIND-RT-2 not excepted.** Proposals for focused review: (a) series resistor between Q4 collector and BUCK_EN, so a bridge cannot destroy Q4 and EN stays controllable [schematic change in safety circuitry, needs review]; (b) AOI on the SOT-23-6; (c) show OVP independence (crowbar + F2) with the buck in current limit. |

## 4. Reviewer disposition on 72ad49e (routing GO) and follow-ups
Changes to the script (this commit):
- unnamed "Net-(" nets now make the script fail instead of falling into Default;
- unconnected-* nets are split into NC pins and **unused functional pins** (e.g. U45 OUT3/OUT4, ESP32 IO45/IO46, J8/J2 spare pins); neither may have copper or vias;
- PCB ↔ schematic net-name parity is checked in both directions (passes: identical sets);
- the exception rules also require `A.Type == 'Pad' && B.Type == 'Pad'`.

AP-1 pairs corrected to the pinout (above).

Still OPEN, with their required actions:
- **AP-1** — readback for every channel → fault latch + rail cut, with **no automatic re-arm** (Codex); neighbour-short test at board acceptance; AOI as a production condition. Firmware readback is not independent hardware protection.
- **AP-5** — merged into the focused review of ECO-PWR-1. A series resistor alone cannot close it. OVP independence must be shown with the F2 time-current curve against the LMR51610 hiccup current.
- **Pour canary** and the **GND plane audit** after each refill: islands, return-path bottlenecks shared with safety logic, GSENSE Kelvin.
