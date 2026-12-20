# Question list — DFM (fab/assembler) and independent assessor (R7I)

**Prepared only. Nothing has been sent and no file has gone out.** When the user approves, send these questions together with the R7I package.

## A. Fab / PCBA (DFM)
1. Main board: 6 layers, job file thickness **1.5384 mm** (stackup In1 GND / In2 SIG / In3 +3V3 / In4 GND). Can you build it at 1.6 mm ±10 % with the stackup we specify? Please send your stackup.
2. Smallest drill **0.2 mm** (12 holes) and vias 0.25–0.3 mm / pad 0.5–0.6 mm. Is that within your standard process (aspect ratio ≈ 8:1)?
3. Copper: outer 1 oz / inner 0.5–1 oz? Does it affect cost and lead time for 5–10 boards?
4. Via tenting/plugging at the U2 thermal pad (12 vias) — which process do you recommend to stop solder wicking?
5. Surface finish: ENIG or HASL lead-free (the board has USB-C, fine pitch, fiducials) — which do you recommend?
6. Fiducials: 3 per side on main, 3 top on HMI (1 mm Cu, 2 mm mask opening). Is that enough, or do you need panel fiducials on the rails too?
7. Panelization: parts lie 2.45–2.95 mm from the edge (TP6, J5, R55, C9). We need rails of ≥ 5 mm — do you add the rails and V-cut/tab, or do we?
8. **Double-sided SMT** (63 top / 90 bottom) + THT: J1, J2, J3, J6, JP1, K1–K4, PS1, RV1. Do you use selective soldering or hand soldering? Does wave soldering need a pallet?
9. **Stencil:** please close the apertures of the unfitted parts (main 52 apertures, HMI 16 — list attached). Can you do that from the BOM/CPL, or do you need a separate paste file?
10. PS1 (IRM-10-5) must be fitted **after** our SELV test. Can you leave PS1 unfitted and ship the parts separately?
11. Inspection: IPC-A-610 Class 2 overall, and Class 3 barrel fill on the mains-side THT joints (J1, K1–K4, PS1, RV1). Can you do it, and do you have AOI/X-ray for the bottom side?
12. Will you **buy PS1 only with the TÜV EN 61558 label** (or a date code we accept) and send a photo of the label?
13. Will you accept Wi-Fi variant BOM/CPL files (`main_bom_wifi.csv`, `main_cpl_wifi.csv`) without the LAN group?
14. Lead time and price for 5 assembled units + 10 bare boards, and part substitution — no substitution without our written approval.

## B. Independent assessor (electrical safety)
1. **Product standard** for a DIN-rail controller in a consumer unit, 230 VAC, 4 relays switching contactor coils: EN 60730-1, EN 60669-2-1, or another? Which edition?
2. **OVC** for the installation (OVC III in the consumer unit?) and **PD** inside the enclosure (PD2?). Material group?
3. Is the MAINS ↔ SELV layout (≥ 8.5 mm on every layer, CAD screening) acceptable for **building 5 EVT units**? Please review before we order PCBs.
4. PS1: CB DE 2-043198 (IEC 61558-1:2017 / -2-16:2021, IRM-10-x, 5 factories) — is the certificate enough, or do you need report **CN244P0C 001** to confirm OVC III and the conditions of acceptability?
5. Relays G5NB-1A4-EL-HA: the datasheet claims reinforced 6.0/6.0 mm, but the project value is 6.4 mm creepage. Do you accept it, and do you need VDE 137575 (not yet held)?
6. The relay case to off-board SELV (U2, U.FL antenna, HMI harness): which evidence/test do you need (G4)?
7. The screw near the PS1 case (5.25 mm to the case, 27.48 mm to the input) — acceptable (G10)?
8. F1/F2 Schurter UMT-H T3.15 A, 1.5 kA breaking: is that enough for the prospective short-circuit current in a typical consumer unit (G14)?
9. Tests needed before **energizing in the lab** (hi-pot per unit? IR? IP20 test finger?) and before **the field pilot** (type tests: temperature rise, abnormal operation, GWT)?
10. HMI cable (1×10 PH, SELV): is the **conductor/insulation rating** under a +3V3 short (current limited by the buck/IRM-10 LPS) acceptable? Do you need a fuse or PTC?
11. GPIO2 (LED_STAT) over-current in a cable fault → GPIO damage with fail-safe consequence (relays off). Do you require a series resistor, or is it accepted for EVT?
12. Firmware-based safety functions (keep-alive + EN hardware inhibit): do you need an evaluation under EN 60730-1 Annex H (software class), and at which level?
13. Pilot at a real site with contactors + manual bypass + RCD: which **minimum conditions** are needed to allow the pilot?
