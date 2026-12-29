"""Synthetic contracts only. No held-out observations or estimator deserialization."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from src import heldout_evaluation as h

class FrozenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scope=h.helpers()

    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.a=dict(approved_sha256=h.DIG,candidates=h.IDS,verified=True,authorization=h.APPROVAL)
        self.x=pd.DataFrame(dict(timestamp=pd.date_range('2020-01-01',periods=8,freq='10s'),segment_id=1))
        self.t=self.x.timestamp
        self.f=self.t.iloc[0]+pd.Timedelta(hours=1)
        self.b=self.f+h.H
        self.y=pd.Series([0,1,1,0])
        self.s=pd.Series([0.,2.,1.,1.])
        self.path=self.root/'a'
        self.path.write_bytes(b'a')

    def stream(self,values):
        self.scope.update(if_val=self.x,if_states={'validation':pd.Series(['A','B']*4)},
                          if_cfg=dict(max_gap_seconds=20,persistence_seconds=30))
        return self.scope['if_episodes'](pd.Series(values,dtype=float),1.)

    def evaluate(self,onset):
        events=pd.DataFrame(dict(start=[onset],event_id=['E']))
        mon,episodes,_,_=self.stream([2]*8)
        return h.ev.evaluate_alerts(mon,episodes,events,start=self.t[0],boundary=self.b,
            ground_end=self.b,horizon=h.H,max_gap=20)

    def test_authorization(self): h.auth(self.a)
    def test_missing(self): self.assertRaises(ValueError,h.auth,None)
    def test_unverified(self): self.assertRaises(ValueError,h.auth,dict(self.a,verified=False))
    def test_digest(self):
        raw=h.serial({'a':1})
        self.assertEqual(h.validate(raw,h.sha(raw)),{'a':1})
    def test_tamper(self): self.assertRaises(ValueError,h.validate,b'{}',h.sha(b'[]'))
    def test_encoding(self): self.assertRaises(ValueError,h.validate,b'{}',h.sha(b'{}'))
    def test_other_model(self): self.assertRaises(ValueError,h.cut,'State','primary_full')
    def test_extra_candidate(self): self.assertRaises(ValueError,h.auth,dict(self.a,candidates=h.IDS+['IF-A']))
    def test_order(self): self.assertRaises(ValueError,h.auth,dict(self.a,candidates=h.IDS[::-1]))
    def test_hash(self): h.verify(self.path,h.sha(b'a'))
    def test_history_change(self): self.assertRaises(ValueError,h.verify,self.path,h.sha(b'b'))
    def test_schema(self):
        self.assertRaises(ValueError,h.schema,dict(features=['b','a'],schema_sha256=h.iso.schema_id(['a','b'])))
    def test_bad_path(self): self.assertRaises(ValueError,h.permitted,'other',['timestamp'],[])
    def test_bad_column(self): self.assertRaises(ValueError,h.permitted,h.PROC,['failure_label'],[])
    def test_logging(self):
        r=h.Run(self.root)
        r.ready=True
        r.approval=self.a
        r.rows=[{},dict(features=[])]
        r.save('authorization_record',self.a)
        with patch.object(pd,'read_parquet',return_value=self.x[['timestamp']]) as mock:
            r.load(h.PROC,['timestamp'],'synthetic')
            self.assertEqual(mock.call_args.kwargs['columns'],['timestamp'])
        self.assertEqual(pd.read_csv(self.root/'dataset_access_log.csv').rows.item(),8)
    def test_closed(self): self.assertRaises(ValueError,h.Run(self.root).load,h.TEST,[],'denied')
    def test_frozen(self): self.assertEqual(h.cut('IF-C','primary_full'),.5849131839654956)
    def test_strict(self): self.assertEqual(h.decisions(self.s,1).tolist(),[0,1,0,0])
    def test_ties(self):
        for m in h.IDS:
            t=h.cut(m,'primary_common')
            self.assertEqual(h.decisions(pd.Series([t,np.nextafter(t,np.inf)]),t).tolist(),[0,1])
    def test_no_labels(self):
        self.assertRaises(ValueError,h.iso.validate_schema,self.x.assign(TP2=0,failure_label=1),['TP2'])
    def test_time(self): self.assertRaises(ValueError,h.align,self.x,self.x.iloc[::-1])
    def test_segment(self): self.assertRaises(ValueError,h.align,self.x,self.x.assign(segment_id=2))
    def test_missing_score(self): self.assertTrue(h.decisions(pd.Series([np.nan,np.inf]),0).isna().all())
    def test_intersection(self):
        self.assertEqual(h.intersection(dict(zip(h.IDS,[[1,2,3],[1,np.nan,3],[1,2,np.inf]]))).tolist(),[True,False,False])
    def test_break(self): self.assertEqual(self.stream([2,2,2,np.nan,2,2,2,0])[2]['episodes'],0)
    def test_point(self): self.assertEqual(h.points(self.y,self.s,1)['f1'],2/3)
    def test_undefined(self): self.assertTrue(np.isnan(h.points(self.y,self.s,4)['precision']))
    def test_absent_class(self): self.assertTrue(np.isnan(h.points(self.y*0,self.s,1)['roc_auc']))
    def test_activation(self): self.assertEqual(self.stream([2]*8)[1].Alert_start.item(),self.t[3])
    def test_span(self): self.assertEqual(self.stream([2]*8)[1].Duration_seconds.item(),40)
    def test_episode(self): self.assertEqual(self.stream([2]*8)[1].Observations.item(),5)
    def test_boundary(self): self.assertFalse(h.ev.full_horizon(self.f,self.b,self.b,h.H))
    def test_ground_end(self): self.assertTrue(h.ev.full_horizon(self.f,self.b+pd.Timedelta(1,'ns'),self.b,h.H))
    def test_original_end(self): self.assertEqual(self.evaluate(self.f)['operational_metrics'].Evaluable_monitored_seconds,70)
    def test_warning_coverage(self): self.assertAlmostEqual(self.evaluate(self.f)['warning_coverage'].Coverage_pct.item(),70/864)
    def test_match(self): self.assertEqual(self.evaluate(self.f)['event_matches'].Lead_time_seconds.item(),3570)
    def test_missed(self): self.assertTrue(pd.isna(self.evaluate(self.t[2])['event_detection'].Lead_time_minutes.item()))
    def test_workload(self): self.assertAlmostEqual(self.evaluate(self.t[2])['operational_metrics'].Unmatched_episodes_per_monitored_day,86400/70)
    def test_zero(self): self.assertTrue(np.isnan(h.delta(0,1)[1]))
    def test_percentage(self): self.assertEqual(h.delta(.25,.5,100),(25,100))
    def test_diagnostic(self): self.assertEqual(h.cut('PCA-C','budget_common'),.4114262901790516)
    def test_no_recalibration(self): self.assertRaises(ValueError,h.cut,'Global','test_p99')
    def test_negative(self): self.assertEqual(self.evaluate(self.t[2])['event_detection'].Status.item(),'Missed')
    def test_winner(self): self.assertIsNone(h.conclusion()['winner'])
    def test_serialization(self): self.assertEqual(h.serial(dict(b=2,a=1)),h.serial(dict(a=1,b=2)))
    def test_hash_order(self): self.assertNotEqual(h.score_hash(self.s),h.score_hash(self.s.iloc[::-1]))
    def test_phase_guard(self):
        (self.root/'dataset_access_log.csv').touch()
        self.assertRaises(ValueError,h.Run(self.root).resume)
