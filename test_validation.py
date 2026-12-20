import unittest
from btts_market.validation import split_chronologically, assert_no_overlap

class TestValidation(unittest.TestCase):
    def test_chronological_split(self):
        rows = [{"date": f"2020-01-0{i}", "id": i} for i in range(1, 11)]
        a, b = split_chronologically(rows, discovery_fraction=.7)
        self.assertEqual(len(a), 7)
        self.assertEqual(len(b), 3)
        self.assertLess(a[-1]["date"], b[0]["date"])

    def test_overlap(self):
        a = [{"date":"2020-01-01","league":"A","season":"20","home":"X","away":"Y"}]
        self.assertTrue(assert_no_overlap(a, []))
        with self.assertRaises(ValueError):
            assert_no_overlap(a, a)

if __name__ == "__main__":
    unittest.main()
