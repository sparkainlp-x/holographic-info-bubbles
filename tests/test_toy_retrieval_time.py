# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from toy_retrieval_time import COUNTS, TOTAL, simulate


class TestToyRetrievalTime(unittest.TestCase):
    def test_counts_sum_to_327(self):
        self.assertEqual(TOTAL, 327)
        self.assertEqual(len(COUNTS), 10)

    def test_route_ordering(self):
        routes = simulate()
        self.assertLess(routes["voice"].mean(), routes["bubbles"].mean())
        self.assertLess(routes["bubbles"].mean(), routes["flat"].mean())

    def test_means_near_documented_model(self):
        routes = simulate()
        self.assertAlmostEqual(routes["flat"].mean(), 74.5, delta=3.0)
        self.assertAlmostEqual(routes["bubbles"].mean(), 20.9, delta=2.0)
        self.assertAlmostEqual(routes["voice"].mean(), 7.9, delta=1.0)

    def test_deterministic_seed(self):
        a = simulate()["flat"].mean()
        b = simulate()["flat"].mean()
        self.assertEqual(a, b)

    def test_all_times_positive(self):
        for t in simulate().values():
            self.assertTrue((t > 0).all())


if __name__ == "__main__":
    unittest.main()
