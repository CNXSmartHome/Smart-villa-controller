"""Regression tests for tools/bom_integrity.py (EVT-R7H RD-190). Run: python3 -m unittest tests/hw/test_bom_integrity.py"""
import os, sys, tempfile, textwrap, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import bom_integrity as bi

SCH = textwrap.dedent('''
(kicad_sch (lib_symbols (symbol "Device:C" (property "Reference" "C")))
(symbol (lib_id "Device:C") (at 0 0 0) (unit 1) (in_bom yes) (on_board yes) (dnp no)
 (property "Reference" "C4" (at 0 0 0)) (property "Value" "100nF" (at 0 0 0)) (property "Footprint" "lib:C_0603" (at 0 0 0)) (property "MPN" "X" (at 0 0 0))
 (instances (project "p" (path "/a" (reference "C4") (unit 1)))))
(symbol (lib_id "Device:C") (at 0 0 0) (unit 1) (in_bom yes) (on_board yes) (dnp no)
 (property "Reference" "C7" (at 0 0 0)) (property "Value" "100nF" (at 0 0 0)) (property "Footprint" "lib:C_0603" (at 0 0 0)) (property "MPN" "X" (at 0 0 0))
 (instances (project "p" (path "/a" (reference "C7") (unit 1)))))
(symbol (lib_id "Device:C") (at 0 0 0) (unit 1) (in_bom yes) (on_board yes) (dnp yes)
 (property "Reference" "C25" (at 0 0 0)) (property "Value" "100nF" (at 0 0 0)) (property "Footprint" "lib:C_0603" (at 0 0 0)) (property "MPN" "X" (at 0 0 0))
 (instances (project "p" (path "/a" (reference "C25") (unit 1)))))
)''')
def pcb(dnp_refs):
    fp = []
    for r in ('C4', 'C7', 'C25'):
        attr = 'smd dnp' if r in dnp_refs else 'smd'
        fp.append(f'(footprint "lib:C_0603" (layer "F.Cu") (at 0 0) (property "Reference" "{r}" (at 0 0 0)) (property "Value" "100nF" (at 0 0 0)) (attr {attr}))')
    return '(kicad_pcb ' + ' '.join(fp) + ')'

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.sch = os.path.join(self.d, 'a.kicad_sch'); open(self.sch, 'w').write(SCH)
        self.pcb = os.path.join(self.d, 'a.kicad_pcb'); open(self.pcb, 'w').write(pcb({'C25'}))
    def bom(self, text):
        p = os.path.join(self.d, 'b.csv'); open(p, 'w').write(textwrap.dedent(text).lstrip()); return bi.read_bom(p)
    def run_check(self, bom, **kw):
        return bi.check(bi.read_schematic(self.sch), bi.read_pcb(self.pcb), None, [('bom', bom)], **kw)[0]

    def test_r7f_artifact_one_dnp_marks_whole_group(self):
        # The R7F failure: one DNP member (C25) made the grouped line read "DNP".
        e = self.run_check(self.bom('''
            "Reference","Value","DNP"
            "C4,C7,C25","100nF","DNP"
            '''))
        self.assertTrue(any('MIXED GROUP' in x and 'C4' in x and 'C7' in x for x in e), e)

    def test_correct_grouping_passes(self):
        e = self.run_check(self.bom('''
            "Reference","Value","DNP"
            "C4,C7","100nF",""
            "C25","100nF","DNP"
            '''))
        self.assertEqual(e, [])

    def test_fit_group_containing_dnp_is_flagged(self):
        e = self.run_check(self.bom('''
            "Reference","Value","DNP"
            "C4,C7,C25","100nF",""
            '''))
        self.assertTrue(any('contains DNP refs C25' in x for x in e), e)

    def test_must_fit_bootstrap(self):
        e = self.run_check(self.bom('''
            "Reference","Value","DNP"
            "C4,C7","100nF",""
            "C25","100nF","DNP"
            '''), must_fit=['C4'], variants={'wifi': (['C4'], None)})
        self.assertTrue(any('must-fit C4 is DNP' in x for x in e), e)

    def test_missing_ref_and_range_expansion(self):
        e = self.run_check(self.bom('''
            "Reference","Value","DNP"
            "C4","100nF",""
            "C25","100nF","DNP"
            '''))
        self.assertTrue(any('C7 missing from BOM' in x for x in e), e)
        self.assertEqual(bi.expand_refs('C10-C12,R5'), ['C10', 'C11', 'C12', 'R5'])

    def test_schematic_pcb_dnp_mismatch(self):
        open(self.pcb, 'w').write(pcb(set()))
        e = bi.check(bi.read_schematic(self.sch), bi.read_pcb(self.pcb))[0]
        self.assertTrue(any('C25: DNP schematic=True PCB=False' in x for x in e), e)

    def test_variant_cpl(self):
        # RD-194: Wi-Fi CPL without the variant's extra-DNP parts must pass only when checked against that variant.
        S, P = bi.read_schematic(self.sch), bi.read_pcb(self.pcb)
        cpl = {'C4': 1}
        e = bi.check(S, P, cpl)[0]
        self.assertTrue(any('C7: fitted, missing in CPL' in x for x in e), e)
        self.assertEqual(bi.check(S, P, cpl, cpl_extra_dnp=['C7'])[0], [])
        e = bi.check(S, P, {'C4': 1, 'C7': 1}, cpl_extra_dnp=['C7'])[0]
        self.assertTrue(any('C7: in CPL but DNP' in x for x in e), e)

if __name__ == '__main__':
    unittest.main()
