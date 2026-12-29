"""One volatile state machine per detector, version, mode and monitored stream."""
from dataclasses import dataclass
import math
import pandas as pd
from .anomaly_inference import cutoff
from . import anomaly_registry as reg

@dataclass(frozen=True)
class _State:
    previous: object = None
    segment: object = None
    start: object = None
    activation: object = None
    count: int = 0
    episodes: int = 0

class AlertStream:
    def __init__(self,model_id,stream_id,threshold_mode='primary'):
        if model_id not in reg.IDS or not isinstance(stream_id,str) or not stream_id.strip():
            raise ValueError('Invalid model or stream')
        r = reg.registry()['models'][reg.IDS.index(model_id)]
        self._key = (model_id,r['model_version'],threshold_mode,cutoff(r,threshold_mode))
        self._stream = stream_id
        self._state = _State()

    def reset(self):
        self._state = _State()
        self._log('explicit')

    def _log(self,reason):
        reg.LOG.info('alert continuity reset',extra=dict(operation='alert',reset_reason=reason,
            model_id=self._key[0],model_version=self._key[1],registry_version=1))

    def update(self,row,stream_id):
        """Consume one engine output. Reject incompatible requests before mutation."""
        try:
            return self._advance(row,stream_id)
        except Exception as exc:
            reg.LOG.error('alert rejected',extra=dict(category=type(exc).__name__,operation='alert',model_id=self._key[0]))
            raise

    def _advance(self,row,stream_id):
        s = self._state
        if not isinstance(s,_State) or s.count<0 or s.episodes<0 or bool(s.count)!=(s.activation is not None):
            raise ValueError('Corrupt state, explicit reset required')
        if stream_id!=self._stream or self._key!=tuple(row[k] for k in
                ('model_id','model_version','threshold_mode','threshold')):
            raise ValueError('Incompatible stream, model, version or mode')
        t = pd.Timestamp(row['timestamp'])
        seg = row['segment_id']
        if pd.isna(t) or t.tz is not None or type(seg) is not int:
            raise ValueError('Invalid time or segment')
        gap = t-s.previous if s.previous is not None else None
        if gap is not None and gap<=pd.Timedelta(0):
            raise ValueError('Duplicate or out-of-order timestamp')
        score = row['score']
        if score is not None and not math.isfinite(score):
            raise ValueError('Invalid score')
        raw = None if score is None else score>self._key[3]
        if row['raw_anomaly'] is not raw or row['scoring_status']!=('unscorable' if raw is None else 'scorable'):
            raise ValueError('Inconsistent score and decision')
        reason = None
        if raw is None: reason='unscorable'
        elif s.previous is not None and seg!=s.segment: reason='segment'
        elif gap is not None and gap>pd.Timedelta(seconds=20): reason='gap'
        elif not raw and s.start is not None: reason='below_or_equal'
        if reason: self._log(reason)
        start = (t if reason or s.start is None else s.start) if raw else None
        elapsed = (t-start).value/1e9 if raw else None if raw is None else 0.
        active = elapsed>=30 if raw is not None else None
        count = s.count+1 if active else 0
        activation = (s.activation if s.count else t) if active else None
        num = s.episodes+int(count==1)
        self._state = _State(t,seg,start,activation,count,num)
        return dict(row,stream_id=stream_id,alert_state='active' if active else 'pending' if raw else
            'normal' if raw is False else 'unscorable',alert_active=active,elapsed_exceedance_seconds=elapsed,
            episode_id=num if active else None,active_count=count,reset_reason=reason,
            activation=activation.isoformat() if active else None,
            active_span_seconds=(t-activation).value/1e9 if active else None)
