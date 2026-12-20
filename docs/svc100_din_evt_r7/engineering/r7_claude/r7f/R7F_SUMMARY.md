# EVT-R7F — summary (branch hardware/svc100din-evt-r7f-claude, from b22761c)

| RD | Result | Class | Commit |
|---|---|---|---|
| 173 Connector | Amphenol 20021511-00016T4LF / mate 20021444-00016T4LF; hole 0.65→0.70 mm per drawing (SELV); 1 A/pin, load 0.1 A | CAD + drawing | ba135e3 |
| 174 PS1 OVC III | datasheet 2025-08-08 states 61558-1/-2-16 OVC III; certificate text not retrieved; label condition | manufacturer data | 7cab714 |
| 175 RV1 | lead 0.76–0.86 vs hole 0.8 → FAIL; MAINS candidate (drill 1.1) with copper diff, **not imported** | CAD | c9540d5 |
| 176 Board profile | hal_svc100din, 39/39 pins match, two-barrier relay fail-safe, Wi-Fi / Wi-Fi+LAN, RTC off | host tests | 3db4526 |
| 177 RF | TH, 15 dBm ceiling ×3 layers, RG-RF1; flows by design only; RF test plan | host tests | df6f2f5 |
| 178 Safety prep | evidence pack, per-item table, Level-C conditions, questionnaire Q0–Q10; VDE 137575 not retrieved | preparation | b07492b |
| 179 DFM | DRC 0 err/6 warn, ERC 0, unconnected 0, parity 0, BOM/CPL/drill consistent, MAINS identical to R7E; RV1 blocker | CAD | (this commit) |

Gates: fabrication NO-GO · 230 VAC NO-GO · safety gate OPEN · no production tag.
