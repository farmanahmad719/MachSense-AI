"""Causal, unlearned inputs built independently for each full chronological side."""
from scripts.forecast_folds import (RAW, ONE, OUT, ROOT, HOURS, partitions, ordered,
                                    mask, stats, save)
import numpy as np
import pandas as pd
import json

SIGNALS = ['TP2','Motor_current']
EXTRA = [f'{s}_{op}' for s in SIGNALS for op in ('prior6','mean7','delta6')]
SETS = {'A':RAW,'B':RAW+EXTRA}
POLICY = dict(missing='Require complete finite vector. No filling. Abstain and count losses.',
    scaling='If approved, estimate imputation and scaling on eligible training rows only.',
    selection='Fit variance, correlation filters, selection and any future state references on each eligible training side only. Freeze before evaluation. State features and anomaly scores excluded.',
    weights='After all masks recount training classes and events. Recalculate N/(2 Nc) or negative/positive per fold, horizon and set. Stop on lost class or event.',
    history='Use full side before masks. Restart on side start, changed segment or gap over 20 s. Seven consecutive recorded rows for B. Missing values invalidate dependent statistics.',
    inference='Assume same-time sensors have arrived by decision time. Confirm latency before deployment.')


def validate(names):
    if list(names) not in SETS.values():
        raise ValueError('Only exact ordered A or B allowed')


def features(d):
    ordered(d)
    if d.segment_id.isna().any() or not d.index.is_unique:
        raise ValueError('Invalid alignment keys')
    reset = d.segment_id.ne(d.segment_id.shift()) | d.timestamp.diff().gt(pd.Timedelta(seconds=20))
    reset.iloc[0] = True
    block = reset.cumsum()
    age = d.groupby(block).cumcount()
    x = d[RAW].astype('float64').replace([np.inf,-np.inf],np.nan)
    for s in SIGNALS:
        prior = x[s].groupby(block).shift(6)
        x[s+'_prior6'] = prior
        x[s+'_mean7'] = x[s].rolling(7,min_periods=7).mean().where(age>=6)
        x[s+'_delta6'] = x[s]-prior
    validate(x.columns)
    return x.replace([np.inf,-np.inf],np.nan),age,block


def aligned(d,keys):
    if not d[['timestamp','segment_id']].equals(keys):
        raise ValueError('Timestamp or segment mismatch')


def contract():
    global_row = pd.read_csv(ROOT/'reports/model_comparison/model_registry.csv').set_index('model').loc['Global']
    assert json.loads(global_row.features)==RAW
    audit = pd.read_csv(ONE/'feature_leakage_audit.csv')
    original = pd.read_csv(ROOT/'reports/feature_registry.csv')
    assert set(original.Column)<=set(audit.feature)
    assert len(audit[audit.family=='lag_features'])==42 and audit.selected.sum()==527
    categories={'Metadata only':'Metadata only','Prohibited':'Prohibited',
                'Reference dependent':'Reference dependent','Investigate':'Potential leakage risk',
                'Leakage risk':'Potential leakage risk','Causal candidate':'Causal temporal'}
    audit['category']=audit.decision.map(categories)
    audit.loc[audit.family=='original_sensors','category']='Original sensor'
    audit.loc[audit.family=='interaction_features','category']='Contemporaneous interaction'
    audit['allowed']=audit.feature.isin(RAW)
    assert audit.category.notna().all() and audit.allowed.sum()==6
    for name in EXTRA:
        audit.loc[len(audit)] = [name,'step5_local',False,'Prefix checked','Causal temporal',True]
    assert audit.feature.is_unique
    audit.to_csv(OUT/'feature_leakage_audit.csv',index=False)
    formulas={'prior6':'x[i-6]','mean7':'sum(x[i-6:i+1])/7','delta6':'x[i]-x[i-6]'}
    save('feature_specification.json',dict(ordered_sets=SETS,policy=POLICY,
         verification='Positive backward offsets, full prefix comparison and synthetic discontinuity checks. Conditional on as-of arrival.',
         blocked='Deny every non-allowlisted input including all labels, event identifiers, time-to-failure variants, future, post-event, anomaly and state features. Metadata for alignment only.',
         columns=[dict(name=n,dtype='float64',source=n if n in RAW else n.rsplit('_',1)[0],
                       provenance='Global schema, processed same-time sensor' if n in RAW else 'Step 5 local transform of processed sensor',
                       history_rows=0 if n in RAW else 6,
                       formula='x[i]' if n in RAW else formulas[n.rsplit('_',1)[1]]) for n in SETS['B']]))


def step5():
    folds=pd.read_csv(OUT/'fold_summary.csv').set_index(['fold','side','hours'])
    rows,windows=[],[]
    for i,side,a,b,ids,d in partitions(True):
        keys=d[['timestamp','segment_id']].copy()
        x,age,block=features(d)
        assert x.index.equals(keys.index)
        aligned(d,keys)
        half=len(d)//2
        pd.testing.assert_frame_equal(features(d.iloc[:half])[0],x.iloc[:half],check_exact=True)
        for name,cols in SETS.items():
            validate(cols)
            ready=x[cols].notna().all(axis=1)
            warm=(age<6) & (name=='B')
            for h in HOURS:
                eligible=mask(d,h,b)
                ok=eligible & ready
                ref=folds.loc[i,side,h]
                assert eligible.sum()==ref.eligible
                info,cov=stats(d,h,a,b,ids,ok)
                windows.append(cov.assign(fold=i,side=side,configuration=name))
                row=dict(fold=i,side=side,hours=h,configuration=name,eligible=int(eligible.sum()),
                         ready=int(ok.sum()),missing=int((eligible & ~ready).sum()),
                         availability_pct=100*ok.sum()/eligible.sum(),
                         initial_warmup=int((eligible & warm & block.eq(1)).sum()),
                         discontinuity_warmup=int((eligible & warm & block.gt(1)).sum()),
                         other_missing=int((eligible & ~ready & ~warm).sum()),**info)
                assert row['missing']==sum(row[k] for k in ['initial_warmup','discontinuity_warmup','other_missing'])
                assert row['ready']==row['positive']+row['negative']
                rows.append(row)
    result=pd.DataFrame(rows)
    assert len(result)==32
    result.to_csv(OUT/'feature_availability.csv',index=False)
    pd.concat(windows).to_csv(OUT/'feature_coverage.csv',index=False)
    contract()
    print(result.groupby('configuration').agg({'availability_pct':['min','max'],'feasible':'sum','other_missing':'sum'}))
    print(result[result.configuration=='B'][['fold','side','hours','missing','positive','window_pct']].to_string(index=False))


if __name__=='__main__':
    step5()
