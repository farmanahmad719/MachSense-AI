import unittest
import numpy as np
from scripts.forecast_baselines import analytical,always_negative,constant_score,prevalence


class ReferenceTests(unittest.TestCase):
    def test_silence(self):
        np.testing.assert_array_equal(always_negative(4),[0]*4)

    def test_constant(self):
        np.testing.assert_allclose(constant_score(3,1,9),[.1]*3)

    def test_empty_training(self):
        with self.assertRaises(ValueError): constant_score(3,0,0)

    def test_invalid(self):
        with self.assertRaises(ValueError): prevalence(-1,2)

    def test_analytical(self):
        x=analytical(1,9,3,7,1,2)
        self.assertEqual([x[k] for k in ['train_prevalence','accuracy','recall','specificity','f1',
            'balanced_accuracy','constant_roc_auc','constant_ap']],[.1,.7,0,1,0,.5,.5,.3])
        for k in ['precision','episode_precision','lead_seconds']:
            self.assertTrue(np.isnan(x[k]))

    def test_no_exposure(self):
        x=analytical(2,3,0,0,0,0)
        for k in ['unmatched_per_day','event_recall','accuracy','f1','constant_ap']:
            self.assertTrue(np.isnan(x[k]))

    def test_one_class(self):
        for pair in [(0,6),(3,0)]:
            x=analytical(2,3,*pair,0,1)
            self.assertTrue(np.isnan(x['constant_roc_auc']))
            self.assertTrue(np.isnan(x['balanced_accuracy']))

    def test_evaluation_independence(self):
        for p in [1,2,9]:
            self.assertEqual(analytical(1,4,p,7,1,1)['train_prevalence'],.2)
