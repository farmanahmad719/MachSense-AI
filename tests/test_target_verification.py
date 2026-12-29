"""Synthetic tests only. No repository data reads."""
import unittest
import pandas as pd
import numpy as np
from scripts.verify_targets import compare, lag, mismatch, reconstruct, source, TARGET


class Checks(unittest.TestCase):
    def setUp(self):
        self.t = pd.Timestamp('2020-01-01')
        self.h = pd.Timedelta('1h')
        self.events = pd.DataFrame({'start':[self.t], 'end':[self.t+self.h]})
        self.x = pd.DataFrame({'timestamp':[self.t, self.t+self.h], 'segment_id':[1,1],
                               'dataset_split':'train', 'failure_label':0, TARGET:[0,1]})

    def labels(self, offsets, hours=1, cut=10, end=10):
        return reconstruct(pd.Series([self.t+i*self.h for i in offsets]), self.events, hours,
                           self.t+cut*self.h, self.t+end*self.h)[0]

    def test_equal_count_shift(self):
        result = compare(self.x, self.x.assign(timestamp=self.x.timestamp+self.h))
        self.assertEqual((result['missing'], result['extra'], result['exact_order']), (1,1,False))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            compare(self.x, self.x.assign(timestamp=self.t))

    def test_reversed(self):
        with self.assertRaises(ValueError):
            compare(self.x, self.x.iloc[::-1])

    def test_missing_key(self):
        with self.assertRaises(ValueError):
            compare(self.x, self.x.assign(timestamp=pd.NaT))

    def test_same_times_different_payload(self):
        result = compare(self.x, self.x.assign(segment_id=2, failure_within_24h=0))
        self.assertEqual(result['segment_id_errors'], 2)
        self.assertEqual(result[TARGET+'_errors'], 1)

    def test_inclusive_horizon(self):
        for h in [1,6,12,24]:
            self.assertEqual(self.labels([-h-0.01,-h],h).tolist(), [0,1])

    def test_active_inclusive(self):
        self.assertTrue(self.labels([0,0.5,1]).isna().all())

    def test_boundary_supersedes_positive(self):
        self.assertTrue(self.labels([-1],cut=0).isna().all())

    def test_endpoint(self):
        self.assertEqual(self.labels([-1],end=0).item(),1)
        self.assertTrue(self.labels([-1],end=-0.1).isna().all())

    def test_unknown_endpoint(self):
        y,_ = reconstruct(pd.Series([self.t-self.h]),self.events,1,self.t+self.h,pd.NaT)
        self.assertTrue(y.isna().all())

    def test_nesting(self):
        self.assertEqual([self.labels([-7],h,30,30).item() for h in [1,6,12,24]],[0,0,1,1])

    def test_shorter_eligibility(self):
        self.assertEqual(self.labels([2],1).item(),0)
        self.assertTrue(self.labels([2],24).isna().all())

    def test_missing_pairs(self):
        self.assertEqual(mismatch(pd.Series([np.nan,1.]),pd.Series([np.nan,1.])),0)
        self.assertEqual(mismatch(pd.Series([np.nan,1.]),pd.Series([0.,np.nan])),2)
        self.assertEqual(mismatch(pd.Series([pd.NA],dtype='Int8'),pd.Series([0])),1)

    def test_reset_and_history(self):
        x = pd.DataFrame(dict(segment_id=[1,1,2],a=[4,5,6]))
        np.testing.assert_equal(lag(x,'a',1).to_numpy(),[np.nan,4,np.nan])
        with self.assertRaises(ValueError):
            lag(x,'a',-1)

    def test_locked(self):
        for pair in [('test','processed'),('../test','model_ready'),('train','raw')]:
            with self.assertRaises(PermissionError):
                source(*pair)
