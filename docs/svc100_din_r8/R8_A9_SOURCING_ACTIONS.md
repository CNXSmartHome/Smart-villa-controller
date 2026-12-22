# RD-A9-04 — Regional sourcing actions (exact MPN first, alternates in parallel)

Baseline 2217b3e. **No RFQ sent, no BOM uploaded, nothing ordered.** Stock figures are listing snapshots (`calc/stock_req_a9.out`, `R8_A9_STOCK_REQUIREMENT.csv`).

Standard: `docs/standards/CNX-RSC-001.md` rev 1.1. It now carries the reviewer's amendments from the 2217b3e review (A1: maker/distributor records are the identity evidence, decode supplementary; A2 + IR-BOM-03; R1 stock per part × units + spares; R2 Verified / Qualified / Approved for Production; R3 standard footprint ≠ interchangeable; R4 3D-print enclosure evaluated on the finished part) plus A9-1…A9-4. Pending PO approval.

## Stock check (need = FIT qty/unit, worst variant × units × factor + spares max(2, 3 %))

| Level | Met | Short | OPEN |
|---|---|---|---|
| EVT 5 (×2) | 91 | 0 | 7 |
| R100 (×3) | 83 | 8 | 7 |
| R500 (×1) | 82 | 9 | 7 |

The 7 OPEN lines are the unresolved parts: series protection A/B (V-7), 120R / 604R / 560R (RS-485 network, V-7), C9 (power review), plus C667134 76.8k 0.1 %, which has no dated stock record. **No EVT shortage among resolved parts.**

## Short at R100/R500 — action per line

| Part | Safety-critical | Need R500 | Stock (LCSC) | Action (exact MPN first) | Alternate path |
|---|---|---|---|---|---|
| TPS7B8633QKVURQ1 | yes | 500 | 30 | DigiKey/Mouser/TI exact MPN; record lead time | none without focused review (A9-4) |
| THVD2410DR | yes | 1500 | 1088 | exact MPN from TI authorised distributors | THVD2410 other packages = footprint change → ECO |
| BAT54WS | in fault paths | 8000 | 2898 | second maker of BAT54WS in SOD-323 (Nexperia/Diodes/onsemi) | same MPN family, package code check (test enforces) |
| DSIC04TSGET (DIP) | field-wired | 1500 | 734 | exact MPN | V-7 may need a ≥ 50 V DIP (option B) → reselect anyway |
| KF2EDGRH-3.81-2*4P | field-wired | 2000 | 956 | Kefa exact MPN, distributor or factory | qualified-in-parallel alternates per `R8_COMPONENT_ALTERNATIVES.csv`, mating drawing check |
| KF2EDGRH-5.08-2*2P / 2*3P / 2*6P | field-wired | 500 each | 97 / 54 / 54 | as above | as above |
| 2044-2X36G00SA (B2B socket) | B2B (CPU_PRESENT, guarding) | 500 | 17 | exact MPN + mating drawing | alternate with same pitch, height and contact count only |

DMPH6050SSDQ-13 (EVT kept): LCSC C5273044, 17,210 pcs, not in the JLC assembly DB → consign or JLC global sourcing. RFQ text is in `R8_A8_EVT_SOURCING_ACTIONS.md`, **not sent**.

## PO decisions
1. Authorise the RFQs (DMPH6050SSDQ-13, TPS7B8633QKVURQ1, KEFA, B2B), or keep everything as a listing check?
2. Approve CNX-RSC-001 rev 1.1 after the reviewer confirms the A9 wording.
