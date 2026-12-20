# RD-167 — F1 insulation verification on the CAD built from the real R7E PCBs

**Status: CAD screening only.** No physical measurement, no hi-pot, no test-finger probe, no assessor decision yet.

## 1. CAD rebuilt from the R7E PCB files (`gen_case_evt_r7e.py`)

| Change from R7D | Source |
|---|---|
| Part positions from the R7E main PCB (`positions_r7e.json`). Only J9 moved: KiCad (141.0, 93.0) → (146.6, 92.4) | R7E board, before the RD-171 storage normalisation; absolute geometry is identical |
| J9 = Amphenol 20021511-00016T4LF shroud 16.46 × 5.1 × 5.4 mm; centre at mech (47.235, −14.345) | R7E footprint |
| Adapter from the R7E adapter PCB: underside z 34.50 (R7D concept 34.0), top z 53.70, header rows z 38.135 / 36.865, header centre z 37.50; shroud on the B side towards −x | adapter board coordinates (y = X − 115.4, z = PIN1_Z − (Y − 103)) |
| Mated IDC socket envelopes (5.0 mm above each shroud; P/N to confirm) | estimate, conservative |
| LAN bracket: window 0.8 mm around the adapter shroud; **retention** — two bars 0.5 mm behind the adapter socket, ribbon passes between them | new |
| J9 **hold-down ledge** from the cover side wall, 0.8 mm above the J9 socket, clear of the ribbon; 0.5 mm relief pocket in the side wall beside J9 (wall 2.0 → 1.5 mm locally, the same method as the R7C J1 pocket) | new |
| Ribbon route kept ≥ 9.6 mm lateral from the relay cases (strict PASS) | new |
| RD-169 FPC cable clips on the nose wall | new |

Variants run: T2 + FPC (with export), T2 + SMA, T3 + FPC. **No interference in any variant.**

## 2. T2 LAN items: all strict PASS

Values are worst case, after tolerance. Two criteria:
- **Strict:** ≥ 8.5 mm to any MAINS housing and pins, with no credit for any housing.
- **Level-C:** ≥ 8.5 mm to the live half of the housing and to the pins.

| Item | Housing (strict) | Live half | Pins | Strict | Level-C | R7D T2 housing |
|---|---|---|---|---|---|---|
| LAN WIZ850io | 15.58 | 15.48 | 26.26 | PASS | PASS | 15.58 |
| LAN adapter | 9.60 | 9.60 | 23.40 | PASS | PASS | 9.10 |
| Adapter J1 (shroud) | 10.05 | 10.05 | 23.85 | PASS | PASS | 10.30 |
| J1 IDC socket | 9.85 | 9.85 | 23.65 | PASS | PASS | 9.80 |
| LAN bracket | 10.00 | 10.00 | 22.12 | PASS | PASS | 11.72 |
| LAN ribbon | 10.27 | 13.75 | 27.01 | PASS | PASS | 11.92 |
| J9 IDC socket | 22.74 | 25.87 | 27.32 | PASS | PASS | 19.23 |
| J9 (on board) | 22.97 | 26.18 | 27.35 | PASS | PASS | 19.91 |

The ribbon's ±3 mm movement envelope comes to 7.55 mm from the K4 case (16.15 mm from the live half). The ribbon must therefore be dressed against the bracket during assembly; this goes into the work instruction.

**Result: T2 passes the strict criterion on CAD for every LAN item, so T3 is not needed.** T3 + FPC was still run as a control; it shows the same non-LAN results.

## 3. Items that do not depend on T2/T3: per-item assessment

None of these is fixed by T3. None is closed by quoting the relay certificate or the PS1 certificate.

| Item | Strict (housing) | Live half | Pins | Nearest point, nominal | Assessment |
|---|---|---|---|---|---|
| **J6** (JST PH 10-pin, HMI) | 1.35 → K4 case | 11.60 | 12.88 | J6 (21.2, −5.05) ↔ K4 case at its **coil end** (21.2, −3.4), z 9.1 | J6 faces the coil (SELV) end of K4. The contact pins leave the base 12.9 mm away. The relay is **sealed (RT III)**, so there is no air path through the case; an external path must start at the contact pins (≥ 12.88 mm). **Open:** can the sealed case be credited? → assessor (RD-168 M4). If not: add a ≥ 0.4 mm insulating barrier (e.g. Formex/PC V-0) between the K4 coil end and J6, or rotate/move J6 (SELV-only PCB change) |
| **HMI harness** | 1.34 → K4 case | 11.55 | 13.65 | harness at (21.75, −5.0, z 17.6) ↔ K4 case top, coil end | same geometry as J6; the wire insulation could add credit if a 300 V-rated wire (e.g. UL1061/1007) is specified. **Open → assessor** |
| **U2** (ESP32 module, metal shield = GND) | 3.50 → K2 case | 13.75 | 15.00 | U2 edge (1.08, −7.2) ↔ K2 case coil end (1.08, −3.4) | same principle (coil end, sealed case). **Open → assessor** |
| **U.FL / antenna cable** (FPC and SMA) | 5.30 → K4 case | 15.55 | 17.38 | cable at (16, −9, 13) ↔ K4 coil end (16, −3.4, 13) | cable jacket is not credited. Could be re-routed higher once the FPC is fixed by the clips; first segment from the U.FL is fixed by U2. **Open → assessor**; an alternative route is to be checked on the EVT assembly |
| **screw2** (M3 × 14, accessible from the back) | 5.25 → PS1 case | 27.48 | 45.05 | screw at (−45, −34.5) ↔ PS1 case at its **DC-output end** (−45, −28.75) | PS1 is a fully encapsulated Class II module; the AC pins are 27.5 mm away. Crediting the encapsulation is the assessor's decision (RD-168 M10). If not credited: plastic screw, or an insulating cap on the screw head |
| **BT1** (holder, **DNP in EVT-1**) | 1.40 → PS1 | 1.40 | 12.30 | holder under the PS1 input half | **Not applicable to EVT-1**, because the holder is not fitted (RD-170). The bare pads are ≥ 11.78 mm from MAINS copper. The future RTC variant must move BT1 |

## 4. Mechanical fit (worst case)

| Pair | Nominal | Worst | Comment |
|---|---|---|---|
| J9 IDC socket / cover side wall | 0.95 | 0.29 | with the 0.5 mm relief pocket (without it: −0.19) |
| J9 IDC socket / hold-down ledge | 0.80 | 0.10 | retention clearance; contact under tolerance is acceptable for a hold-down |
| Adapter J1 socket / bracket retainer bars | 0.50 | 0.20 | retention clearance |
| Adapter J1 shroud / bracket window | 0.77 | 0.47 | |
| USB-C overmold / cover | 0.77 | 0.07 | unchanged from R7D (tight; check on the print) |
| Antenna cable / cable clips | 0.10 | −0.20 | **intended grip**: the model cable is Ø1.6, the real cable Ø1.13 in a Ø1.8 bore (0.33 mm radial play) |

Assembly: the ribbon is 62.5 mm closed and 79.2 mm with the cover lifted 30 mm, so a ~80 mm ribbon is needed. The antenna cable is 75.1 / 95.4 mm against the Molex 100 mm cable, which is tight (RD-169).

## 5. Conclusion

- **T2:** CAD screening PASS (strict) for every LAN item. T3 is not required.
- **J6, HMI harness, U2, U.FL cable, screw2:** strict FAIL / Level-C PASS. These are **open**, with an independent assessor decision required (RD-168 M4/M10); mitigations are listed per item.
- **BT1:** not fitted in EVT-1.
- Physical verification (hi-pot, creepage on the real parts, test finger) is still required. 230 VAC remains NO-GO.

Files: `hardware/enclosure/svc100_din_evt/r7e/` (script, eval JSONs, logs, assembly STEP T2_FPC, print STL/STEP).
