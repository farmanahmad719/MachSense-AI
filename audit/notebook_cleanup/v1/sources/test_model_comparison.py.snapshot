"""Synthetic contracts. No repository dataset or serialized estimator required."""
import ast
import copy
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn import metrics

from src import model_comparison as mc


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cells = json.loads((Path(__file__).resolve().parents[1]/'notebooks/05_anomaly_detection.ipynb').read_bytes())['cells']
        cls.scope = dict(pd=pd,np=np,json=json,iso=mc.iso,sa_metrics=metrics)
        for i in (165,178,248,280):
            for node in ast.parse(''.join(cells[i]['source'])).body:
                if isinstance(node,ast.FunctionDef):
                    exec(compile(ast.Module([node],type_ignores=[]),'helpers','exec'),cls.scope)

    def setUp(self):
        self.rows = [dict(model=m,features=['a','b'],threshold=1.,budget_threshold=2.,
                          schema_sha256=mc.iso.schema_id(['a','b'])) for m in mc.IDS]
        self.times = pd.date_range('2020-01-01',periods=8,freq='10s')
        self.a = pd.Series([1.,np.nan,2.,2.])
        self.b = pd.Series([1.,1.,np.nan,2.])
        self.doc = dict(**mc.propose([]),models=copy.deepcopy(self.rows[:1]),scenarios=mc.SCENARIOS,
                        boundary='B',coverage='G',evaluation='v2',primary_metrics=['recall'],
                        secondary=['AP'],procedure=['stop'],plots=['coverage'],acceptance='review')

    def test_registry(self):
        mc.registry(self.rows)
        self.assertRaises(ValueError,mc.registry,self.rows[:-1])

    def test_unique(self):
        self.rows[-1]['model']='Global'
        self.assertRaises(ValueError,mc.registry,self.rows)

    def test_digest(self):
        self.assertEqual(mc.digest(b'abc'),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')

    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            (root/'x').write_bytes(b'changed')
            self.assertRaises(ValueError,mc.verify,root,{'x':mc.digest(b'original')})

    def test_schema(self):
        self.rows[1]['features'].reverse()
        self.assertRaises(ValueError,mc.registry,self.rows)

    def test_time(self):
        self.assertRaises(ValueError,mc.aligned,self.times,self.times[::-1])

    def test_label(self):
        self.assertRaises(ValueError,mc.aligned,pd.Series([0]),pd.Series([1]))

    def test_common(self):
        self.assertEqual(mc.intersection([self.a,self.b]).tolist(),[True,False,False,True])

    def test_positions(self):
        self.assertEqual(self.a.where(mc.intersection([self.a,self.b])).isna().tolist(),[False,True,True,False])

    def episodes(self,s):
        self.scope.update(if_val=pd.DataFrame(dict(timestamp=self.times,segment_id=1)),
                          if_states={'validation':['000000']*8},if_cfg=dict(max_gap_seconds=20,persistence_seconds=30))
        return self.scope['if_episodes'](s,1.)

    def test_break(self):
        s = pd.Series([2.]*8)
        other = s.copy()
        other[3] = np.nan
        _,_,_,active = self.episodes(s.where(mc.intersection([s,other])))
        self.assertEqual(active[active].index.tolist(),[7])

    def test_strict(self):
        self.assertFalse(mc.iso.decisions(self.a,2).any())

    def test_tie(self):
        x = pd.Series([1.,1.,np.nextafter(1.,2.)])
        self.assertEqual(x.eq(1.).sum(),2)
        self.assertEqual(mc.iso.decisions(x,1.).sum(),1)

    def test_budget(self):
        self.assertEqual(mc.iso.budget([1,2,2,3],2),(2,1))

    def test_shortfall(self):
        _,n = mc.iso.budget([1,2,2,2,3],3)
        self.assertEqual(3-n,2)

    def test_counts(self):
        p = self.scope['sa_evaluate_points'](pd.Series([0,1,1,0]),pd.Series([0,1,0,1]),[0])
        self.assertEqual(p.loc[0,['tp','fp','tn','fn']].tolist(),[1]*4)

    def test_undefined(self):
        p = self.scope['sa_evaluate_points'](pd.Series([0,0]),pd.Series([0,1]),[1])
        self.assertTrue(p[['precision','recall','roc_auc','average_precision','f1']].isna().all().all())

    def test_duration(self):
        a,b = mc.durations(self.times[0],self.times[3],self.times[7])
        self.assertEqual(a+b,70)

    def test_qualification(self):
        self.assertEqual(mc.durations(self.times[0],self.times[3],self.times[7]),(30,40))

    def test_lead(self):
        self.assertEqual(mc.lead(self.times[6],self.times[3]),30)

    def test_miss(self):
        self.assertTrue(np.isnan(mc.lead(pd.NaT,self.times[3])))

    def test_single(self):
        _,ep,_,_ = self.episodes(pd.Series([2.]*4+[0.]*4))
        self.assertEqual(ep.Observations.item(),1)
        self.assertEqual(ep.Duration_seconds.item(),0)

    def test_workload(self):
        self.assertEqual(mc.workload(3,43200),6)
        self.assertTrue(np.isnan(mc.workload(1,0)))

    def test_zero(self):
        self.assertTrue(np.isnan(mc.relative(1,0)))

    def test_dominance(self):
        self.assertTrue(mc.dominates(np.array([2,3]),np.array([2,1])))

    def test_equal(self):
        self.assertFalse(mc.dominates(self.a.values[:1],self.b.values[:1]))

    def test_mixed(self):
        direction = np.array([1,-1])
        self.assertTrue(mc.dominates(direction*[1,3],direction*[1,4]))

    def test_missing(self):
        self.assertFalse(mc.dominates(np.array([np.nan,5]),np.array([2,1])))

    def test_cross(self):
        self.assertEqual(mc.breakeven(1,3,0,8),5)
        self.assertTrue(np.isnan(mc.breakeven(0,3,0,8)))

    def test_bad_cost(self):
        self.assertRaises(ValueError,mc.breakeven,1,-1,0,1)

    def test_selection(self):
        self.assertEqual(mc.propose(['PCA-C','Global']),mc.propose(['Global','PCA-C']))

    def test_no_winner(self):
        self.assertIsNone(mc.propose([])['winner'])

    def test_protocol(self):
        mc.validate_protocol(self.doc,self.rows)
        self.doc['status']='APPROVED'
        self.assertRaises(ValueError,mc.validate_protocol,self.doc,self.rows)

    def test_frozen(self):
        self.doc['models'][0]['threshold']=1.00001
        self.assertRaises(ValueError,mc.validate_protocol,self.doc,self.rows)

    def test_protocol_digest(self):
        reverse = dict(reversed(list(self.doc.items())))
        self.assertEqual(mc.digest(mc.serialize(self.doc)),mc.digest(mc.serialize(reverse)))

    def test_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            self.assertRaises(ValueError,mc.projected,root,root/'test.parquet',[])

    def test_history(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            (root/'x').write_bytes(b'a')
            mc.verify(root,{'x':mc.digest(b'a')})
            self.assertRaises(FileNotFoundError,mc.verify,root,{'missing':'x'})
