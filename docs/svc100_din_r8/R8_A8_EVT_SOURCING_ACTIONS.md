# R8 A8 — EVT sourcing actions (reviewer items 5–7, 12)

Date: 2026-12-22. Status of every item: **OPEN until a quote or an inspection exists.**
No RFQ was sent and nothing was uploaded. Sending needs explicit PO authorisation.

## 1. DMPH6050SSDQ-13 (pwr Q1/Q5/Q7, dual P-MOSFET, rail switch) — kept for EVT

| Source | Exact MPN | Stock | Price | MOQ | Lead time | Evidence (read 2026-12-22) |
|---|---|---|---|---|---|---|
| LCSC | DMPH6050SSDQ-13 (C5273044) | 17,210 | OPEN | 1 | OPEN | lcsc.com/product-detail/C5273044.html |
| JLC assembly parts DB | — | **not in the DB** | — | — | — | KiCad MCP `get_jlcpcb_part` → not found |
| DigiKey (authorised) | DMPH6050SSDQ-13 (31-DMPH6050SSDQ-13CT-ND) | about 2,100–2,330 depending on the site | €0.628 @100, €0.495 @500 | 1 (cut tape) | manufacturer standard 40 wk | digikey.at / .ca / .com.mx product 7353004 |
| Future Electronics (authorised) | DMPH6050SSDQ-13 | 0 | $0.93 @2,500 | 2,500 | 40 wk | futureelectronics.com |

Feasibility paths for EVT (5–10 sets = 15–30 pcs):

| Path | Action | Open question |
|---|---|---|
| A | JLC "global sourcing" or pre-order of the LCSC stock into the JLC assembly order | Whether JLC accepts C5273044 through global sourcing; extra fee and timing |
| B | Buy from DigiKey (authorised), consign to JLC | JLC consignment rules, shipping to JLC, handling fee |
| C | Hand-solder on the EVT bench | Not preferred for a safety-relevant rail switch; would need a documented process |

RFQ text, ready to send after PO approval:

> Request for quotation — CNX Smart Solutions Co., Ltd. Exact MPN DMPH6050SSDQ-13 (Diodes Inc.), AEC-Q101, SO-8, tape/cut tape. Quantities 30 / 300 / 1,500 / 3,000. Please state unit price, MOQ, stock on hand, lead time, date code, authorised-channel confirmation and quote validity. No substitutes.

A substitute is **not** proposed. Any change needs the ECO-7 focused review.

## 2. KEFA terminals and B2B 2x36 — kept for EVT, subject to drawings and inspection

| Item | Needed before EVT | Status |
|---|---|---|
| KEFA KF2EDGRH-5.08-2\*2P/3P/6P and -3.81-2\*4P with mating plugs KF2EDGKC | Vendor drawing (pin pitch, row offset, peg holes, plug engagement and retention), compared with `footprints/CNX.pretty/KF2EDGRH-*` | OPEN. No drawing on file; the footprints came from the generator |
| B2B socket 2044-2X36G00SA (C49569848, 17 in stock) | Drawing: 8.5 mm body, contact length, square hole, mating with header X6521WV (C60D30 = 6.0 mm mating, 3.0 mm tail) against the 11.0 mm board gap | OPEN. Mating stack-up arithmetic only; no inspection |
| Incoming inspection at EVT | Measure pitch and height with calipers on 2 samples; dry-mate test of the B2B pair; plug retention of each KEFA size | OPEN, after parts are received |
| Parallel alternates | 2× 2x18 C22373923, Amphenol header C464661, DEGSON/KANGNEX 2-level | Candidates/study only. No change to ground pins, guarding or CPU_PRESENT |

## 3. AVL update (`R8_APPROVED_VENDOR_LIST.csv`)
New columns:

- exact MPN;
- stock type (JLC Basic / JLC Extended / LCSC only, not in the JLC DB);
- stock from the listing;
- MOQ, lead time, quote and quote date;
- in A8 BOM.

Every missing value is written as **OPEN**. No quote exists, so every row shows Quote = OPEN.

LCSC-only parts in the A8 BOM, which need consignment or global sourcing:

- DMPH6050SSDQ-13 C5273044;
- 22 µF 16 V X7R C5252682;
- 76.8k 0.1 % C667134.

## 4. Quote-only BOM exports (item 12)
`R8_QUOTE_BOM_SVC-100.csv` and `R8_QUOTE_BOM_SVC-200.csv` contain Comment, Designator, Footprint, LCSC and Qty, for FIT parts only. Unresolved references are listed as **"OPEN – not for quote"** rows, so a quote cannot silently omit them.

These files are for quoting only. **They were not uploaded.** Uploading to a manufacturer needs explicit PO authorisation.
