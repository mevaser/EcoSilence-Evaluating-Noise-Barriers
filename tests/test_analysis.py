import unittest
from ecosilence.analysis import analyze, holm, signed_rank
from ecosilence.sources import slide


class StatisticalTests(unittest.TestCase):
    def test_slide(self):
        r = analyze(slide())
        self.assertAlmostEqual(r["p"], 0.011836743642196265)
        self.assertEqual(
            [round(x["p"] * 32768) for x in r["pairs"]],
            [3072, 10932, 6808, 19452, 678, 8],
        )
        self.assertEqual(
            [x["channels"] for x in r["pairs"] if x["holm"] < 0.05], [[2, 3]]
        )
        self.assertAlmostEqual(r["pairs"][-1]["holm"], 0.00146484375)

    def test_ties(self):
        self.assertIsNone(analyze([[3] * 4] * 8)["p"])
        self.assertEqual(signed_rank([0] * 8), 1)
        self.assertEqual(signed_rank([1] * 8), 0.0078125)
        self.assertEqual(signed_rank([0, 1, -1]), 1)

    def test_holm(self):
        a = holm([0.04, 0.01, 0.02, 0.9])
        for x, y in zip(a, [0.08, 0.04, 0.06, 0.9]):
            self.assertAlmostEqual(x, y)

    def test_invalid(self):
        for data in [[], [[1, 2, 3]], [[1, 2, 3, float("nan")]] * 10]:
            with self.assertRaises(ValueError):
                analyze(data)
