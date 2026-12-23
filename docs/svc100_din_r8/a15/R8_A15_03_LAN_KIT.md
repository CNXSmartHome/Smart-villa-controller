# R8 A15-03 — External LAN Kit (items 8, 9)

Reviewer disposition on `9662a90`: **L1 accepted as LAN Kit candidate; L2 PoE power for the SVC = HOLD.** No LAN, W5500 or PoE circuit on the PCB, no MODEL_ID change for the LAN Kit.

## 1. L1 — external isolated RS-485 ↔ Ethernet gateway (candidate)
| Requirement | Value / rule |
|---|---|
| Position | external DIN device, on the Building Bus (RS-485 #2 Field A in `BUILDING_SLAVE` role on SVC-100; #2 or #3 on SVC-200) |
| SVC hardware | unchanged — Standard variant only (Lite has no RS-485; FW-MB-04 refuses the role) |
| MODEL_ID | unchanged (10 / 01); the gateway is not detectable by hardware and needs no code |
| Gateway class | isolated RS-485 port (signal + power isolation), Modbus TCP ↔ RTU gateway mode, 6–36 V DC or PoE PD on the gateway itself |
| Example candidate | Waveshare RS485 TO POE ETH (B): 1 isolated RS-485, PoE RJ45 802.3af, 10/100, 2 kV surge, 6–36 V screw terminal or PoE, Modbus TCP/RTU, MQTT, DIN 35 mm. Listing price ≈ $20–23 (not a quote). Second source to be found before release [OPEN] |
| Gateway configuration rules | gateway in Modbus TCP→RTU master mode only; **no transparent "TCP server pass-through" that lets several TCP clients interleave raw frames**; no broadcast forwarding (address 0) — the SVC ignores broadcast anyway (MB-S8); poll timeout ≥ SVC turnaround at the chosen baud; one gateway per bus segment |
| Bus electrical | the gateway is one more RS-485 node: count it in the unit-load budget (R8 Building Bus PHY review); termination at the bus ends only (gateway at one end = its termination on, SVC DIP off) |
| Isolation boundary | the LAN/PoE side is isolated inside the gateway; the SVC 0V/PE scheme is unchanged. Gateway isolation rating is the vendor's claim — not verified [VERIFY datasheet before EVT use] |
| Failure behaviour | gateway or LAN loss = Building Bus loss → MB-S5 per-channel loss policy after `bb_loss_timeout`; local control continues (FW-MB-05, IT-17) |
| Security | Modbus TCP has no authentication: the LAN Kit must be on an isolated building VLAN; MB-S8 already forbids every safety/config write over Modbus, so the gateway path cannot change safety settings |

Status: **candidate**. Needs a bench integration test (IT-17/IT-18) after the review gate, a second-source gateway and the vendor isolation datasheet.

## 2. L2 — PoE power for the SVC: HOLD
Not offered until a measured power budget exists. Data to collect (no energizing is authorized now; this is the plan for when EVT power-up is approved):
| Measurement | Unit / condition |
|---|---|
| SVC-100 / SVC-200 logic power, Wi-Fi idle and Wi-Fi TX burst | W at 24 V, average and 10 ms peak |
| RoomBus supply share (U48 load) per connected device | W |
| Contactor coil: inrush and hold per coil (CHINT data requested, plus measured) | A peak / ms, W hold |
| Worst case: all outputs switching at once + Wi-Fi TX | W peak, duration |
| PoE splitter output droop at that peak (802.3af 12.95 W class, 802.3at, 802.3bt) | V min at J1 vs SVC UV threshold |
Decision rule proposed: PoE-only power is acceptable only if the worst-case peak stays below the splitter's rated output with ≥ 25 % margin and J1 stays above the SVC UV trip with margin; otherwise coils need their own 24 V supply and PoE (if any) powers logic only.

## 3. Product line (for sales sheet)
| SKU | Hardware | LAN |
|---|---|---|
| SVC-100 Lite | Lite manifest | not available (no RS-485) |
| SVC-100 / SVC-200 Standard | Standard manifest | optional LAN Kit = gateway (L1) |
| PoE-powered SVC | — | HOLD (L2) |
