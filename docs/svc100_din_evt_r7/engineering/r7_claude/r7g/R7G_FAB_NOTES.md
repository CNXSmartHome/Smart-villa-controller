# R7G fabrication and assembly notes — ENGINEERING REVIEW, NOT FOR FABRICATION

## Main board (6 layers)
1. Stack-up and finished thickness as in the Gerber job file (about 1.54 mm). Copper per the job file. FR-4, Tg ≥ 150 °C, CTI ≥ 175 (PLC 3) or better. **Note:** the insulation assessment assumes material group IIIa on the PCB. Do not substitute a laminate with a lower CTI.
2. IPC-6012 Class 2. Finished-hole tolerance PTH ±0.08 mm, NPTH ±0.05 mm. RV1 holes 1.10 mm finished.
3. Minimum track/space 0.16/0.20 mm; minimum via drill 0.20 mm; no via filling required.
4. **Do not apply any DFM auto-edits** (copper thieving, teardrops, clearance "optimisation", slot changes) in the MAINS area or between MAINS and SELV. Report any DFM finding back instead.
5. Solder mask both sides, colour per order. Silkscreen white. Surface finish ENIG or HASL-LF.
6. Panel: 5 mm rails on the long sides, 3 fiducials per side, 4 × Ø2.0 tooling holes, tab-route with mouse-bites. No V-score. No tab within 3 mm of J5.
7. Electrical test 100 %.

## Assembly
1. Reflow the bottom side first (90 SMD), then the top side (63 SMD).
2. THT by selective soldering: J1–J3, J5 shell, J6, J9, JP1, K1–K4, PS1, RV1. No open wave.
3. Place nothing on DNP refs (BT1, U5, C25, D39; HMI J8). Check DNP against the BOM DNP column, not a grouped BOM line.
4. Bottom-side rotation: KiCad CPL convention (bottom viewed from top). First-article pin-1 check of the polarised bottom parts listed in RD-181 §3.
5. PS1 label must show the EN 61558 certification mark (Mean Well PCN, Suzhou plant). Record the lot/date code.
6. Relays: Omron G5NB-1A4-EL-HA DC5 only. No alternate without assessor approval (VDE model list).
7. JP1 shunt fitted (RS-485 termination on) unless the order says otherwise.
8. No conformal coating unless specified (the insulation assessment does not credit coating).

## LAN adapter / HMI (2 layers)
Standard 1.6 mm FR-4, IPC Class 2. HMI J7 hand-soldered on the back side; follow the silk key.
