import unittest
import pandas as pd
import numpy as np
from scripts.forecast_features import features, aligned, validate, SETS, EXTRA, RAW


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.d=pd.DataFrame({n:np.arange(20,dtype=float) for n in RAW})
        self.d['timestamp']=pd.date_range('2020-03-01',periods=20,freq='10s')
        self.d['segment_id']=1

    def test_future_invariance(self):
        expected=features(self.d.iloc[:12])[0]
        self.d.loc[12:,RAW]=-999
        pd.testing.assert_frame_equal(features(self.d)[0].iloc[:12],expected,check_exact=True)

    def test_formula(self):
        x=features(self.d)[0]
        self.assertTrue(x[EXTRA].iloc[:6].isna().all().all())
        self.assertEqual(x.loc[6,EXTRA].tolist(),[0,3,6,0,3,6])

    def test_segment(self):
        self.d.loc[8:,'segment_id']=2
        self.assertTrue(features(self.d)[0][EXTRA].iloc[8:14].isna().all().all())

    def test_gap(self):
        self.d.loc[8:,'timestamp']+=pd.Timedelta(seconds=11)
        self.assertTrue(features(self.d)[0][EXTRA].iloc[8:14].isna().all().all())

    def test_exact_gap_limit(self):
        self.d.loc[8:,'timestamp']+=pd.Timedelta(seconds=10)
        self.assertTrue(features(self.d)[0][EXTRA].iloc[8].notna().all())

    def test_fold_reset(self):
        self.assertTrue(features(self.d.iloc[8:])[0][EXTRA].iloc[:6].isna().all().all())

    def test_missing(self):
        self.d.loc[3,'TP2']=np.inf
        x=features(self.d)[0]
        self.assertTrue(x.TP2_mean7.iloc[3:10].isna().all())
        self.assertTrue(pd.isna(x.TP2_prior6.iloc[9]))
        self.assertTrue(np.isfinite(x.TP2_mean7.iloc[10]))

    def test_keys(self):
        for key in ['timestamp','segment_id']:
            keys=self.d[['timestamp','segment_id']].copy()
            keys[key]=keys[key].shift()
            with self.assertRaises(ValueError): aligned(self.d,keys)

    def test_blocked(self):
        for n in ['failure_label','failure_within_6h','failure_event_id','next_failure_event_id',
                  'time_to_failure_derived','future_mean','post_event','segment_id','timestamp',
                  'dataset_split','anomaly_score','state_reference']:
            with self.assertRaises(ValueError): validate(SETS['A']+[n])

    def test_order(self):
        with self.assertRaises(ValueError): validate(RAW[::-1])
