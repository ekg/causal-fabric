import sys, unittest, json
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import w9f_lib as N

class TestW9F(unittest.TestCase):
    def test_multipartite_f2_m3(self):
        r = N.check_p1_multipartite(3, 2)
        self.assertTrue(r["ok"])
        self.assertEqual(r["codewords"], 4)
        self.assertEqual(r["N"], 6)

    def test_multipartite_f3_m2(self):
        r = N.check_p1_multipartite(2, 3)
        self.assertTrue(r["ok"])
        self.assertEqual(r["codewords"], 2)

    def test_layer_bound(self):
        for m in range(1, 11):
            self.assertEqual(N.max_nonconsecutive_layer_sum(m), 1 << (m - 1))

    def test_bridge_f3_f4(self):
        adj, bs = N.two_block_bridge_carrier(3, [0, 1])
        blocks = [list(range(bs)), list(range(bs, 2 * bs))]
        self.assertTrue(N.check_p1_carrier(adj, blocks, 3, N.rule_bridge_f3)["ok"])
        adj, bs = N.two_block_bridge_carrier(4, [0, 1])
        blocks = [list(range(bs)), list(range(bs, 2 * bs))]
        self.assertTrue(N.check_p1_carrier(adj, blocks, 4, N.rule_bridge_f3)["ok"])

    def test_f2_collision(self):
        c = N.f2_unported_collision()
        self.assertTrue(c["identical"])

    def test_tensor_stutter_exact(self):
        r = N.stutter_tensor_exact()
        self.assertIsNotNone(r["lossless_22_witness"])
        self.assertTrue(r["lossless_22_witness"]["verify"]["ok"])
        self.assertEqual(r["exact_optima"]["delta_peak"], 0)
        self.assertEqual(r["w8f_product_good"]["profile"], [4, 4])

    def test_const_stutter_grids(self):
        for (R, p, q) in [(2, 2, 1), (5, 2, 3), (7, 2, 4)]:
            self.assertTrue(N.const_stutter_exact(R, p, q)["verify_ok"])

    def test_r34_partition_scan(self):
        s = N.r34_partition_scan()
        self.assertEqual(s["partitions_type_3_4"], 35)
        self.assertEqual(s["min_cover_size_histogram"].get("3"), 2)
        self.assertEqual(sorted(s["partitions_with_min_size_3"]), [7, 25])

if __name__ == "__main__":
    unittest.main()
