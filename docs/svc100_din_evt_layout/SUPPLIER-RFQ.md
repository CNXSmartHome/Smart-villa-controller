# SVC-100 DIN EVT - supplier quotations, DFM request and procurement (RD-23)

## Status - honest
- **No PCBA quotation and no DFM feedback has been received.** No request has been sent. A quotation needs an account and an upload on the assembler's site (user action), and the fabrication data are not final (SELV routing, fiducials, silkscreen pending).
- Vendor data requests from R1.3c (CHINT, Mersen, Nexperia, Lite-On): 4 Gmail drafts exist in cnx.shome@gmail.com, **NOT SENT** (waiting for the user's explicit approval).
- U16 74LVC1G123DP: procurement **OPEN**. Listings only (2026-12-15, from BOM-ALTERNATES.csv): element14 UK, Future Electronics DE (MOQ 3000), LCSC C513291 (small/variable stock). Action: order and receive >= 50 pcs before EVT assembly.

## RFQ package to send when the board is routed (checklist)
1. Gerber/drill/IPC-2581 for the 4-layer main PCB (STACKUP-SPEC.md) and the 2-layer HMI PCB - separate orders/panels.
2. BOM per variant (main: `bom/svc100_din_main_evt_bom_{LAN,LAN-RTC,WIFI,WIFI-RTC}.csv`, plus input options A/B/C from BOM-ALTERNATES.csv), HMI BOM.
3. Pick-and-place for both sides, assembly drawing marking THT parts.
4. Questions for DFM (from DFM-DFT-REVIEW.md): THT process with 139 bottom SMD parts (selective nozzle keep-out vs 58 parts within 3 mm), SMDIP-4 land pattern, TSSOP-8 SOT505-2 land pattern, Schurter UMT-H land pattern, J1 annular ring, 0.2 mm module thermal vias, fiducials/panel/tooling, bottom part retention during the second reflow.
5. Quantity: EVT 10 boards (assumption, to be set by the user), with partial assembly allowed (PS1 may be fitted but not connected to 230 V).

## Critical parts to confirm before ordering (listing check only)
U16 74LVC1G123DP (OPEN), U11-U15 LTV-817S-B (rank B), W5500, ESP32-WROOM-32UE, AP63203, TPS2553, CH340C, THVD1406, DS3231M, PMEG6010CEJ clamps, Schurter UMT-H fuses, Omron G5NB relays, MEAN WELL IRM-10, Phoenix MKDS/PT terminals.
