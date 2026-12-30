"""Run from repository root with python -B -m scripts.failure_feasibility."""
import hashlib, json, sys, subprocess, platform, re
from pathlib import Path
from importlib.metadata import version
import pandas as pd
import numpy as np
import pyarrow.parquet as pq
from src.evaluate import monitored_intervals, warning_coverage, full_horizon

R=Path('reports')
D=R/'failure_prediction/feasibility/v1'
H=[1,6,12,24]
T=pd.Timestamp
hour=lambda h: pd.Timedelta(hours=h)
parts=['train','validation']
def dump(name,x):
    (D/name).write_text(json.dumps(x,indent=2,default=str),encoding='utf8')
def table(name,x):
    df=pd.DataFrame(x)
    df.to_csv(D/(name+'.csv'),index=False)
    return df
def digest(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def history():
    paths=list(Path('notebooks').glob('0[1-5]*'))+list(Path('configs').glob('*.*'))+list(Path('models').rglob('*.*'))+list(Path('src').rglob('*.py'))
    paths += [p for p in R.rglob('*') if p.is_file() and 'failure_prediction' not in p.parts]
    from scripts.notebook_history import evidence
    prior = D / 'before.json'
    frozen = json.loads(prior.read_bytes()) if prior.exists() else {}
    return {k:digest(evidence(k, frozen[k]) if k in frozen else p)
            for p in paths if p.is_file() for k in [p.as_posix()]}
def verify(snapshot):
    checks=[]
    def add(source,k,v):
        checks.append(dict(source=source,path=k,expected=v,actual=snapshot.get(k),match=snapshot.get(k)==v))
    for row in pd.read_csv(R/'model_comparison/model_registry.csv').itertuples():
        for k,v in json.loads(row.artifacts).items(): add(row.model,k,v)
        add(row.model,row.configuration,row.configuration_sha256)
    for folder in ['heldout_evaluation','anomaly_detection_final']:
        for m in (R/folder).glob('*manifest.json'):
            for k,v in json.loads(m.read_bytes()).items(): add(str(m),(m.parent/k).as_posix(),v)
    v=table('historical_verification',checks)
    print(v[~v.match][['source','path']].head(12),len(v),sum(~v.match))
def source(split,kind='processed'):
    if split not in parts or kind not in ['processed','model_ready']: raise PermissionError
    p=Path('data')/kind/(split+'.parquet')
    if p.resolve()!=p.absolute(): raise PermissionError
    return p
def category(n,f=''):
    if re.search('failure|future|post[_ -]?event|lead|target|next_|centered|bfill',n,re.I): return 'Prohibited'
    if n in ['timestamp','segment_id','dataset_split']: return 'Metadata only'
    if n in ['state_duration_seconds','state_observation_count','operating_state']: return 'Investigate'
    if 'state_features'==f: return 'Reference dependent'
    if 'anomaly' in n or 'missing' in n or f=='Data_quality': return 'Leakage risk'
    if f in ['original_sensors','lag_features','rolling_features','change_features','digital_features','ewm_features','interaction_features','robust_features','robust_aux_features']: return 'Causal candidate'
    return 'Investigate'
def features():
    a=pd.read_csv(R/'selected_feature_registry.csv')
    all_features=pd.read_csv(R/'global_feature_availability.csv',usecols=['Feature','Feature_family'])
    names=dict(zip(all_features.Feature,all_features.Feature_family))
    names.update(zip(a.Feature,a.Feature_family))
    names.update({n:'lag_features' for n in pd.read_csv(R/'feature_redundancy_report.csv').Removed_feature if '_lag_' in n})
    assert len(names)==856 and len(a)==527
    for r in pd.read_csv(R/'feature_registry.csv').itertuples():
        names.setdefault(r.Column,'original_sensors' if r.Allowed_as_input else r.Role)
    for n in ['future_sensor','future_statistics','post_failure_information','time_to_failure','anomaly_scores','missingness_indicator','unverified_external_input']: names[n]='policy'
    return table('feature_leakage_audit',[dict(feature=n,family=f,selected=n in set(a.Feature),decision=category(n,f)) for n,f in names.items()])
def expected(t,events,h,b,g):
    active=pd.Series(False,index=t.index)
    who=pd.Series('',index=t.index)
    for e in events.sort_values('start',ascending=False).itertuples():
        active |= t.between(e.start,e.end)
        who.loc[(t<e.start)&(t+h>=e.start)]=e.event_id
    ok=~active & full_horizon(t,b,g,h)
    return active,who,who.ne('').astype('Int8').where(ok)
def ratio(a,b): return a/b if b else np.nan
def nested(x,y): return int((x>y).sum())
def purge(t,h,b): return t+h<b
def separated(events,b,h): return not ((events.start-h<b)&(events.end>=b)).any()
def audit():
    cfg=json.loads(Path('configs/preprocessing_config.json').read_bytes())
    split=pd.read_csv(R/'split_summary.csv').set_index('dataset_split')
    g=T(split.loc['test','End_time'])
    edges=[T(split.loc['train','Start_time']),T(cfg['validation_start']),T(cfg['test_start'])]
    ev=pd.read_csv(R/'failure_events.csv',parse_dates=['start','end'],index_col=0)
    ev['partition']=np.select([ev.start<edges[1],ev.start<edges[2]],parts,'locked')
    ev['duration']=ev.end-ev.start
    ev['hours_from_partition_start']=[(s-edges[i])/hour(1) for s,i in zip(ev.start,[edges.index(max(x for x in edges if x<=s)) for s in ev.start])]
    ev['nominal_hours']='1/6/12/24'
    assert ev.partition.tolist()==['train','train','validation','locked']
    table('event_inventory',ev)
    rows=[]; quality=[]; supports=[]; folds=[]; dep=[]; schemas={}
    for i,p in enumerate(parts):
        a,b=edges[i:i+2]
        for kind in ['processed','model_ready']:
            pf=pq.ParquetFile(source(p,kind))
            schemas[kind+'/'+p]=dict(rows=pf.metadata.num_rows,targets=[c for c in pf.schema.names if 'failure_within' in c])
        d=pd.read_parquet(source(p),columns=['timestamp','segment_id','failure_label','next_failure_event_id','TP2','COMP','dataset_split']+cfg['target_columns'][1:])
        t=d.timestamp
        assert t.ge(a).all() and t.lt(b).all() and d.dataset_split.eq(p).all() and len(t)==split.loc[p,'Observations']
        monitored_intervals(d,20)
        adj=t.diff().le(hour(20/3600)) & d.segment_id.eq(d.segment_id.shift())
        dep.append(dict(split=p,adjacent_pairs=adj.sum(),breaks=(~adj).sum()-1,TP2_lag1=d.TP2[adj].corr(d.TP2.shift()[adj]),COMP_changes=(d.COMP.ne(d.COMP.shift())&adj).sum()))
        prev=None
        for k in H:
            h=hour(k)
            active,who,y=expected(t,ev,h,b,g)
            x=d[f'failure_within_{k}h']
            pos=x.eq(1).fillna(False)
            n=x.count(); m=pos.sum()
            q=dict(split=p,hours=k,active=active.sum(),boundary_nonactive=((~active)&~purge(t,h,b)).sum(),active_errors=(d.failure_label.fillna(-1)!=active.astype(int)).sum(),label_errors=(x.fillna(-1)!=y.fillna(-1)).sum(),id_errors=(pos&who.ne(d.next_failure_event_id.fillna(''))).sum(),joint_previous=0 if prev is None else (prev.notna()&x.notna()).sum(),inversions=0 if prev is None else nested(prev,x),adjacent_positive_pairs=(adj&pos&pos.shift(fill_value=False)).sum())
            quality.append(q)
            prev=x
            cov=warning_coverage(ev,monitored_intervals(d[x.notna()],20),a,b,g,h)
            for r in cov.to_dict('records'):
                z=t[pos&who.eq(r['Event'])]
                supports.append(dict(split=p,**r,positive=len(z),first=z.min(),last=z.max()))
            rows.append(dict(split=p,hours=k,eligible=n,positive=m,negative=n-m,unavailable=len(t)-n,prevalence=ratio(m,n),imbalance=ratio(n-m,m),always_negative=ratio(n-m,n),events=who[pos].nunique(),min_coverage_pct=cov.Coverage_pct.min()))
            cut=edges[1] if i else T('2020-05-01')
            fit=pd.read_parquet(source('train'),columns=[x.name])[x.name] if i else x[purge(t,h,cut)]
            hold=x if i else x[t>=cut]
            folds.append(dict(hours=k,train_start=edges[0],exclusive_maturity_cut=cut-h,evaluation_start=cut,evaluation_end=edges[2] if i else b,fit_events='F1/F2' if i else 'F1',eval_event='F3' if i else 'F2',purged_nonmissing=0 if i else x[t.lt(cut)&~purge(t,h,cut)].count(),fit_pos=fit.sum(),fit_neg=fit.count()-fit.sum(),eval_pos=hold.sum(),eval_neg=hold.count()-hold.sum(),separate=separated(ev,cut,h)))
    dump('schemas.json',schemas)
    table('dependency',dep)
    v=table('target_quality_summary',quality)
    print(v.to_string(index=False))
    assert not v[['active_errors','label_errors','id_errors','inversions']].any().any()
    s=table('event_support_summary',supports)
    print(s[['Event','Expected_hours','Coverage_pct','positive']])
    z=table('horizon_feasibility',rows)
    table('class_imbalance_summary',z.drop(columns=['events','min_coverage_pct']))
    f=table('proposed_temporal_folds',folds)
    assert f.separate.all() and (f[['fit_pos','fit_neg','eval_pos','eval_neg']]>0).all().all()
    w=z.pivot(index='hours',columns='split').reset_index()
    w.columns=['_'.join(c).strip('_') for c in w.columns]
    for key,value in dict(leakage='Labels pass conditional on log coverage. Rebuild fold features',validation='Two exploratory cuts, one event each',modeling='Exploratory only after approval',calibration='Defer',reliability='No transfer evidence beyond one validation event',action='Obtain independent events before reliability claims').items(): w[key]=value
    table('feasibility_decision_matrix',w)
    for r in f.itertuples():
        for side,p in [('fit','train'),('eval','validation')]:
            if r.eval_event=='F3':
                row=z[(z.split==p)&(z.hours==r.hours)].iloc[0]
                assert (getattr(r,side+'_pos'),getattr(r,side+'_neg'))==(row.positive,row.negative)
    features()
if __name__=='__main__':
    D.mkdir(parents=True,exist_ok=True)
    snap=history()
    if not (D/'before.json').exists(): dump('before.json',snap)
    assert snap==json.loads((D/'before.json').read_bytes())
    verify(snap)
    dump('environment.json',dict(python=sys.version,platform=platform.platform(),packages={n:version(n) for n in ['numpy','pandas','pyarrow','matplotlib','scikit-learn','joblib','pytest','scipy','tabulate']},git=[subprocess.check_output(['git',*args],text=True) for args in [['status','-sb'],['rev-parse','HEAD']]],notebooks=[(p.name,p.stat().st_size) for p in Path('notebooks').glob('*.ipynb')]))
    audit()



