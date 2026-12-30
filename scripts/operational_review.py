"""Causal elapsed runs on retrospectively eligible development rows only."""
import numpy as np
import pandas as pd
from scripts.operational_freeze import (OP,ROOT,SPEC,FOLDS,G,REG,confirm,gate,audit_paths,inputs,
    populations,require,read,digest,rel,write)
from scripts.forecast_ranking import ranking
from src.evaluate import evaluate_alerts,monitored_intervals,exposure_seconds

LOCAL=ROOT/'models/failure_prediction/operational_evaluation/v1'
FROZEN='6b302c5822644529a8d52d366462342df0cd937c7e458a52c1546c3d71a0179b'

def div(a,b):
    return a/b if b else np.nan

def point(y,raw):
    pos=y==1
    tp,fp=int((raw&pos).sum()),int((raw&~pos).sum())
    fn,tn=int((~raw&pos).sum()),int((~raw&~pos).sum())
    recall,specificity=div(tp,tp+fn),div(tn,tn+fp)
    return dict(tp=tp,fp=fp,tn=tn,fn=fn,precision=div(tp,tp+fp),recall=recall,
        specificity=specificity,f1=div(2*tp,2*tp+fp+fn),balanced_accuracy=(recall+specificity)/2,
        accuracy=div(tp+tn,len(y)),normal_rate=div(fp,tn+fp))

def stream(d,s,t,ok):
    """A call is one independent stream. Keep full row positions for every break."""
    time=d.timestamp.to_numpy(dtype='datetime64[ns]')
    seg=d.segment_id.to_numpy()
    require((time[1:]>time[:-1]).all() and not pd.isna(seg).any(),'stream order')
    valid=ok & np.isfinite(s)
    raw=valid & (s>t) if t is not None else np.zeros(len(s),bool)
    same=np.r_[False,(seg[1:]==seg[:-1])&(np.diff(time)<=np.timedelta64(20,'s'))&valid[1:]&valid[:-1]]
    block=np.cumsum(~same)
    start=np.maximum.accumulate(np.where(raw&~(same&np.r_[False,raw[:-1]]),np.arange(len(s)),0))
    active=raw & ((time-time[start])>=np.timedelta64(30,'s'))
    a=np.flatnonzero(active & ~(same & np.r_[False,active[:-1]]))
    b=np.flatnonzero(active & ~np.r_[same[1:]&active[1:],False])
    def reason(j):
        if j+1==len(time):return 'fold_end'
        if not valid[j+1]:return 'unavailable'
        if seg[j+1]!=seg[j]:return 'segment'
        if not same[j+1]:return 'gap'
        return 'non_exceedance'
    episodes=pd.DataFrame(dict(alert_episode_id=np.arange(1,len(a)+1),exceedance_start=time[start[a]],
        Alert_start=time[a],last_active=time[b],active_rows=b-a+1,duration_s=(time[b]-time[a])/np.timedelta64(1,'s'),
        peak=[s[i:j+1].max() for i,j in zip(a,b)],mean=[s[i:j+1].mean() for i,j in zip(a,b)],
        threshold=t,segment=seg[a],block=block[a],termination=[reason(j) for j in b]))
    monitored=pd.DataFrame(dict(timestamp=time[valid],segment_id=block[valid]))
    return valid,raw,active,episodes,monitored

def sustain(ep,onset,horizon):
    lo=onset-horizon
    overlaps=ep[(ep.last_active>=lo)&(ep.Alert_start<onset)]
    spans=(overlaps.last_active.clip(upper=onset)-overlaps.Alert_start.clip(lower=lo)).dt.total_seconds()
    return dict(active_before_s=float(spans.sum()),longest_s=float(spans.max()) if len(spans) else 0.,
                carry_in=int((overlaps.Alert_start<lo).sum()))

def assess(d,s,y,t,ok,eligible,start,end,event,h):
    valid,raw,active,ep,data=stream(d,s,t,ok)
    H=pd.Timedelta(hours=h)
    onset=event.start.iloc[0]
    res=evaluate_alerts(data,ep,event,start=start,boundary=end,ground_end=G,horizon=H,max_gap=20)
    m=res['operational_metrics']
    det=res['event_detection'].iloc[0]
    matches=res['event_matches']
    exposure=exposure_seconds(monitored_intervals(data,20),start,min(end-H,G-H))
    require(exposure==m.Evaluable_monitored_seconds,'exposure')
    warning=(d.timestamp.ge(onset-H)&d.timestamp.lt(onset)).to_numpy()
    suspicion=warning & raw
    targets=y[valid].astype(int)
    p=point(targets,raw[valid]) if t is not None else {k:np.nan for k in point(np.array([]),np.array([],bool))}
    p.update(total=len(d),eligible=int(eligible.sum()),scored=int(valid.sum()),unavailable=int((eligible&~valid).sum()),
        excluded=int((~eligible).sum()),coverage=div(valid.sum(),eligible.sum()),ties=int((s[valid]==t).sum()),
        raw_n=int(raw.sum()),active_n=int(active.sum()),**ranking(targets,s[valid]))
    sustained=sustain(ep,onset,H)
    op=dict(event=det.Event,documented=len(event),covered=int(m.Eligible_failure_events),
        partial=int(m.Partial_coverage_events),zero=int(m.Zero_coverage_events),detected=int(m.Detected_failure_events),
        missed=int(m.Missed_failure_events),event_recall=m.Event_recall_pct/100,episodes=len(ep),
        matched=len(matches),unmatched=int(m.Unmatched_episodes),unevaluable=int(m.Unevaluable_episodes),
        episode_precision=m.Episode_precision_pct/100,lead_min=det.Lead_time_minutes,
        first_activation=matches.Alert_start.min(),last_activation=matches.Alert_start.max(),
        exposure_s=exposure,days=m.Evaluable_monitored_days,workload=m.Unmatched_episodes_per_monitored_day,
        warning_fraction=det.Coverage_pct/100,warning_s=det.Observed_hours*3600,
        duration_mean_s=ep.duration_s.mean(),duration_median_s=ep.duration_s.median(),duration_max_s=ep.duration_s.max(),
        window_raw=int(suspicion.sum()),window_active=int((active&warning).sum()),**sustained)
    return p,op,res,(warning,raw,active)

def run():
    df,records=gate()
    registry=confirm()
    require(digest(REG)==FROZEN,'frozen registry')
    opened=audit_paths('evaluation')
    require(inputs()==registry['inputs'],'processed inputs changed')
    refs=pd.read_csv(SPEC/'feature_availability.csv').set_index(['fold','side','hours','configuration'])
    events=pd.read_csv(SPEC/'fold_coverage.csv',parse_dates=['Failure_start'])
    LOCAL.mkdir(parents=True,exist_ok=True)
    points=[];ops=[];replay={};local={}
    tables={k:[] for k in ['episode_evaluation','event_detection','warning_coverage','event_matches']}
    for i,h,d,x,y,eligible,ready in populations('evaluation'):
        start,end,_,ev=FOLDS[i-1]
        onset=events.loc[events.Event==ev,'Failure_start'].iloc[0]
        event=pd.DataFrame(dict(event_id=[ev],start=[onset]))
        common=ready['A']&ready['B']
        for key in df.index[(df.fold==i)&(df.hours==h)]:
            r,path=records[key]
            k=r['configuration']
            native=ready[k]
            threshold=registry['rows'][key]['threshold']
            with np.load(path,allow_pickle=False) as z:
                require(np.array_equal(z['time'],d.timestamp.to_numpy()[native]) and
                    np.array_equal(z['y'],y[native]) and np.isfinite(z['s']).all(),key)
                s=np.full(len(d),np.nan)
                s[native]=z['s']
            replay[key]=dict(array=rel(path),sha256=digest(path),count=int(native.sum()),
                segment_blocks=int(d.segment_id.ne(d.segment_id.shift()).sum()),timestamp_label_exact=True,
                segment_mapping='unique processed timestamp, segment not stored in NPZ',score_source='original array')
            for support,ok in [('native',native),('common',common)]:
                header=dict(id=key,algorithm=r['algorithm'],fold=i,hours=h,configuration=k,weight=r['weight'],support=support)
                p,op,res,traces=assess(d,s,y,threshold,ok,eligible,start,end,event,h)
                prefix='' if support=='native' else 'common_'
                for metric in ['ap','auc','prevalence']:
                    require(abs(p[metric]-df.loc[key,prefix+metric])<1e-12,key+metric)
                ref=refs.loc[i,'evaluation',h,k if support=='native' else 'B']
                require(p['scored']==ref.ready and abs(op['days']-ref.exposure_days)<1e-9 and
                    abs(op['warning_fraction']*100-ref.window_pct)<1e-8,key+' exposure')
                replay[key][support+'_verified']=True
                points.append(dict(**header,**p))
                ops.append(dict(**header,**op))
                for name in tables:
                    tables[name].append(res[name].assign(**header))
                if support=='native':
                    warning,raw,active=traces
                    trace=LOCAL/(key+'.npz')
                    ix=warning
                    np.savez_compressed(trace,minutes=(d.timestamp.to_numpy()[ix]-onset.to_datetime64())/np.timedelta64(1,'m'),
                        score=s[ix],raw=raw[ix],active=active[ix],segment=d.segment_id.to_numpy()[ix].astype(str),
                        activation=d.timestamp.isin(res['event_matches'].Alert_start).to_numpy()[ix])
                    local[rel(trace)]=digest(trace)
        print(i,h,len(replay),flush=True)
    require(len(replay)==96 and digest(REG)==FROZEN,'completion')
    write(OP/'data_access_audit.json',dict(training=read(OP/'training_access.json'),evaluation=opened,
        allowed=list(registry['inputs']),evaluation_arrays=[v['array'] for v in replay.values()],heldout_opens=0))
    write(OP/'score_replay_verification.json',dict(registry=FROZEN,tolerance=1e-12,runs=replay,traces=local))
    pd.DataFrame(points).to_csv(OP/'point_metrics.csv',index=False)
    ops=pd.DataFrame(ops)
    ops.to_csv(OP/'operational_metrics.csv',index=False)
    for name,items in tables.items():
        pd.concat([item for item in items if len(item)] or items[:1],ignore_index=True).to_csv(OP/(name+'.csv'),index=False)
    for name,cols in [('sustained_warning',['active_before_s','longest_s','carry_in']),
                      ('exposure_summary',['exposure_s','days','warning_fraction','warning_s'])]:
        ops[['id','support','event']+cols].to_csv(OP/(name+'.csv'),index=False)
    merged=ops.merge(pd.DataFrame(points),validate='1:1')
    a,b=[merged[merged.support==k].set_index('id') for k in ['native','common']]
    out=b.copy()
    for c in ['scored','exposure_s','warning_s','warning_fraction']: out['lost_'+c]=a[c]-b[c]
    for c in ['detected','lead_min','workload']:out['delta_'+c]=b[c]-a[c]
    out.to_csv(OP/'common_support_metrics.csv')

if __name__=='__main__':run()
