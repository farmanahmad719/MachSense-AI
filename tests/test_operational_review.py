import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
import numpy as np
from scripts.operational_freeze import threshold,confirm,digest,allowed,ROOT
from scripts.operational_review import point,stream,sustain,div
from src.evaluate import evaluate_alerts,exposure_seconds,monitored_intervals,full_horizon

def run(seconds,values=None,segments=None,ok=None,cut=0):
    n=len(seconds)
    d=pd.DataFrame(dict(timestamp=pd.to_datetime(seconds,unit='s'),segment_id=segments if segments is not None else 1))
    return stream(d,np.ones(n) if values is None else np.asarray(values,float),cut,
                  np.ones(n,bool) if ok is None else np.asarray(ok,bool))

class Threshold(unittest.TestCase):
    def test_training(self):
        with self.assertRaises(PermissionError): threshold([1],[0],'evaluation')
        self.assertAlmostEqual(threshold([-1,1,999],[0,0,1],'train')['threshold'],.98)
    def test_ties(self):
        r=threshold([0]*100,[0]*100,'train')
        self.assertEqual((r['equal'],r['rate']),(100,0))
        self.assertEqual(threshold([0]*98+[1]*2,[0]*100,'train')['above'],0)
    def test_finite(self):
        self.assertFalse(threshold([],[],'train')['available'])
        self.assertFalse(threshold([np.nan,np.inf],[0,0],'train')['available'])
        self.assertEqual(threshold([np.nan,0],[0,0],'train')['normal_n'],1)
    def test_lock(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/'file';q=Path(folder)/'lock'
            p.write_text('{}');q.write_text(digest(p));confirm(p,q)
            p.write_text('[]')
            with self.assertRaises(ValueError):confirm(p,q)
    def test_denied(self):
        for path in ['test','heldout','train_copy']:
            with self.assertRaises(PermissionError):allowed(ROOT/'data/processed'/(path+'.parquet'))
    def test_undefined(self):
        r=point(np.array([0,1]),np.array([False,False]))
        self.assertTrue(np.isnan(r['precision']) and np.isnan(div(0,0)))
        self.assertEqual((r['recall'],r['specificity'],r['f1']),(0,1,0))

class Elapsed(unittest.TestCase):
    def test_observed(self):
        v,raw,a,e,_=run([0,20,29,30])
        self.assertEqual(a.tolist(),[False,False,False,True])
        self.assertEqual(e.duration_s.tolist(),[0])
        self.assertEqual(e.Alert_start.iloc[0],pd.Timestamp(30,unit='s'))
    def test_gap(self):
        self.assertTrue(run([0,20,31])[2][-1])
        self.assertFalse(run([0,21,31])[2][-1])
        self.assertFalse(run([0,15,30],segments=[1,2,2])[2][-1])
    def test_signed(self):
        v,r,a,_,_=run([0,10,20,30],[0,-1,0,0],cut=-1)
        self.assertTrue(v.all())
        self.assertEqual(r.tolist(),[True,False,True,True])
        self.assertFalse(a.any())
    def test_unavailable(self):
        for x in [np.nan,np.inf,-np.inf]:
            self.assertFalse(run([0,10,20,30],[1,x,1,1])[2].any())
        self.assertFalse(run([0,10,20,30],cut=None)[2].any())
    def test_fold_and_common(self):
        self.assertFalse(run([0,10,20])[2].any())
        self.assertFalse(run([30,40])[2].any())
        self.assertTrue(run([0,10,20,30])[2].any())
        *_,a,ep,m=run([0,10,20,30],ok=[1,0,1,1])
        self.assertFalse(a.any())
        self.assertEqual(len(monitored_intervals(m,20)),1)
    def test_sustain(self):
        *_,e,m=run([0,10,20,30,40,50,60,70,80,90,100],[1]*5+[0]+[1]*5)
        r=sustain(e,pd.Timestamp(95,unit='s'),pd.Timedelta(seconds=60))
        self.assertEqual((r['active_before_s'],r['longest_s'],r['carry_in']),(10,5,1))
        self.assertEqual(e.termination.tolist(),['non_exceedance','fold_end'])
    def test_event_boundaries(self):
        t=lambda n:pd.Timestamp(n,unit='s')
        h=pd.Timedelta(seconds=40)
        *_,e,m=run([0,10,20,30,40,50,60,70,80,90])
        events=pd.DataFrame(dict(event_id=['a','b','c','d'],start=[t(30),t(70),t(71),t(150)]))
        result=evaluate_alerts(m,e,events,start=t(0),boundary=t(200),ground_end=t(190),horizon=h,max_gap=20)
        self.assertEqual(result['event_matches'].Event.tolist(),['b'])
        self.assertEqual(result['warning_coverage'].Coverage.tolist(),['Partial','Full','Full','Zero'])
        self.assertEqual(exposure_seconds(monitored_intervals(m,20),t(4),t(72)),68)
        self.assertFalse(full_horizon(t(160),t(200),t(200),h))
        self.assertTrue(full_horizon(t(150),t(200),t(190),h))
