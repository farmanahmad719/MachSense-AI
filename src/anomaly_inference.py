"""Independent frozen anomaly scores for model-ready batches and individual rows."""
import json
import time
import numpy as np
import pandas as pd
from . import anomaly_registry as reg, isolation_forest as forest, pca_detector as pca
from .anomaly_validation import project, SchemaError

def cutoff(row, mode):
    if mode not in ('primary','diagnostic'):
        raise SchemaError('Only primary or research diagnostic mode supported')
    return row['threshold' if mode=='primary' else 'budget_threshold']

def residuals(names, squared, t2):
    spe = float(squared.sum())
    shares = {k:(float(v)*100/spe if spe else None) for k,v in zip(names,squared)}
    family = {s:sum(float(v) for k,v in zip(names,squared) if k==s or k.startswith(s+'_')) for s in forest.ANALOG}
    return dict(status='available',spe=spe,mse=spe/len(names),t2=float(t2),
        squared=dict(zip(names,map(float,squared))),largest=names[int(squared.argmax())] if spe else None,
        percent=shares,sensor_squared=family)

class AnomalyInferenceEngine:
    def __init__(self, model_id):
        self._r, self._model = reg.load(model_id)

    @classmethod
    def from_registry(cls, model_id):
        return cls(model_id)

    @property
    def features(self):
        return tuple(self._r['features'])

    def score_one(self, timestamp, segment_id, features, threshold_mode='primary', explain=False):
        row = dict(features)
        row.update(timestamp=timestamp,segment_id=segment_id)
        return self.score_batch(pd.DataFrame([row]),threshold_mode,explain)[0]

    def score_batch(self, features, threshold_mode='primary', explain=False):
        """Return strict JSON-ready records in original positional order."""
        start = time.perf_counter()
        r = self._r
        context = dict(model_id=r['model'],model_version=r['model_version'],registry_version=1,operation='score')
        try:
            if type(explain) is not bool:
                raise SchemaError('explain must be boolean')
            t = cutoff(r,threshold_mode)
            x = project(features,self.features)
            valid = forest.valid_rows(x,r['features'])
            s, details = self._score(x,valid,explain)
            if not np.array_equal(np.isfinite(s),valid):
                raise FloatingPointError('Unexpected nonfinite score')
            rows = []
            for i,(stamp,seg) in enumerate(x[forest.META].itertuples(index=False,name=None)):
                good = bool(valid.iat[i])
                value = float(s[i]) if good else None
                rows.append(dict(timestamp=stamp.isoformat(),segment_id=int(seg),model_id=r['model'],
                    model_version=r['model_version'],threshold_mode=threshold_mode,threshold=t,score=value,
                    scoring_status='scorable' if good else 'unscorable',reason=None if good else 'missing_or_nonfinite',
                    raw_anomaly=value>t if good else None,alert_active=None,alert_state='not_evaluated',
                    elapsed_exceedance_seconds=None,episode_id=None,explanation=details.get(i)))
            if explain:
                json.dumps(details,allow_nan=False)
            reg.LOG.info('scored',extra=dict(**context,scorable=int(valid.sum()),unscorable=int((~valid).sum()),
                duration_s=time.perf_counter()-start,scoring_status='complete'))
            return rows
        except Exception as exc:
            reg.LOG.error('score rejected',extra=dict(**context,category=type(exc).__name__,duration_s=time.perf_counter()-start))
            raise

    def _score(self,x,valid,explain):
        r,model = self._r,self._model
        names = r['features']
        info = {}
        if r['model']=='Global':
            z = (x.loc[valid,names].astype('float64')-model.Mean)/model.Std
            scores = z.abs().max(axis=1).reindex(x.index).to_numpy()
            if explain:
                for i,k in z.abs().idxmax(axis=1).items():
                    value = float(z.at[i,k])
                    info[i] = dict(status='available',sensor=k,signed_z=value,absolute_z=abs(value),
                        observed=float(x.at[i,k]),mean=float(model.Mean[k]),std=float(model.Std[k]))
        elif r['model']=='IF-C':
            scores = forest.score(model,x,r['experiment']).anomaly_score.to_numpy()
            if explain:
                info = {int(i):dict(status='unavailable',reason='No validated online feature attribution')
                        for i in np.flatnonzero(valid)}
        else:
            scores = np.full(len(x),np.nan)
            for positions,q in pca.batches(model,x):
                scores[positions] = q['mse']
                if explain:
                    for j,i in enumerate(positions):
                        info[int(i)] = residuals(names,q['squared'][j],q['t2'][j])
        return scores,info
