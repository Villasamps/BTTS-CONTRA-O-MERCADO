import unittest
from btts_market.core import classify, btts_result, summarize, settle_flat_stake

class TestCore(unittest.TestCase):
    def test_btts(self):
        self.assertEqual(btts_result(1, 1), "SIM")
        self.assertEqual(btts_result(0, 2), "NAO")
        self.assertIsNone(btts_result("", 1))

    def test_favorite_and_break(self):
        r = classify(1.80, 2.10, "NAO")
        self.assertEqual(r["favorite"], "SIM")
        self.assertEqual(r["contrarian"], "NAO")
        self.assertTrue(r["break"])

    def test_reverse_favorite(self):
        r = classify(2.10, 1.80, "SIM")
        self.assertEqual(r["favorite"], "NAO")
        self.assertEqual(r["contrarian"], "SIM")
        self.assertTrue(r["break"])

    def test_tie(self):
        self.assertEqual(classify(1.9, 1.9, "SIM")["status"], "EMPATE")

    def test_invalid(self):
        self.assertIsNone(classify("", 2.0, "SIM"))
        self.assertIsNone(classify(1.0, 2.0, "SIM"))

    def test_pnl(self):
        self.assertAlmostEqual(settle_flat_stake(2.1, True, 10), 11)
        self.assertEqual(settle_flat_stake(2.1, False, 10), -10)

    def test_summary_roi_not_hit_rate(self):
        rs = [classify(1.8, 2.1, "NAO"), classify(1.8, 2.1, "SIM")]
        s = summarize(rs, 10)
        self.assertEqual(s["breaks"], 1)
        self.assertEqual(s["total_staked"], 20)
        self.assertAlmostEqual(s["net_profit"], 1)
        self.assertAlmostEqual(s["roi"], 0.05)

if __name__ == "__main__":
    unittest.main()
