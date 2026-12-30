import unittest
from scripts.formal_review import matrix,paired,pareto,frontier,relative,verify_seal,OP,benchmark,KEY
import pandas as pd
import numpy as np

class Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=matrix()
        cls.p=paired(cls.d)

    def test_complete(self):
        self.assertEqual(self.d.groupby('support').size().tolist(),[96,96])
        self.assertEqual(len(self.p),768)

    def test_coordinates(self):
        m=self.d.set_index(['support','id'])
        for r in self.p.itertuples():
            a,b=[m.loc[(r.support,key),KEY] for key in [r.left_id,r.right_id]]
            self.assertEqual([k for k in KEY if a[k]!=b[k]],[r.axis])

    def test_support(self):
        pairs=self.p.query("axis=='configuration'")
        self.assertTrue(pairs.query("support=='common'").same_evaluation_rows.all())
        self.assertFalse(pairs.query("support=='native'").same_evaluation_rows.any())
        self.assertTrue((pairs.query("support=='common'").delta_days==0).all())

    def test_denominators(self):
        b=benchmark(self.d)
        np.testing.assert_allclose(b.workload,b.unmatched/b.days)
        np.testing.assert_allclose(b.precision,b.tp/(b.tp+b.fp))
        self.assertTrue(b.ref_episode_precision.isna().all())

    def test_relative(self):
        a=pd.Series([0.,2.,-1.,np.nan])
        np.testing.assert_allclose(relative(a,a+1),[np.nan,.5,np.nan,np.nan])

    def test_dominance(self):
        g=pd.DataFrame(dict(id=list('abcde'),gain=[2,2,1,3,np.nan],cost=[1,1,1,2,1]))
        self.assertEqual(frontier(g,{'gain':1,'cost':-1}).front.tolist(),[True,True,False,True,None])

    def test_misses(self):
        f=pareto(self.d)
        self.assertTrue(f[f.detected==0].conditional_front.isna().all())
        self.assertTrue(f[f.detected==0].lead_min.isna().all())

    def test_deterministic(self):
        pd.testing.assert_frame_equal(self.p,paired(self.d.sample(frac=1,random_state=7)))

    def test_prior(self):
        verify_seal(OP)
