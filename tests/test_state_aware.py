"""Hand-computed examples. No dataset or trained statistics needed."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from src import state_aware as s


class StateTests(unittest.TestCase):
    def setUp(self):
        self.x = pd.DataFrame({j:[1.,3.,9.] for j in s.ANALOG})
        self.x[s.DIGITAL] = 0.
        self.x.loc[2,"MPG"] = 1.
        self.x["timestamp"] = pd.date_range("2020",periods=3,freq="10s")
        self.x["segment_id"] = 1
        self.x["failure_label"] = self.x["failure_within_24h"] = 0
        self.g = pd.DataFrame({"Mean":0., "Std":2.},index=pd.Index(s.ANALOG,name="Sensor"))
        self.table = s.fit(self.x,2,1e-6)
        self.model = s.lookup(self.table,self.g,1e-6)

    def scores(self):
        return s.score(self.x,self.model)[0]

    def test_order(self):
        self.assertEqual(s.ANALOG,"TP2 H1 DV_pressure Reservoirs Oil_temperature Motor_current".split())
        self.assertEqual(s.DIGITAL,"COMP DV_eletric Towers MPG LPS Pressure_switch".split())
        with self.assertRaises(ValueError):
            s.lookup(self.table.iloc[::-1],self.g,1e-6)

    def test_all_codes(self):
        from itertools import product
        x = pd.DataFrame(product([0,1],repeat=6),columns=s.DIGITAL)
        self.assertEqual(list(s.encode(x)),["".join(map(str,r)) for r in x.values])

    def test_leading_zero(self):
        self.assertEqual(s.encode(self.x).iloc[2],"000100")

    def invalid_bit(self,val):
        self.x.loc[0,"COMP"] = val
        self.assertTrue(pd.isna(s.encode(self.x).iloc[0]))

    def test_missing(self):
        self.invalid_bit(np.nan)

    def test_fraction(self):
        self.invalid_bit(.25)

    def test_infinity(self):
        self.invalid_bit(np.inf)

    def test_deterministic(self):
        pd.testing.assert_series_equal(s.encode(self.x),s.encode(self.x.iloc[:,::-1]))

    def test_mean(self):
        self.assertEqual(self.model["mean"][0,0],2)

    def test_population_std(self):
        self.assertEqual(self.model["std"][0,0],1)

    def test_signed_z(self):
        self.assertEqual(s.score(self.x,self.model)[1].iloc[0,0],-1)

    def test_maximum(self):
        self.x.loc[0,"TP2"] = -5
        self.assertEqual(self.scores().anomaly_score.iloc[0],7)

    def test_dominant(self):
        self.x.loc[0,"H1"] = -5
        self.assertEqual(self.scores().dominant_sensor.iloc[0],"H1")

    def test_rare(self):
        self.assertEqual(self.scores().fallback_reason.iloc[2],"rare")

    def test_unseen(self):
        self.x.loc[0,"COMP"] = 1
        self.assertEqual(self.scores().fallback_reason.iloc[0],"unseen_reference")

    def test_invalid_state(self):
        self.invalid_bit(2)
        row = self.scores().iloc[0]
        self.assertEqual((row.fallback_reason,row.fallback_sensor_count),("invalid_digital",6))

    def test_near_zero(self):
        self.table.loc[0,"std"] = 1e-7
        self.model = s.lookup(self.table,self.g,1e-6)
        out,z = s.score(self.x,self.model)
        self.assertEqual((out.fallback_sensor_count.iloc[0],z.iloc[0,0],z.iloc[0,1]),(1,.5,-1))

    def test_invalid_analog(self):
        self.x.loc[0,"TP2"] = np.inf
        self.assertTrue(np.isnan(self.scores().anomaly_score.iloc[0]))

    def test_alignment(self):
        self.x.index = [7,8,10]
        pd.testing.assert_series_equal(self.x.timestamp,self.scores().timestamp)

    def test_frozen(self):
        with self.assertRaises(ValueError):
            self.model["mean"][0,0] = 0

    def test_prefix(self):
        pd.testing.assert_frame_equal(self.scores().iloc[:2],s.score(self.x.iloc[:2],self.model)[0],
                                      check_categorical=False)

    def test_no_labels(self):
        x = self.x.drop(columns=["failure_label","failure_within_24h"])
        pd.testing.assert_frame_equal(self.scores(),s.score(x,self.model)[0])

    def test_global_equivalence(self):
        self.assertEqual(self.scores().anomaly_score.iloc[2],4.5)

    def test_no_mutation(self):
        copy = self.x.copy()
        self.scores()
        pd.testing.assert_frame_equal(copy,self.x)

    def test_invalid_global(self):
        self.g.iloc[0,1] = 0
        with self.assertRaises(ValueError):
            s.lookup(self.table,self.g,1e-6)

    def test_exclusion(self):
        self.x.loc[1,"failure_within_24h"] = 1
        self.assertEqual(s.fit(self.x,2,1e-6).iloc[0]["count"],1)

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            self.table.to_csv(p/"state_parameters.csv",index=False,na_rep="NA",float_format="%.17g")
            self.g.to_csv(p/"global_fallback.csv",float_format="%.17g")
            (p/"state_aware_configuration.json").write_text(json.dumps(dict(
                analog=s.ANALOG,digital=s.DIGITAL,min_count=2,tolerance=1e-6)))
            pd.testing.assert_frame_equal(self.scores(),s.score(self.x,s.restore(p)[0])[0])
