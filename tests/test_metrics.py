"""Hand-computed ranking examples catch metric and calibration regressions."""
import math
import unittest

try:
    from calibrate import ranking_score
except ImportError:
    ranking_score = None


class MetricTests(unittest.TestCase):
    def test_discounted_hits_and_denominator(self):
        self.assertIsNotNone(ranking_score, 'calibration metric is not implemented')
        self.assertEqual(ranking_score(['A', 'B'], ['A', 'B']), 1)
        self.assertAlmostEqual(ranking_score(['A'], ['A', 'B']), 0.6131471928)
        self.assertAlmostEqual(ranking_score(['X', 'A'], ['A', 'B']), 0.3868528072)
        self.assertEqual(ranking_score([], ['A']), 0)

    def test_empty_weeks_and_top_ten_denominator(self):
        self.assertIsNotNone(ranking_score, 'calibration metric is not implemented')
        self.assertEqual(ranking_score([], []), 1)
        self.assertEqual(ranking_score(['X'], []), 0)
        truth = [str(i) for i in range(15)]
        self.assertEqual(ranking_score(truth[:10], truth), 1)
        self.assertAlmostEqual(ranking_score(['A', 'B', 'X', 'Y'], ['A', 'B']),
                               (1 + 1/math.log2(3)) / (1.5 + 1/math.log2(3) + 1/math.log2(5)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
