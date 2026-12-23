# R8 A15-04 — Firmware handoff → Codex: variants (FW-VAR-01…03) and Modbus/LAN Kit (FW-MB-01…06)

**From:** Claude (hardware). **To:** Codex (firmware owner). **Date:** 2026-12-23. **Basis:** reviewer disposition on `9662a90` item 10; `R8_A15_01_ECO_VAR1.md`, `R8_A15_03_LAN_KIT.md`, `../R8_CODEX_HANDOFF_MODBUS_BUILDING_BUS.md` (now Rev C).
Hardware-side requirements only; Codex owns the implementation, the final register map and the tests. ESP-IDF only. Claude does not edit firmware.

## FW-VAR — variant handling
| ID | Requirement | Test (Codex) |
|---|---|---|
| **FW-VAR-01** MODEL_ID decode | **[A16 correction, IR-A15-01]** Read U47 (TCA9555 #2, **0x21**) **P03 = MODEL_ID0, P04 = MODEL_ID1** at boot (A15 text 0x25/P07/P10 was wrong — see `../a16/R8_A16_01_CODEX_CORRECTIVE_IOX.md`), **3 reads ≥ 10 ms apart**; all equal, else INVALID. Code ID1:ID0: `10` SVC-100 Standard, `01` SVC-200 Standard, `00` SVC-100 Lite, `11` INVALID. INVALID or I²C read failure → no KA_ARM, outputs stay OFF, fault "MODEL_INVALID" reported over every available channel; no retry loop that could arm later without a reboot. | host test with mocked expander: all 4 codes, unstable reads, I²C NACK |
| **FW-VAR-02** Lite (00) behaviour | Do not install the UART drivers for RoomBus (#1) and Field A (#2) (Field B #3 already absent on SVC-100). RB_TX/FA_TX (IO14/IO17) = GPIO output LOW; RB_RX/FA_RX (IO15/IO18) = input (R30/R31 hold HIGH; internal pull-up optional, harmless); RB_DE/FA_DE (IO16/IO21) = output LOW. Ignore RB_PWR_FLT (U47 P11) on Lite. Port roles fixed to `DISABLED`; any request to set `FIELD_MASTER`/`BUILDING_SLAVE` is refused with reason "not available on this model". Wi-Fi/MQTT is the only remote channel. | host test: role requests refused, no UART init; on bench (after gate) no TX activity |
| **FW-VAR-03** cross-check + reporting | Factory NVS record `hw_model` (written at end-of-line test T-VAR-1). At boot: MODEL_ID ≠ `hw_model` → fault "MODEL_MISMATCH", outputs OFF until service clears it via USB service mode (never over Modbus/MQTT without authentication). Also: SVC-100 codes (10/00) must never command OUT5/OUT6; a readback mismatch on OUT5_RB/OUT6_RB is a fault. Report model + variant in MQTT `config/public` and in Modbus input register 0/7 (FW-MB-03). | host test: mismatch matrix 4×4; OUT5/6 command refused on 10/00 |

## FW-MB — Modbus Building Bus / LAN Kit
| ID | Requirement |
|---|---|
| **FW-MB-01** coil range | Coils 0–3 = OUT1–OUT4 on SVC-100 (10); coils 0–5 = OUT1–OUT6 on SVC-200 (01). Addresses 4–7 (SVC-100) and 6–7 (SVC-200) → **exception 02**. The old "OUT1–8 / Expansion present" text is withdrawn (R8 has no output expansion; OUT5–6 are the SVC-200 section of PCB A). |
| **FW-MB-02** discrete-input range | DI 0–3 / 0–5 = OUT actual readback per model, same ranges as FW-MB-01; DI 27 "Expansion present" withdrawn → reserved (reads 0). |
| **FW-MB-03** identification | Input register 0 device type stays 100 / 200; **new input register 7 = variant** (0 Standard, 1 Lite — Lite is never reachable over Modbus but the code is shared with MQTT), register 8 = raw MODEL_ID code (0–3), register 9 = output count (4 / 6). Map version register 6 incremented. |
| **FW-MB-04** Lite | Building Bus slave is unavailable on Lite (FW-VAR-02); the commissioning tool must show "LAN Kit requires SVC Standard". |
| **FW-MB-05** LAN Kit gateway loss | The SVC cannot see the gateway; gateway or LAN loss appears as "no valid request for `bb_loss_timeout`" → MB-S5 loss policy. No firmware change beyond MB-S5, but document it for installers. Gateway must not forward broadcast; SVC behaviour on address 0 is unchanged (MB-S8). |
| **FW-MB-06** tests added | **IT-17** gateway path: HA `modbus` (TCP) → gateway → RTU → SVC; read/write all blocks; latency p95 at 38 400 baud; gateway power-off → loss policy after `bb_loss_timeout`, local control unaffected. **IT-18** model ranges: coil/DI 4–7 on SVC-100 and 6–7 on SVC-200 → exception 02, no state change; register 7/8/9 values per model. **IT-19** two TCP clients through one gateway do not interleave frames (gateway config rule) — if the gateway cannot guarantee it, the installer guide restricts to one client. |

## Hardware facts Codex may rely on
- MODEL_ID straps feed only U47; no hardware safety function depends on them.
- R30/R31 (ECO-VAR-1, candidate) hold RB_RX/FA_RX HIGH on all variants; R13 already holds FB_RX HIGH.
- R10/R11/R12 hold RB_DE/FA_DE/FB_DE LOW on all variants.
- Pin map is still board-config only (not frozen); GPIO numbers above follow the A13 netlist: U1.8 IO15 RB_RX, U1.9 IO16 RB_DE, U1.22 IO14 RB_TX, U1.11 IO18 FA_RX, U1.23 IO21 FA_DE, U1.10 IO17 FA_TX.
