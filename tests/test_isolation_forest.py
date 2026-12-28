"""Fixed-seed synthetic tests, independent of the compressor dataset."""
from pathlib import Path
import tempfile
import unittest

import joblib
import numpy as np
import pandas as pd

from src import isolation_forest as iso


class ForestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names = ["TP2", "H1"]
        cls.params = dict(iso.PARAMS, n_estimators=32, max_samples=64, n_jobs=1)
        cls.train = pd.DataFrame(np.random.default_rng(42).normal(size=(256,2)), columns=cls.names)
        cls.model = iso.fit(cls.train, cls.params)

    def setUp(self):
        self.x = self.train.iloc[:10].copy()
        self.x.insert(0, "segment_id", 1)
        self.x.insert(0, "timestamp", pd.date_range("2020", periods=10, freq="10s"))
        self.x.index = range(10,20)

    def run_score(self):
        return iso.score(self.model, self.x, "example")

    def test_order(self):
        with self.assertRaises(ValueError):
            iso.score(self.model, self.x[iso.META+self.names[::-1]], "x")

    def test_missing_column(self):
        with self.assertRaises(ValueError):
            iso.score(self.model, self.x.drop(columns="H1"), "x")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            iso.validate_schema(self.x, ["TP2","TP2"])

    def test_extra(self):
        with self.assertRaises(ValueError):
            iso.score(self.model, self.x.assign(extra=0), "x")

    def test_invalid_analog(self):
        self.x.loc[10,"H1"] = 1e100
        self.assertFalse(iso.valid_rows(self.x, self.names).iloc[0])

    def test_bad_bits(self):
        x = self.x.assign(COMP=0.)
        x.loc[10,"COMP"] = .5
        self.assertFalse(iso.valid_rows(x, self.names+["COMP"]).iloc[0])

    def test_nan(self):
        self.x.iloc[0,-1] = np.nan
        self.assertTrue(pd.isna(self.run_score().anomaly_score.iloc[0]))

    def test_infinite(self):
        self.x.iloc[0,-1] = np.inf
        self.assertEqual(self.run_score().scoring_status.iloc[0], "unscorable")

    def test_reference(self):
        x = self.x.assign(failure_label=0, failure_within_24h=0)
        x.loc[10,"failure_label"] = 1
        x.loc[11,"failure_within_24h"] = 1
        x.loc[12,"H1"] = np.nan
        self.assertEqual(list(iso.reference(x, self.names).index), list(range(13,20)))

    def forbidden(self, name):
        with self.assertRaises(ValueError):
            iso.validate_schema(self.x.assign(**{name:0}), self.names+[name])

    def test_targets(self):
        for c in iso.LABELS:
            self.forbidden(c)

    def test_event(self):
        self.forbidden("failure_event_id")

    def test_metadata(self):
        for c in iso.META:
            self.forbidden(c)

    def test_direction(self):
        np.testing.assert_allclose(self.run_score().anomaly_score,
                                   -self.model.score_samples(self.x[self.names]), rtol=1e-12)

    def test_population_ranking(self):
        extreme = self.x.assign(TP2=100., H1=-100.)
        self.assertGreater(iso.score(self.model,extreme,"x").anomaly_score.median(),
                           self.run_score().anomaly_score.median())

    def test_repeat_fit(self):
        other = iso.fit(self.train, self.params)
        np.testing.assert_array_equal(other.score_samples(self.train), self.model.score_samples(self.train))

    def test_repeat_score(self):
        pd.testing.assert_frame_equal(self.run_score(), self.run_score())

    def test_frozen(self):
        before = joblib.hash(self.model)
        self.run_score()
        self.assertEqual(before, joblib.hash(self.model))

    def test_prefix(self):
        pd.testing.assert_frame_equal(self.run_score().iloc[:4],iso.score(self.model,self.x.iloc[:4],"example"))

    def test_future(self):
        before = self.run_score().iloc[:5]
        self.x.iloc[5:,-1] = 1000
        pd.testing.assert_frame_equal(before, self.run_score().iloc[:5])

    def test_label_independence(self):
        x = self.x.assign(failure_label=1,failure_within_24h=1)
        pd.testing.assert_frame_equal(self.run_score(),iso.score(self.model,x[iso.META+self.names],"example"))

    def test_alignment(self):
        pd.testing.assert_frame_equal(self.run_score()[iso.META],self.x[iso.META])

    def test_immutable_input(self):
        copy = self.x.copy()
        self.run_score()
        pd.testing.assert_frame_equal(self.x,copy)

    def test_unscorable_rows(self):
        self.x["TP2"] = np.nan
        self.assertEqual(self.run_score().anomaly_score.isna().sum(), len(self.x))

    def test_strict(self):
        self.assertEqual(iso.decisions(pd.Series([.4,.5,.6,np.nan]),.5).tolist(),[False,False,True,False])

    def config(self):
        return dict(features=self.names,schema_sha256=iso.schema_id(self.names),threshold=.5,
                    actual_max_samples=64,trees=32,parameters=self.model.get_params())

    def test_schema_hash(self):
        config = self.config()
        config["schema_sha256"] = iso.schema_id(self.names[::-1])
        with self.assertRaises(ValueError):
            iso.validate_config(self.model,config)

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"synthetic.joblib"
            joblib.dump(self.model,path)
            cfg = dict(self.config(),artifact_sha256=iso.checksum(path))
            model = iso.load_trusted(path,cfg)
            pd.testing.assert_frame_equal(self.run_score(),iso.score(model,self.x,"example"))

    def test_budget_ties(self):
        self.assertEqual(iso.budget([1,2,2,3,3],3),(2.,2))
        self.assertEqual(iso.budget([1,2,2,3,3],1),(3.,0))
