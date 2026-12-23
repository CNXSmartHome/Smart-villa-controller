# SVC LAN / PoE variant — study without new on-board circuits

> **Reviewer disposition (A15):** L1 accepted as LAN Kit candidate, L2 PoE power = HOLD — see `../a15/R8_A15_03_LAN_KIT.md`.

Constraint kept: the PO/reviewer decision of 21 Dec 2026 removed LAN/W5500 from the R8 PCB, and "no LAN / W5500 on the PCB" is a standing rule. Every option below either uses existing interfaces or needs that decision reopened. Study only.

## Options
| # | Concept | PCB change | What it gives | Limits | Cost (listing) |
|---|---|---|---|---|---|
| L1 | **External DIN serial server with PoE** on the Building Bus (Field Bus A/B in Wired Server Mode = Modbus RTU slave), e.g. Waveshare RS485 TO POE ETH (B) | **none** | Modbus TCP / MQTT gateway to Home Assistant; PoE-powered (802.3af) or 6–36 V; isolated; one gateway can serve several SVC units on one bus | ESP32 itself is not on the LAN (no LAN OTA, MQTT runs in the gateway); needs the Wired Server Mode firmware (Codex); +1 DIN device (~36 mm ≈ 2M) | Waveshare RS485 TO ETH (B) $19.99, POE version ≈ $23 |
| L2 | **PoE splitter 24 V** feeding the existing 24 V input J1 (power only) | none | one cable for data (via L1) and power | 802.3af splitters give 12.95 W at 24 V (0.54 A): enough for the controller logic but **not for contactor coils** (≥ 1.0 A inrush per output); 802.3at ≈ 21–25 W marginal; 802.3bt (≤ 80 W) needed if coils are on the same supply | Moxa SPL-24 £157; generic CN splitters much cheaper [quote needed] |
| L3 | USB-C port + USB-Ethernet dongle (ESP32-S3 USB host, CDC-ECM, CH397A / RTL8152B listed as tested by Espressif) | **yes** — R8 USB-C is a device-mode service port; host mode needs a switched 5 V VBUS source | true LAN on the ESP32 | ESP32-S3 throughput only ≈ 6.6 / 7.2 Mbit/s (Espressif test); dongle outside the DIN housing; firmware stack new | dongle ≈ $5–30 |
| L4 | On-board W5500 / LAN8720 + PoE PD | **yes, new circuits** | full LAN + PoE | reverses the R8 decision; PoE PD needs isolation/creepage, magnetics, area → not without redesign | — |

## Recommendation
- **"LAN kit" = L1 (+ L2 for buildings where the 24 V supply is near the switch)**: no PCB change, the same SVC-100/200 board, sold as an option. Fits the Lite/Standard split: LAN kit needs the Standard (RS-485) variant.
- For SVC-200 rooms the gateway sits once per floor/riser on the Building Bus, not once per room → lower cost per room than an on-board PHY.
- L3/L4 only if the PO reopens the on-board LAN decision; then it becomes a new design study (EVT not affected).

Power budget check before offering PoE-only power (L2): controller logic ≈ 1–2 W [ESTIMATE, to measure on Prototype-5] + coil hold power × channels (CHINT data still requested).
