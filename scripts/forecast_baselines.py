"""No-fit references. Real calculations use Step 5 counts exclusively."""
from numbers import Integral
import numpy as np
import pandas as pd
from scripts.forecast_folds import OUT


def prevalence(positive, negative):
    if any(not isinstance(c,Integral) or isinstance(c,bool) or c<0 for c in (positive,negative)):
        raise ValueError('Invalid counts')
    return positive/(positive+negative) if positive+negative else np.nan


def always_negative(size):
    return np.zeros(size,dtype=np.int8)


def constant_score(size,train_positive,train_negative):
    value=prevalence(train_positive,train_negative)
    if not np.isfinite(value):
        raise ValueError('No training observations')
    return np.full(size,value,dtype=float)


def analytical(tp_count,tn_count,positive,negative,covered,days):
    """First two inputs are training class counts, never confusion matrix entries."""
    train=prevalence(tp_count,tn_count)
    evaluation=prevalence(positive,negative)
    both=positive>0 and negative>0
    return dict(train_prevalence=train,evaluation_prevalence=evaluation,
        accuracy=prevalence(negative,positive),precision=np.nan,
        recall=0 if positive else np.nan,specificity=1 if negative else np.nan,
        f1=0 if positive else np.nan,balanced_accuracy=.5 if both else np.nan,
        constant_roc_auc=.5 if both else np.nan,constant_ap=evaluation if both else np.nan,
        episodes=0,matched=0,unmatched=0,unmatched_per_day=0 if days>0 else np.nan,
        event_recall=0 if covered else np.nan,episode_precision=np.nan,lead_seconds=np.nan)


def references(data):
    keys=['fold','hours','configuration']
    fit=data[data.side=='train'].set_index(keys)
    hold=data[data.side=='evaluation'].set_index(keys)
    if not fit.index.is_unique or not hold.index.is_unique or set(fit.index)!=set(hold.index):
        raise ValueError('Fold pairing failed')
    records=[]
    for key,e in hold.iterrows():
        t=fit.loc[key]
        if not (t.feasible and e.feasible):
            raise ValueError('Infeasible configuration')
        for r in [t,e]:
            if r.positive+r.negative!=r.ready or r.ready+r.missing!=r.eligible:
                raise ValueError('Count mismatch')
        metrics=analytical(t.positive,t.negative,e.positive,e.negative,e.covered_events,e.exposure_days)
        records.append(dict(zip(keys,key),train_events=t.events,evaluation_event=e.events,
            covered_events=e.covered_events,warning_coverage_pct=e.window_pct,
            available_pct=e.availability_pct,days=e.exposure_days,status='Analytical only',**metrics))
    return pd.DataFrame(records)


if __name__=='__main__':
    table=references(pd.read_csv(OUT/'feature_availability.csv'))
    assert len(table)==16
    table.to_csv(OUT/'naive_baseline_comparison.csv',index=False,na_rep='NA')
    print(table.iloc[:,[0,1,2,10,11,12]].to_string(index=False))
