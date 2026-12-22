// RD-A10-05 enclosure ENVELOPE (not a printable enclosure): DIN 43880 6M stack of PCB A + PCB B for the CNX 3D-printed housing.
// Units mm. Board outlines and B2B mapping from svc_pwr/svc_cpu.kicad_pcb (A8 placement). Heights are package nominals [VERIFY vs STEP].
module_w = 6 * 17.5;      // 105 mm DIN 6M pitch width
din_h    = 90;            // DIN 43880 overall height
wall     = 2.0;           // printed wall (R4: evaluate finished part, not material name)
cavity_w = 100.0;          // inner cavity width (A10)
board_w  = 99.0;           // RD-A12-05: PCB width 99 mm (reviewer accepted for layout; 98.5 mm evaluated)
pcbA = [board_w, 81.5, 1.6];
pcbB = [board_w, 35.7, 1.6];
gap      = 11.0;          // B2B-1 board gap (socket 8.5 + header body 2.5)
pcbB_y0  = 23.0;          // PCB B over PCB A y 23.0..58.7 (B2B pin1 A(104.05,152.6) <-> B(104.05,129.6)), origin = PCB A top-left
botA     = 2.5;           // tallest PCB A bottom part (SMA/TBU under terminals ~2.3-2.5)
topB     = 3.3;           // tallest PCB B top part (USB-C / ESP32 module)
term_d   = 22.8;          // terminal block depth on PCB A from y 159.2 to 182.0 in board coords -> rows at board edge
term_h   = 15.0;          // two-level KEFA header + plug height [VERIFY KEFA drawing]
bx = (cavity_w - board_w) / 2;   // nominal clearance per side 0.5 mm
translate([bx, 0, 0]) {
color("green") cube(pcbA);
color("blue") translate([0, pcbB_y0, pcbA[2] + gap]) cube(pcbB);
color("gray", 0.4) translate([0, 81.5 - term_d, pcbA[2]]) cube([board_w, term_d, term_h]);
color("red", 0.2) translate([0, 0, -botA]) cube([board_w, 81.5, botA]);
color("orange", 0.3) translate([0, pcbB_y0, pcbA[2] + gap + pcbB[2]]) cube([board_w, 35.7, topB]);
}
// required inner envelope (no walls): cavity 100 x 81.5 (board 99 mm, A12-05) x (botA + 1.6 + max(gap+1.6+topB, term_h))
inner_z = botA + pcbA[2] + max(gap + pcbB[2] + topB, term_h);
echo(str("board ", board_w, " in cavity ", cavity_w, "; inner envelope ", cavity_w, " x 81.5 x ", inner_z, " mm; outer >= ", cavity_w + 2*wall, " x ", 81.5 + 2*wall, " x ", inner_z + 2*wall,
         " mm; DIN 6M width ", module_w, " / height ", din_h));
