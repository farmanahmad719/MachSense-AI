"""Aggregate verification for Notebook 06. No prediction code."""
from scripts.notebook06_archive import historical_path
import json
import numpy as np
import pandas as pd
from scripts.verify_targets import ROOT, source, ordered, sha, HOURS
from src.evaluate import monitored_intervals, warning_coverage

BASE = ROOT / 'reports/failure_prediction'
ONE, TWO, THREE, OUT = [BASE / n / 'v1' for n in
    ('feasibility','target_verification','class_imbalance','steps_04_06')]
T = pd.Timestamp
G = T('2020-09-01 03:59:50')
START = T('2020-02-01')
FOLDS = [(T('2020-05-01'), T('2020-06-01'), ['F1'], 'F2'),
         (T('2020-06-01'), T('2020-07-11'), ['F1','F2'], 'F3')]
RAW = ['TP2','H1','DV_pressure','Reservoirs','Oil_temperature','Motor_current']


def save(name, data):
    (OUT/name).write_text(json.dumps(data, indent=2, default=str),encoding='utf8')


def historical():
    hashes = json.loads((ONE/'before.json').read_bytes())
    for folder, name, key in [(ONE,'artifact_integrity_manifest.json','outputs_except_self'),
                              (TWO,'manifest.json','sha256'),(THREE,'manifest.json','sha256')]:
        hashes.update(json.loads((folder/name).read_bytes())[key])
    for p,h in hashes.items():
        if sha(historical_path(p, h)) != h:
            raise ValueError(p)
    return len(hashes)


def partitions(sensors=False):
    cols = ['timestamp','segment_id','failure_label','next_failure_event_id','dataset_split']
    cols += [f'failure_within_{h}h' for h in HOURS]
    for split in ['train','validation']:
        d = pd.read_parquet(source(split,'processed'),columns=cols+(RAW if sensors else []))
        ordered(d)
        assert d.dataset_split.eq(split).all() and d.segment_id.notna().all()
        for i,(cut,end,train_ids,ev) in enumerate(FOLDS,1):
            for side,a,b,ids in [('train',START,cut,train_ids),('evaluation',cut,end,[ev])]:
                if (split=='validation') == (a==FOLDS[1][0]):
                    yield i,side,a,b,ids,d.loc[d.timestamp.ge(a)&d.timestamp.lt(b)].reset_index(drop=True)


def mask(d,h,b):
    delta = pd.Timedelta(hours=h)
    return (d.failure_label.eq(0) & d[f'failure_within_{h}h'].isin([0,1])
            & (d.timestamp+delta < b) & (d.timestamp+delta <= G)).fillna(False)


def separate(train, evaluation):
    if set(train) & set(evaluation):
        raise ValueError('Shared event')


def supported(pos,neg):
    if min(pos,neg)<=0:
        raise ValueError('Both classes required')


def stats(d,h,a,b,ids,ok):
    events = pd.read_csv(ROOT/'reports/failure_events.csv',parse_dates=['start','end'])
    events = events[events.event_id.isin(ids)]
    y = d.loc[ok,f'failure_within_{h}h']
    pos = y.eq(1)
    contributors = sorted(d.loc[y.index[pos],'next_failure_event_id'].unique())
    # Reset exposure after every excluded observation, even if the elapsed gap is short.
    stream = d.loc[ok,['timestamp','segment_id']].copy()
    stream.segment_id = (stream.segment_id.ne(stream.segment_id.shift()) |
                         stream.index.to_series().diff().ne(1)).cumsum()
    intervals = monitored_intervals(stream,20)
    coverage = warning_coverage(events,intervals,a,b,G,pd.Timedelta(hours=h))
    covered = coverage.loc[coverage.Observed_hours.gt(0),'Event'].tolist()
    return dict(positive=int(pos.sum()),negative=int(y.eq(0).sum()),events='/'.join(contributors),
                covered_events=len(covered),window_pct=coverage.Coverage_pct.min(),
                exposure_days=(intervals.b-intervals.a).dt.total_seconds().sum()/86400,
                feasible=contributors==ids and sorted(covered)==ids and 0<pos.sum()<len(y)),coverage


def step4():
    OUT.mkdir(exist_ok=True,parents=True)
    print('Verified historical entries',historical())
    proposed = pd.read_csv(ONE/'proposed_temporal_folds.csv').set_index(['eval_event','hours'])
    counts = pd.read_csv(TWO/'target_eligibility_summary.csv').set_index(['split','hours'])
    weights = pd.read_csv(THREE/'class_weight_comparison.csv').set_index(['fit_events','hours'])
    support = pd.read_csv(ONE/'event_support_summary.csv').set_index(['Event','Expected_hours'])
    events = pd.read_csv(ROOT/'reports/failure_events.csv',parse_dates=['start','end']).iloc[:3]
    rows,windows,recovery = [],[],[]
    for i,side,a,b,ids,d in partitions():
        ordered(d)
        cut,end,train,ev = FOLDS[i-1]
        separate(train,[ev])
        assert len(d) and d.timestamp.min()>=a and d.timestamp.max()<b
        for e in events[events.event_id.isin(ids)].itertuples():
            assert a<=e.start-pd.Timedelta(hours=24) and e.end<b
            after=d[d.timestamp>e.end].iloc[0]
            recovery.append(dict(fold=i,side=side,event=e.event_id,end=e.end,first_after=after.timestamp,
                elapsed_seconds=(after.timestamp-e.end).total_seconds(),
                same_segment=after.segment_id==d.loc[d.timestamp<=e.end,'segment_id'].iloc[-1]))
        for h in HOURS:
            y=d[f'failure_within_{h}h']
            ok=mask(d,h,b)
            delta=pd.Timedelta(hours=h)
            assert (d.timestamp[ok]+delta<b).all() and d.failure_label[ok].eq(0).all()
            info,cov=stats(d,h,a,b,ids,ok)
            supported(info['positive'],info['negative'])
            assert info['feasible']
            ref=proposed.loc[ev,h]
            prefix='fit' if side=='train' else 'eval'
            assert (info['positive'],info['negative'])==(ref[prefix+'_pos'],ref[prefix+'_neg'])
            if side=='train':
                w=weights.loc['/'.join(ids),h]
                assert (w.positive,w.negative)==(info['positive'],info['negative'])
                assert T(w.exclusive_cut)==b-delta
            if i==2:
                r=counts.loc['train' if side=='train' else 'validation',h]
                assert (r.positive,r.negative)==(info['positive'],info['negative'])
            for c in cov.itertuples():
                assert np.isclose(c.Coverage_pct,support.loc[c.Event,h].Coverage_pct)
            windows.append(cov.assign(fold=i,side=side))
            purged=int((y.notna()&~ok).sum())
            assert purged==(ref.purged_nonmissing if side=='train' else 0)
            rows.append(dict(fold=i,side=side,hours=h,start=a,end=b,exclusive_cut=b-delta,
                raw=len(d),already_unavailable=y.isna().sum(),additional_purge=purged,
                eligible=ok.sum(),first=d.timestamp[ok].min(),last=d.timestamp[ok].max(),**info))
    df=pd.DataFrame(rows)
    assert len(df)==16
    for _,group in df.groupby(['fold','hours']):
        assert group[group.side=='train']['last'].item()<group[group.side=='evaluation']['first'].item()
    df.to_csv(OUT/'fold_summary.csv',index=False)
    pd.concat(windows).to_csv(OUT/'fold_coverage.csv',index=False)
    pd.DataFrame(recovery).to_csv(OUT/'recovery.csv',index=False)
    save('fold_specification.json',dict(start=START,horizons_hours=HOURS,exclusive=True,
         folds=[dict(fold=i,train_end=a,evaluation_start=a,evaluation_end=b,train_events=c,evaluation_event=e)
                for i,(a,b,c,e) in enumerate(FOLDS,1)],
         maturity='Known binary target, inactive, t+H strictly before side end, t+H <= sensor proxy G',
         G=G,maintenance_verified=False,history='Full ordered side before target masks. Reset at side start, segment change or gap >20s. Missing input invalidates dependent windows.',
         recovery='No verified release times. Retain inactive rows provisionally, audit first post-event sample and flag possible recovery effects.',
         unavailable='Exclude unknown outcomes. Abstain on unavailable features and break exposure and alert runs.'))
    print(df[['fold','side','hours','additional_purge','eligible','positive','window_pct']].to_string(index=False))


if __name__=='__main__':
    step4()
