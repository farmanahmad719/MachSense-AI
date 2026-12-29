"""Pure synthetic weighting checks."""
import unittest
import pandas as pd
from scripts.imbalance_strategy import weights, from_labels, event_weights


class WeightTests(unittest.TestCase):
    def test_known_ratio(self):
        self.assertEqual(weights(90, 10), (100/180, 5, 9))

    def test_equal(self):
        self.assertEqual(weights(3, 3), (1, 1, 1))

    def test_mass_and_ratio(self):
        for n, p in [(10000, 1), (3, 10), (11, 13)]:
            w0, w1, ratio = weights(n, p)
            self.assertAlmostEqual(n*w0, (n+p)/2)
            self.assertAlmostEqual(p*w1, (n+p)/2)
            self.assertAlmostEqual(w1/w0, ratio)

    def test_missing(self):
        self.assertEqual(from_labels([0, 1, None, pd.NA, float('nan')]), weights(1,1))

    def test_nullable(self):
        self.assertEqual(from_labels(pd.Series([0,0,1,None], dtype='Int8')), weights(2,1))

    def test_invalid(self):
        for bad in [-1, 2, 0.1, '1', float('inf')]:
            with self.assertRaises(ValueError):
                from_labels([0,1,bad])

    def test_no_support(self):
        for data in [[], [pd.NA], [0,None], [1,1]]:
            with self.assertRaises(ValueError):
                from_labels(data)

    def test_invalid_count(self):
        for n in [0, -1, 1.5, True, None]:
            with self.assertRaises(ValueError):
                weights(n,1)

    def test_event_mass(self):
        w = event_weights(80, {'a':5,'b':15})
        self.assertAlmostEqual(5*w['a'], 25)
        self.assertAlmostEqual(15*w['b'], 25)

    def test_single_event(self):
        self.assertEqual(event_weights(90, {'a':10})['a'], weights(90,10)[1])

    def test_empty_event(self):
        for counts in [{}, {'a':0,'b':4}]:
            with self.assertRaises(ValueError):
                event_weights(8, counts)

    def test_filter_changes_weights(self):
        self.assertEqual(from_labels([0,0,1,1])[-1],1)
        self.assertEqual(from_labels([0,0,1])[-1],2)
