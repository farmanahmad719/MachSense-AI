import unittest
import pandas as pd
from scripts.forecast_folds import ordered, mask, separate, supported

class FoldTests(unittest.TestCase):
    def setUp(self):
        self.b=pd.Timestamp('2020-06-01')
        self.d=pd.DataFrame(dict(timestamp=pd.date_range(end=self.b,periods=4,freq='h'),
            failure_label=[0,0,0,0],failure_within_1h=[0,1,1,0]))

    def test_reversed(self):
        with self.assertRaises(ValueError): ordered(self.d.iloc[::-1])

    def test_duplicate(self):
        with self.assertRaises(ValueError): ordered(self.d.assign(timestamp=self.b))

    def test_maturity_equality(self):
        self.assertEqual(mask(self.d,1,self.b).tolist(),[True,True,False,False])

    def test_long_purge(self):
        self.assertFalse(mask(self.d.assign(failure_within_6h=0),6,self.b).any())

    def test_active_unknown(self):
        self.d.loc[0,'failure_label']=1
        self.d.loc[1,'failure_within_1h']=None
        self.assertFalse(mask(self.d,1,self.b).any())

    def test_event_overlap(self):
        with self.assertRaises(ValueError): separate(['F1','F2'],['F2'])

    def test_no_support(self):
        for counts in [(0,2),(2,0)]:
            with self.assertRaises(ValueError): supported(*counts)
