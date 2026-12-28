"""Fixed-seed synthetic tests, independent of the compressor dataset."""
from pathlib import Path
import tempfile
import unittest

import joblib
import numpy as np
import pandas as pd

from src import isolation_forest as iso, pca_detector as pc


class PCATests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names = ["TP2", "H1"]
        cls.train = pd.DataFrame(np.random.default_rng(42).normal(size=(256,2)), columns=cls.names)
        cls.model = pc.fit(cls.train,"example")

    def setUp(self):
        self.x = self.train.iloc[:10].copy()
        self.x.insert(0, "segment_id", 1)
        self.x.insert(0, "timestamp", pd.date_range("2020", periods=10, freq="10s"))
        self.x.index = range(10,20)

    def run_score(self):
        return pc.score(self.model, self.x)

    def test_order(self):
        with self.assertRaises(ValueError):
            pc.score(self.model, self.x[iso.META+self.names[::-1]])

    def test_missing_column(self):
        with self.assertRaises(ValueError):
            pc.score(self.model, self.x.drop(columns="H1"))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            iso.validate_schema(self.x, ["TP2","TP2"])

    def test_extra(self):
        with self.assertRaises(ValueError):
            pc.score(self.model, self.x.assign(extra=0))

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
        self.assertEqual(list(pc.reference(x, self.names).index), list(range(13,20)))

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

    def test_repeat_score(self):
        pd.testing.assert_frame_equal(self.run_score(), self.run_score())

    def test_frozen(self):
        before = joblib.hash(self.model)
        self.run_score()
        self.assertEqual(before, joblib.hash(self.model))

    def test_prefix(self):
        pd.testing.assert_frame_equal(self.run_score().iloc[:4],pc.score(self.model,self.x.iloc[:4]))

    def test_future(self):
        before = self.run_score().iloc[:5]
        self.x.iloc[5:,-1] = 1000
        pd.testing.assert_frame_equal(before, self.run_score().iloc[:5])

    def test_label_independence(self):
        x = self.x.assign(failure_label=1,failure_within_24h=1)
        pd.testing.assert_frame_equal(self.run_score(),pc.score(self.model,x[iso.META+self.names]))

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

    def test_constant(self):
        with self.assertRaises(ValueError):
            pc.fit_scaler(self.train.assign(H1=5.))

    def test_training_only(self):
        expected = self.train.mean().values
        self.x.loc[:,"H1"] = 5000
        self.run_score()
        np.testing.assert_allclose(self.model["scaler"].mean_,expected)

    def test_known_scaling(self):
        s = pc.fit_scaler(pd.DataFrame({"TP2":[1.,3.],"H1":[4.,8.]}))
        np.testing.assert_array_equal(s.mean_,[2,6])
        np.testing.assert_array_equal(s.var_,[1,4])
        np.testing.assert_array_equal(s.scale_,[1,2])

    def test_center(self):
        np.testing.assert_allclose(self.model["pca"].mean_,0,atol=1e-12)

    def test_orthogonality(self):
        v = self.model["pca"].components_
        np.testing.assert_allclose(v@v.T,np.eye(2),atol=1e-12)

    def test_selection(self):
        self.assertEqual(pc.select([.5,.25,.25],.75),(2,.75,True))

    def test_unmet(self):
        self.assertEqual(pc.select([.5,.25,.25],.95),(2,.75,False))

    def test_cap(self):
        self.assertEqual(pc.select([.5,.5],1)[0],1)
        with self.assertRaises(ValueError):
            pc.details(self.model,self.train,2)

    def example(self):
        # Center (1,2), horizontal axis. Displacement (4,3).
        return pc.reconstruct(np.array([[5.,5.]]),np.array([1.,2.]),
                              np.array([[1.,0.]]),np.array([2.]))

    def test_projection(self):
        np.testing.assert_array_equal(self.example()["projection"],[[4.]])

    def test_reconstruction(self):
        np.testing.assert_array_equal(self.example()["estimate"],[[5.,2.]])

    def test_residual(self):
        np.testing.assert_array_equal(self.example()["residual"],[[0.,3.]])

    def test_spe(self):
        self.assertEqual(self.example()["spe"][0],9.)

    def test_mse(self):
        self.assertEqual(self.example()["mse"][0],4.5)

    def test_nonnegative(self):
        self.assertTrue(self.run_score().anomaly_score.ge(0).all())

    def test_additivity(self):
        d = pc.details(self.model,self.train)
        np.testing.assert_allclose(d["squared"].sum(1),d["spe"])
        np.testing.assert_allclose(d["squared"].mean(1),d["mse"])
        np.testing.assert_allclose(pc.percentages(d["squared"]).sum(1),100.)

    def test_zero(self):
        self.assertTrue(np.isnan(pc.percentages(np.zeros((1,2)))).all())

    def test_t2(self):
        self.assertEqual(self.example()["t2"][0],8.)

    def test_degenerate(self):
        z = np.array([[2.,7.]])
        r = pc.reconstruct(z,np.zeros(2),np.eye(2),np.array([2.,0.]))
        self.assertEqual(r["t2"][0],2.)
        self.assertTrue(np.isnan(pc.reconstruct(z,np.zeros(2),np.eye(2),np.zeros(2))["t2"][0]))

    def test_off_plane(self):
        model = pc.fit(pd.DataFrame({"TP2":[-1.,0.,1.],"H1":[-1.,0.,1.]}),"line")
        d = pc.details(model,pd.DataFrame({"TP2":[1.,3.],"H1":[1.,-3.]}))
        self.assertGreater(d["mse"][1],d["mse"][0])

    def test_in_plane_blind_spot(self):
        r = pc.reconstruct(np.array([[100.,100.]]),np.zeros(2),
                           np.array([[1.,1.]])/np.sqrt(2.),np.array([2.]))
        self.assertLess(r["mse"][0],1e-20)
        self.assertGreater(r["t2"][0],9000.)

    def test_repeat_fit(self):
        other = pc.fit(self.train,"example")
        pd.testing.assert_frame_equal(self.run_score(),pc.score(other,self.x))

    def test_sklearn(self):
        p = self.model["pca"]
        d = pc.details(self.model,self.train)
        t = p.transform(d["z"])
        np.testing.assert_allclose(d["projection"],t[:,:1],rtol=1e-12,atol=1e-12)
        t[:,1:] = 0
        np.testing.assert_allclose(d["estimate"],p.inverse_transform(t),rtol=1e-12,atol=1e-12)

    def config(self):
        return dict(features=self.names,schema_sha256=iso.schema_id(self.names),identifier="example",
                    threshold=.5,k=1,target=.95)

    def test_artifact_order(self):
        cfg = self.config()
        cfg["features"] = self.names[::-1]
        with self.assertRaises(ValueError):
            pc.validate_config(self.model,cfg)

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"synthetic.joblib"
            joblib.dump(self.model,path)
            cfg = dict(self.config(),artifact_sha256=iso.checksum(path))
            other = pc.load_trusted(path,cfg)
            pd.testing.assert_frame_equal(self.run_score(),pc.score(other,self.x))
