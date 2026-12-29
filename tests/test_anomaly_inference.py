"""Synthetic observations only. Read-only verification of local frozen artifacts."""
import copy
import json
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from scripts import anomaly_audit as audit
from src import anomaly_registry as reg, heldout_evaluation as h
from src.anomaly_inference import AnomalyInferenceEngine as Engine, residuals
from src.anomaly_validation import project
from src.anomaly_alerts import AlertStream


class Registry(unittest.TestCase):
    def setUp(self):
        self.doc=reg.registry()
        self.r=self.doc['models'][0]

    def reject(self):
        self.assertRaises(ValueError,reg.validate,self.doc)

    def test_registered(self): self.assertEqual([r['model'] for r in self.doc['models']],list(reg.IDS))
    def test_incomplete(self):
        del self.r['features']
        self.reject()
    def test_other(self): self.assertRaises(ValueError,Engine,'State')
    def test_duplicate(self):
        self.doc['models'].append(self.r)
        self.reject()
    def test_version(self):
        self.doc['schema_version']=2
        self.reject()
    def test_missing(self): self.assertRaises(ValueError,reg.verified,'models/absent.joblib','x','.joblib')
    def test_checksum(self): self.assertRaises(ValueError,reg.verified,reg.PROTOCOL,'x','.json')
    def test_feature_hash(self):
        self.r['schema_sha256']='0'*64
        self.reject()
    def test_traversal(self): self.assertRaises(ValueError,reg.verified,'models/../'+reg.PROTOCOL,reg.DIGEST,'.json')
    def test_untrusted(self):
        self.r['artifact']='elsewhere.joblib'
        self.reject()
    def test_bad_threshold(self):
        self.r['threshold']=float('inf')
        self.reject()
    def test_runtime(self): self.assertRaises(ValueError,reg.runtime,dict(python='0'))
    def test_policy(self):
        self.r['max_gap_seconds']=21
        self.reject()
    def test_historical(self): self.assertEqual(len(h.audit()[2]),549)
    def test_saved_results(self): self.assertEqual(audit.step15()['count'],110)
    def test_protocol(self): self.assertEqual(h.sha((h.ROOT/reg.PROTOCOL).read_bytes()),reg.DIGEST)
    def test_forbid_other_partition(self):
        with patch('pandas.read_parquet') as reader:
            self.assertRaises(ValueError,audit.validation,'data/model_ready/test.parquet',[])
            reader.assert_not_called()
    def test_no_winner(self): self.assertIsNone(self.doc['winner'])
    def test_readiness(self): self.assertFalse(self.doc['production_ready'])
    def test_stable(self): self.assertEqual(reg.canonical(self.doc),reg.canonical(dict(reversed(list(self.doc.items())))))
    def test_fail_before_deserialization(self):
        raw=reg.verified
        def corrupt(path,digest,suffix):
            return raw(path,'0'*64 if suffix=='.joblib' else digest,suffix)
        with patch.object(reg,'verified',corrupt),patch.object(reg.joblib,'load') as load:
            self.assertRaises(ValueError,Engine,'IF-C')
            load.assert_not_called()


class Inference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engines={m:Engine(m) for m in reg.IDS}

    def setUp(self):
        self.engine=self.engines['Global']
        self.x=audit.synthetic(self.engines['PCA-C'])
        self.names=list(self.engine.features)
        self.model=self.engine._model

    def score(self,x=None,**kw):
        return self.engine.score_batch(self.x if x is None else x,**kw)

    def test_select(self): self.assertEqual(list(project(self.x,self.names)),h.iso.META+self.names)
    def test_reorder(self): self.assertEqual(self.score(),self.score(self.x.iloc[:,::-1]))
    def test_missing_column(self): self.assertRaises(ValueError,self.score,self.x.drop(columns='TP2'))
    def test_duplicate_column(self): self.assertRaises(ValueError,self.score,pd.concat([self.x,self.x[['TP2']]],axis=1))
    def test_str(self): self.assertRaises(ValueError,self.score,self.x.assign(TP2='0'))
    def test_bool(self): self.assertRaises(ValueError,self.score,self.x.assign(TP2=True))
    def test_nan(self): self.assertIsNone(self.score()[5]['score'])
    def test_inf(self): self.assertIsNone(self.score(self.x.assign(TP2=np.inf))[0]['score'])
    def test_empty(self): self.assertRaises(ValueError,self.score,self.x.iloc[:0])
    def test_labels(self): self.assertEqual(self.score(),self.score(self.x.assign(failure_within_24h=1,failure_label=1)))
    def test_clock(self): self.assertRaises(ValueError,self.score,self.x.assign(timestamp='2020'))
    def test_zone(self): self.assertRaises(ValueError,self.score,self.x.assign(timestamp=self.x.timestamp.dt.tz_localize('UTC')))
    def test_missing_stamp(self): self.assertRaises(ValueError,self.score,self.x.assign(timestamp=pd.NaT))
    def test_segment(self): self.assertRaises(ValueError,self.score,self.x.assign(segment_id=1.5))
    def test_global_score(self):
        self.assertEqual(self.score()[0]['score'],abs((1000-self.model.Mean)/self.model.Std).max())
    def test_tie_order(self):
        z=self.x.assign(**self.model.Mean.to_dict())
        self.assertEqual(self.score(z,explain=True)[0]['explanation']['sensor'],'TP2')
    def test_signed(self):
        z=self.x.assign(**self.model.Mean.to_dict())
        z['TP2']-=4*self.model.Std.TP2
        self.assertAlmostEqual(self.score(z,explain=True)[0]['explanation']['signed_z'],-4)
    def test_forest(self):
        e=self.engines['IF-C']
        self.assertEqual(e.score_batch(self.x)[0]['score'],-e._model.score_samples(self.x[list(e.features)][:1].astype('float32'))[0])
    def pca(self):
        return self.engines['PCA-C'].score_batch(self.x,explain=True)[0]
    def test_reconstruction(self):
        q=h.pca.details(self.engines['PCA-C']._model,self.x.iloc[:1,2:])
        self.assertAlmostEqual(self.pca()['score'],q['mse'][0])
    def test_spe(self):
        r=self.pca()
        self.assertAlmostEqual(30*r['score'],r['explanation']['spe'],delta=r['score']*1e-10)
    def test_shares(self): self.assertAlmostEqual(sum(self.pca()['explanation']['percent'].values()),100)
    def test_family(self):
        r=self.pca()['explanation']
        self.assertAlmostEqual(sum(r['sensor_squared'].values())/r['spe'],1)
    def test_primary(self): self.assertEqual(self.score()[0]['threshold'],3.1443386793426074)
    def test_diagnostic(self): self.assertEqual(self.engines['IF-C'].score_batch(self.x,'diagnostic')[0]['threshold'],.5897753818143452)
    def test_unknown_mode(self): self.assertRaises(ValueError,self.score,threshold_mode='tuned')
    def test_null(self): self.assertIsNone(self.score()[5]['raw_anomaly'])
    def test_row(self):
        row=self.x.iloc[0]
        self.assertEqual(self.engine.score_one(row.timestamp,1,row[self.names].to_dict()),self.score()[0])
    def test_chunk(self): self.assertEqual(self.score(),self.score(self.x[:7])+self.score(self.x[7:]))
    def test_params(self): pd.testing.assert_frame_equal(Engine('Global')._model,self.model,check_exact=True)
    def test_restored_scores(self): self.assertEqual([r['score'] for r in self.score()],[r['score'] for r in Engine('Global').score_batch(self.x)])
    def test_restored_decisions(self): self.assertEqual([r['raw_anomaly'] for r in self.score()],[r['raw_anomaly'] for r in Engine('Global').score_batch(self.x)])
    def test_masks(self): self.assertEqual([i for i,r in enumerate(self.score()) if r['score'] is None],[5,15])
    def test_forest_explanation(self): self.assertEqual(self.engines['IF-C'].score_batch(self.x,explain=True)[0]['explanation']['status'],'unavailable')
    def test_zero(self): self.assertIsNone(residuals(self.names,np.zeros(6),0)['percent']['TP2'])
    def test_json(self): self.assertIsNone(json.loads(json.dumps(self.score(),allow_nan=False))[5]['score'])
    def test_stateless(self): self.assertIsNone(self.score()[0]['alert_active'])
    def test_identity(self): self.assertEqual(self.score()[0]['model_version'],reg.registry()['models'][0]['model_version'])
    def test_override(self): self.assertRaises(TypeError,self.score,threshold=0)
    def test_invalid_explanation(self): self.assertRaises(ValueError,self.score,explain='importance')


class Alerts(unittest.TestCase):
    def setUp(self):
        self.a=AlertStream('Global','A')
        self.identity=self.a._key

    def row(self,t,v=5.,seg=1):
        m,version,mode,threshold=self.identity
        return dict(timestamp=(pd.Timestamp('2000-01-01')+pd.Timedelta(seconds=t)).isoformat(),
            segment_id=seg,score=v,raw_anomaly=None if v is None else v>threshold,
            model_id=m,model_version=version,threshold_mode=mode,threshold=threshold,
            scoring_status='scorable' if v is not None else 'unscorable')

    def feed(self,*times):
        return [self.a.update(self.row(t),'A') for t in times][-1]

    def test_pending(self): self.assertEqual(self.feed(0,15,29)['alert_state'],'pending')
    def test_exact(self): self.assertEqual(self.feed(0,15,30)['alert_state'],'active')
    def test_max_gap(self): self.assertTrue(self.feed(0,20,30)['alert_active'])
    def test_large_gap(self): self.assertEqual(self.feed(0,10,31)['reset_reason'],'gap')
    def test_equality(self):
        self.feed(0,10,20)
        self.assertEqual(self.a.update(self.row(30,self.identity[3]),'A')['alert_state'],'normal')
        self.assertFalse(self.feed(40)['alert_active'])
    def test_unscorable(self):
        self.feed(0,15,30)
        self.assertIsNone(self.a.update(self.row(40,None),'A')['alert_active'])
        self.assertEqual(self.feed(50)['elapsed_exceedance_seconds'],0)
    def test_segment(self):
        self.feed(0,20)
        self.assertEqual(self.a.update(self.row(30,seg=2),'A')['reset_reason'],'segment')
    def test_switch(self):
        self.feed(0,20)
        self.assertTrue(self.a.update(dict(self.row(30),state='new'),'A')['alert_active'])
    def test_duplicate(self): self.assertRaises(ValueError,self.feed,0,0)
    def test_reverse(self): self.assertRaises(ValueError,self.feed,5,4)
    def test_model(self): self.assertRaises(ValueError,self.a.update,dict(self.row(0),model_id='PCA-C'),'A')
    def test_mode(self): self.assertRaises(ValueError,self.a.update,dict(self.row(0),threshold_mode='diagnostic'),'A')
    def test_version(self): self.assertRaises(ValueError,self.a.update,dict(self.row(0),model_version='old'),'A')
    def test_stream(self):
        self.feed(0,15,30)
        b=AlertStream('Global','B')
        self.assertFalse(b.update(self.row(30),'B')['alert_active'])
        self.assertRaises(ValueError,self.a.update,self.row(40),'B')
    def test_chunk(self):
        self.feed(0,15)
        self.assertEqual(self.feed(30,45)['active_count'],2)
    def test_reset(self):
        self.feed(0,15,30)
        self.a.reset()
        self.assertFalse(self.feed(30)['alert_active'])
    def test_corrupt(self):
        self.a._state=None
        self.assertRaises(ValueError,self.feed,0)
    def test_no_duration(self): self.assertEqual(self.feed(0,15,30)['active_span_seconds'],0.)
    def test_nonfinite(self): self.assertRaises(ValueError,self.a.update,self.row(0,np.inf),'A')
    def test_bad_decision(self): self.assertRaises(ValueError,self.a.update,dict(self.row(0),raw_anomaly=False),'A')
    def test_log(self):
        with self.assertLogs(reg.LOG,'INFO') as log:self.feed(0,21)
        self.assertEqual(log.records[0].reset_reason,'gap')
