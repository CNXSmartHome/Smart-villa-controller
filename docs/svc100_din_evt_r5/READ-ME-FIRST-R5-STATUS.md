# SVC-100 DIN EVT-R5 - implementation status (interim, not a release)

Branch `hardware/svc100-din-evt-r5` from 88a755d. No tag. PCB fabrication and 230 VAC: NO-GO.

| Decision | Status | Evidence |
|---|---|---|
| RD-49 corrections | PSU_SENSE recomputed with R5: 3.012 V nominal; worst-case GPIO39 margin +0.21 V at VDD 3.6 V; brown-out edge not guaranteed -> firmware ADC threshold recommended; timing redone; 5 evaluation items analysed, all still M | POWER-SEQUENCING-BACKFEED-R5.md, psu_sense_calc.py, PSU-SENSE-CALC-R5.txt |
| RD-50 baseline | New EXPECTED-PIN-NETS.csv (563 rows) from the native master netlist. Against the R4 baseline: 36 differences, all on approved refs/pins (J9 1-16, R121.1, U18, C63, R124-R127), 0 unexpected, 0 refs removed. Native netlist vs new baseline: 0 differences | EXPECTED-BASELINE-DIFF-R4-to-R4b.txt |
| RD-52 | 2-layer project moved to hardware/kicad/archive/svc100_din_main_evt_2L_costdown_study (ARCHIVED.md). Stack-up documented (JLC04161H-7628); order-specific confirmation M | STACKUP-R5.md |
| RD-53 SELV re-placement | NOT STARTED in this step | - |
| RD-54 full 4-layer routing (116 links) | NOT DONE | - |
| RD-51 adapter PCB / bracket / RJ45 opening / blanking insert / enclosure STEP | NOT DONE: header pitch, RJ45 height, insertion force and retention need a physical WIZ850io (M) | - |

SD-1, SD-2A, SD-2B, SD-6 and external contactor suppression: OPEN.
