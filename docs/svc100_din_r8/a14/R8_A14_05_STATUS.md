# RD-A14-05 — A14 status, release checklist delta

| # | Item | A14 result | Status |
|---|---|---|---|
| IR-PWR-02 | LT3086 pinout | fixed, KiCad ERC/netlist 0/0 | CLOSED |
| IR-SYM-01 (new) | TPS3700 INA+/INB- swapped in baseline U4/U8 | fixed in place, ERC 0/0, parity 0/1152, DRC 0 errors | CLOSED (reviewer to confirm) |
| Symbol audit | 27 symbols vs manufacturer tables | 0 fails; 9 KiCad-library symbols not yet referenced | partly open |
| IR-PWR-03 | F2/TVS coordination | model OK in 96 cases; clearing I²t / Bourns pulse curve open | OPEN (data) |
| IR-PWR-04 | clamp response | budget corrected to 6–11 µs | OPEN (simulation/bench) |
| IR-PWR-05 | L1 | 33 µH, Isat > 1.95 A; FNR8040S330MT proposed | proposal |
| IR-PWR-06 | eFuse recovery | state table; recovery = 24 V power cycle | PO acceptance |
| IR-PWR-07 (new) | eFuse UVLO pin > 5 V in double fault | options listed | OPEN |
| V-7 | PTC Imax fix (45 failure cases); MAX13442E study | | OPEN |
| PCB B DRC | ESP32 EP vias 0.3 mm (CNX footprint), USB-C → HRO TYPE-C-31-M-12 | KiCad DRC re-run **pending** (Mac offline) | pending |
| E12 | antenna | options A–D, recommend WROOM-1U or U1 to left end | decision |
| BOM | integrity 0 failures, mutations 48/48 (cloud); BOM CSV regen for the USB change needs the new PCB B netlist (Mac) | pending |
| Cost-down | `cost_down/R8_COST_DOWN_STUDY.md` | study only | — |
| Enquiries | TI, Bourns, ADI drafts (generic, no files) | **not sent** — channel to be confirmed by PO | waiting |

Gates unchanged: Schematic Freeze, PCB fabrication, energising, 230 VAC, production tag, external upload — **NO-GO**.
