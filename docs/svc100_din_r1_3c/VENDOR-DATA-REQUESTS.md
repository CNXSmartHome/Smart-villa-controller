# SVC-100 DIN R1.3c - VENDOR-DATA-REQUESTS

## Send status (RD-20) - updated 2026-12-15
| Vendor | Request | Status | Sent by / date | Reply |
|---|---|---|---|---|
| CHINT | NCH8-25/20 coil data (section 1) | **NOT SENT** | - | - |
| Mersen | FR10GG50V2/V4 I2t, cut-off, backup (section 2) | **NOT SENT** | - | - |
| Nexperia | PMEG6010CEJ hot IR max (section 3) | **NOT SENT** | - | - |
| Lite-On | LTV-817S CTR at 0.5-1 mA, ageing, ICEO hot max (section 4) | **NOT SENT** | - | - |
| Test laboratory | quotation (section 5) | **NOT SENT** | - | - |

The design tooling has no e-mail access to the company mailbox (support@cnxsmartsolution.com is not connected), so nothing has been sent. Ready-to-send texts are in VENDOR-EMAILS.md. Update this table only after a request is actually sent.

Purpose: close SD-1, SD-6 and the RD-09 conditions with manufacturer data instead of graph readings. Send from the company account; record the reply date and file the answer next to this document.

## 1. CHINT - NCH8-25/20, 220/230 VAC coil (RD-10, SD-6)
Please confirm for NCH8-25/20, coil 220/230 VAC 50 Hz, and give the exact ordering code:
1. Coil pick-up (inrush) apparent power in VA and its duration / waveform; holding VA and W.
2. Pick-up and drop-out voltage limits and the drop-out (release) time.
3. Permitted ambient temperature range and any derating above 40 C when mounted side by side in a closed IP65 consumer unit.
4. Whether an external RC or varistor suppressor across the coil is allowed or recommended, and its values.
5. Mechanical and electrical life at AC-7a / AC-7b (cycles).

## 2. Mersen - FR10GG50V2 and FR10GG50V4 (RD-11, SD-1)
1. Tabulated minimum pre-arcing I2t and maximum total-clearing I2t at 230/250 VAC.
2. Peak let-through (cut-off) current curves at 230 VAC.
3. Any backup / series-coordination statement with a downstream 5x20 time-lag fuse (Schurter UMT-H 3403.0279.11, 3.15 A, 1500 A at 277 VAC), or test conditions you would accept.
4. Pulse (inrush) withstand guidance for repeated 40 A / 0.4 A2s pulses.

## 3. Nexperia - PMEG6010CEJ (RD-09)
1. Guaranteed (maximum) reverse current at VR = 5 V and Tj = 85 C, or a statistical distribution.

## 4. Lite-On - LTV-817S rank B (RD-09)
1. Minimum CTR at IF = 0.5-1 mA, VCE = 0.4 V (or confirmation that only the 5 mA rank limit is guaranteed).
2. CTR degradation data (e.g. after 1000 h at IF, Ta) to replace the assumed 50 % end-of-life factor.
3. Maximum collector dark current ICEO at VCE = 3.3 V and Ta = 70 / 85 C (only 100 nA at 25 C, VCE 20 V is guaranteed).

## 5. Independent electrical safety input (RG-D-MAINS)
Request a quotation from a qualified test laboratory for: SD-2 product-standard determination, EVT-10 to EVT-15 (including EVT-13 short-circuit with the selected upstream fuse at the installation prospective current, EVT-13a, EVT-14).
