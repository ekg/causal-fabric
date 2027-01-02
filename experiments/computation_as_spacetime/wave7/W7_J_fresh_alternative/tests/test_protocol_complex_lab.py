"""Stdlib-only test wrapper for the W7-J protocol-complex lab."""

import contextlib
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LAB_DIR = os.path.dirname(HERE)
if LAB_DIR not in sys.path:
    sys.path.insert(0, LAB_DIR)

import protocol_complex_lab as lab  # noqa: E402


class TestW7JProtocolComplexLab(unittest.TestCase):
    def test_full_lab_runs_and_passes(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = lab.main()
        out = buf.getvalue()
        self.assertEqual(rc, 0, out)
        self.assertIn("ALL CHECKS PASSED", out)
        self.assertIn("consensus carried maps=0/16", out)
        self.assertIn("quasi carried maps=3/16", out)
        self.assertIn("2-set agreement carried maps=0/1728", out)
        self.assertIn("same-full-edge tasks: A=0/4, B=1/4", out)

    def test_chromatic_subdivision_of_triangle(self):
        P, Q, R = 0, 1, 2
        T = ((P, 0), (Q, 1), (R, 2))
        C = lab.chromatic_subdivision([T])
        betti, f = lab.betti_numbers(C)
        self.assertEqual(f, {0: 12, 1: 24, 2: 13})
        self.assertEqual(betti, {0: 1, 1: 0, 2: 0})
        self.assertEqual(len(lab.connected_components(C)), 1)

    def test_homology_of_output_2set_agreement(self):
        O = lab.output_2set_agreement_3proc()
        betti, f = lab.betti_numbers(O)
        self.assertEqual(f, {0: 9, 1: 27, 2: 21})
        self.assertEqual(betti, {0: 1, 1: 1, 2: 3})
        gamma = lab.oriented_walk_chain(
            [(0, 0), (1, 1), (2, 2), (0, 0)])
        self.assertTrue(lab.is_cycle(O, gamma))
        is_bdry, _ = lab.is_boundary(O, 1, gamma)
        self.assertFalse(is_bdry)


if __name__ == "__main__":
    unittest.main()
