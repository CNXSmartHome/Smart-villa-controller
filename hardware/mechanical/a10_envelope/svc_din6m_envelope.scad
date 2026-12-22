// RD-A10-05 enclosure ENVELOPE (not a printable enclosure): DIN 43880 6M stack of PCB A + PCB B for the CNX 3D-printed housing.
// Units mm. Board outlines and B2B mapping from svc_pwr/svc_cpu.kicad_pcb (A8 placement). Heights are package nominals [VERIFY vs STEP].
module_w = 6 * 17.5;      // 105 mm DIN 6M pitch width
din_h    = 90;            // DIN 43880 overall height
wall     = 2.0;           // printed wall (R4: evaluate finished part, not material name)
pcbA = [100.0, 81.5, 1.6];
pcbB = [100.0, 35.7, 1.6];
gap      = 11.0;          // B2B-1 board gap (socket 8.5 + header body 2.5)
pcbB_y0  = 23.0;          // PCB B over PCB A y 23.0..58.7 (B2B pin1 A(104.05,152.6) <-> B(104.05,129.6)), origin = PCB A top-left
botA     = 2.5;           // tallest PCB A bottom part (SMA/TBU under terminals ~2.3-2.5)
topB     = 3.3;           // tallest PCB B top part (USB-C / ESP32 module)
term_d   = 22.8;          // terminal block depth on PCB A from y 159.2 to 182.0 in board coords -> rows at board edge
term_h   = 15.0;          // two-level KEFA header + plug height [VERIFY KEFA drawing]
color("green") cube(pcbA);
color("blue") translate([0, pcbB_y0, pcbA[2] + gap]) cube(pcbB);
color("gray", 0.4) translate([0, 81.5 - term_d, pcbA[2]]) cube([100, term_d, term_h]);
color("red", 0.2) translate([0, 0, -botA]) cube([100, 81.5, botA]);
color("orange", 0.3) translate([0, pcbB_y0, pcbA[2] + gap + pcbB[2]]) cube([100, 35.7, topB]);
// required inner envelope (no walls): 100 x 81.5 x (botA + 1.6 + max(gap+1.6+topB, term_h))
inner_z = botA + pcbA[2] + max(gap + pcbB[2] + topB, term_h);
echo(str("inner envelope 100 x 81.5 x ", inner_z, " mm; outer >= ", 100 + 2*wall, " x ", 81.5 + 2*wall, " x ", inner_z + 2*wall,
         " mm; DIN 6M width ", module_w, " / height ", din_h));
