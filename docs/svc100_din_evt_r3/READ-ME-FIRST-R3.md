# SVC-100 DIN — EVT-R3 layout review package (reply to the ChatGPT R3 routing trial)

Branch `hardware/svc100-din-evt-r3` (separate from EVT-R2; R2 = commit 23fc5f6, can be restored). No tag. **NOT FOR FABRICATION. No 230 VAC.**
Main result: **the Main PCB is NOT fully routed** (174 unconnected pads after two Freerouting stages). The HMI PCB is fully routed. All copper on both boards passes native KiCad DRC with the safety rules unchanged (no clearance reduced).

## 1. Independent verification of the ChatGPT trial (native KiCad 10.0.4 DRC, rules `svc100_din_main_evt.kicad_dru`)
| Claim in READ-ME-FIRST-R3-TRIAL | Native KiCad result | Verdict |
|---|---|---|
| MAINS 9/9 nets on outer layers only | segments on F.Cu/B.Cu only; DRC 0 errors; 438 unconnected pads = SELV (MAINS connected) | confirmed |
| min MAINS-SELV 8.70054 mm | KiCad: 8.75 mm (AC_N track to TP4) creepage, 8.84 mm clearance | confirmed (geometry audit was conservative) |
| min different-MAINS 3.28531 mm (OUT1 track to J1.3) | KiCad: not below 3.38 mm for that pair; lowest routed-copper values 3.301 mm creepage (OUT2-OUT3 tracks), 3.319 mm (OUT2 track - OUT1 via), 3.351 mm (F2 COM pad - COM_F via) | 3.285 not reproduced, but **three routed gaps 3.30-3.35 mm**, i.e. at the 3.3 mm target with no margin |
| min MAINS to NPTH 9.009 mm | KiCad: 9.007 mm (F2 COM_F pad to H1) | confirmed |
| HMI 16/16 nets, 17 vias | KiCad: 0 errors, 0 unconnected, 17 vias | confirmed |
Method: a probe copy of each board with the MAINS rule limits raised (to 10/20 mm and to 9.5/4.0 mm) so that KiCad itself lists every pair with its measured distance; a positive control (raised limits produce errors) proves the rules are active on the trial file. Files: `docs/svc100_din_evt_r3/drc_chatgpt_trial_main.txt`, `drc_chatgpt_trial_hmi.txt`.

## 2. MAINS clearance fix (request 3)
MAINS re-routed with `route_mains_final.py` (EVT-R3): outer layers only, different-MAINS-net routing target raised to **3.55 mm** (edge to edge), SELV 8.7 mm, screw hole 8.7 mm. Result on the final board, measured by KiCad (`MAINS-MARGIN-PROBE-R3.txt`):
- routed MAINS copper (tracks/vias) to other MAINS nets: **min 3.59 mm** (OUT1 via to RV1 AC_N) — target 3.3 mm met with margin;
- the remaining 3.38 mm values are J1 pin-to-pin (MKDS 5.08 mm pitch, footprint geometry, unchanged since R1.2, F2/F1 rules 3.2/3.0 mm);
- MAINS to SELV: min **8.5005 mm** = the copper pours, which fill exactly to the 8.5 mm reinforced rule (pads/tracks keep >= 8.70 mm); MAINS to screw-hole edge 9.007 mm.
No safety clearance was reduced; rules file identical to EVT-R2.

## 3. RV2-RV5 and schematic/netlist equivalence (request 4)
Decision implemented in EVT-R3 (reversible via git): the on-board MOV option RV2-RV5 (DNP in every variant since R1.3, option SUPP) is **removed from the schematic, netlist, BOM and PCB**. Condition recorded: **contactor coil suppression is external** — an RC or varistor module fitted on each contactor coil (A1-A2), mandatory in the installation instructions; part selection depends on the contactor (SD-6, CHINT data not yet received) and must be confirmed by the reviewer/safety assessor. The default assembled circuit is electrically unchanged (the parts were never fitted).
Evidence: ERC 0 (master, main); assertions 169/169 (two assertions changed: no MOV on OUT1-OUT4, only RV1 on the mains); netlist diff R2->R3 = exactly RV2-RV5 removed; split check PASS (main 217, HMI 15); KiCad DRC "0 footprint errors".

## 4. Main SELV routing (request 5) — NOT COMPLETE
Method: Freerouting 2.1.0 in two stages, MAINS frozen, MAINS_ISO keep-out on all 4 layers, In1 = GND plane (via return paths), In2 = signals + +3V3 pour afterwards. Stage A = critical circuits only (buck, W5500/crystal/PHY pairs, USB, RS485, relay drivers, DI/pulse front ends, power); stage B = all nets with stage-A copper locked; stage C (narrower tracks) did not improve and was discarded.
**This is autorouter-assisted routing, not the manual routing RD-32 asks for, and it is incomplete.** KiCad: 991 track segments, 76 vias, **174 unconnected pads**, 10 starved thermals, 69 isolated pour islands, 0 clearance/creepage errors. Per-circuit status: `ROUTING-STATUS-R3.md`.
Root cause (assessment): 217 parts on 100 x 85 mm with ~42 % of the area inside the MAINS isolation map; 139 parts on B.Cu; long USB path (J5-U3 30.5 mm); W5500 area congested. An autorouter plateaus at 125-140 open connections from several starts. Completing the board needs interactive routing in KiCad, probably with a local placement pass (USB, W5500, ESP32 fan-out).

## 5. Zones and return path (request 6)
Zones filled (In1 GND solid in the SELV area, In2 +3V3, F/B GND). Return-path findings: 10 starved thermals (GND pads with too few spokes), 69 isolated islands (to remove), GND still has 12 unconnected pad reports. A return-path review per critical circuit is only meaningful after routing is complete — **open**.

## 6. HMI (request 7)
Re-routed from scratch with a high via cost: **16/16 nets, 10 vias (was 17)**: 7 GND stitching vias to the B.Cu GND pour + 3 signal vias (H_BTN, H_R3, H_R4). KiCad: 0 errors, 0 unconnected, zone filled. `docs/svc100_din_evt_r3/r3_hmi_FB.png`.

## 7. DRC / ERC / DFM / mechanical (request 8)
- ERC: 0 (master, main, HMI). DRC main: 0 errors except 10 starved thermals (copper connectivity) ; HMI 0 errors. Warnings: silkscreen (292), footprint mismatch (145, explained by the R2 footprint audit), dangling tracks/vias (10).
- DFM: unchanged open items from R2 (fiducials, silkscreen, panel, THT keep-out for 58 bottom parts, 42 land-pattern rows, PCBA quotes, maker stack-up/impedance).
- Mechanical: placement identical to EVT-R2 except RV2-RV5 removed (removal cannot create interference); EVT-R2 enclosure check (no interference) still applies. Not re-run.

## 8. Not done / next
Full Main routing (manual), GND/thermal clean-up, critical-circuit return-path review, manufacturer stack-up + Ethernet impedance, DFM items, independent safety review (SD-2A, SD-1, SD-6, external suppressor confirmation). Fabrication and 230 VAC: NO-GO.
