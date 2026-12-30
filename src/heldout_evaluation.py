"""Frozen Step 15 harness. Run from the repository root with Anaconda Python."""
import ast, csv, hashlib, importlib.metadata, json, platform, subprocess, time, unittest
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import psutil
from sklearn import metrics
from . import isolation_forest as iso, pca_detector as pca, state_aware as state
from . import evaluate as ev

ROOT=Path(__file__).resolve().parents[1]
from scripts.notebook_history import notebook
NB='notebooks/05_anomaly_detection.ipynb'
BASE='0ba27987d794e47427336f61821c5281b8e09357'
MC='reports/model_comparison/'
OUT=ROOT/'reports/heldout_evaluation'
DIG='3d393f73ebd0c0bda7cbe3b601ab5c255514aba2f597036f9fe20698c5528c95'
IDS=['Global','IF-C','PCA-C']
CUT=dict(zip(IDS,[(3.1443386793426074,)*2,(.5849131839654956,.5897753818143452),(.4072845704205488,.4114262901790516)]))
SC=['primary_full','primary_common','budget_common','budget_full']
H=pd.Timedelta(hours=24)
def check(ok,msg):
    if not ok: raise ValueError(msg)
def now(): return datetime.now(timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT)
def read(p): return json.loads((ROOT/p).read_bytes())
def serial(d): return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def validate(raw,digest=DIG):
    check(sha(raw)==digest,'protocol hash')
    d=json.loads(raw)
    check(serial(d)==raw,'serialization')
    return d
def verify(path,h):
    check(sha((ROOT/path).read_bytes())==h,str(path))
def roles(d):
    check(d['eligible']==IDS and d['reference']==IDS[:1] and d['challengers']==IDS[1:] and
          d['winner'] is None and not d['production_ready'],'candidate contract')
def cut(m,s):
    check(s in SC and m in IDS,'unauthorized scenario')
    return CUT[m][s.startswith('budget')]
def auth(a):
    check(a and a.get('approved_sha256')==DIG and a.get('candidates')==IDS and
          a.get('verified') is True and a.get('authorization')==APPROVAL,'authorization')
APPROVAL='I authorize Step 15 held-out test access exclusively for:\n\n1. Global Z-score.\n2. Isolation Forest C.\n3. PCA-C.'
def schema(r):
    check(iso.schema_id(r['features'])==r['schema_sha256'],'ordered schema')
def markdown(text,d):
    parts=text.split('\n\n')
    check(parts[:3]==['# Frozen held-out research protocol',d['status'],DIG] and
          parts[3]=='Global is the reference. Both temporal challengers remain provisional.','header')
    parsed={'models':[]}
    for part in parts[4:]:
        if part.startswith('## '):
            k=part[3:].replace(' ','_')
            if k in IDS:
                current={}
                parsed['models'].append(current)
            else:
                current=[]
                parsed[k]=current
        elif part.startswith('- **'):
            k,v=part[4:].split('**  ',1)
            t=d['models'][len(parsed['models'])-1][k]
            current[k]=v if isinstance(t,str) else ast.literal_eval(v)
        elif part.startswith('- '): current.append(part[2:])
        else:
            k,v=part[2:].split('**  ',1)
            k=k.replace(' ','_')
            parsed[k]=v if isinstance(d[k],str) else ast.literal_eval(v)
    check(parsed==d,'markdown mismatch')

def audit():
    """No dataset reads. Anchor historical checks in the original Git tree."""
    protocol=MC+'heldout_test_protocol.json'
    d=validate((ROOT/protocol).read_bytes())
    markdown((ROOT/(MC+'heldout_test_protocol.md')).read_text(encoding='utf8'),d)
    roles(d)
    roles(read(MC+'model_selection_decision.json'))
    check(d['scenarios']==SC and [r['model'] for r in d['models']]==IDS,'order')
    check(git('rev-parse','deb9065^{commit}').decode().strip()=='deb9065677d88db754e62f438fe1d59484034e72','baseline')
    cells=notebook(5)['cells']
    old=json.loads(git('show',BASE+':'+NB))['cells']
    check(cells[:len(old)]==old,'notebook history')
    entries=[]
    def record(group,path,h):
        verify(path,h)
        entries.append(dict(group=group,path=path,sha256=h,verified=True))
    for file,n in [('historical_integrity_manifest',449),('artifact_integrity_manifest',84)]:
        path=MC+file+'.json'
        check((ROOT/path).read_bytes()==git('show',BASE+':'+path),'manifest changed')
        items=read(path)
        check(len(items)==n,'manifest count')
        for k,h in items.items(): record(file,k,h)
    for k,h in d['sources'].items():record('source',k,h)
    for i,h in d['helper_hashes'].items():
        check(sha(''.join(cells[int(i)]['source']).encode())==h,'helper '+i)
        entries.append(dict(group='helper',path=NB+'#'+i,sha256=h,verified=True))
    env={k:platform.python_version() if k=='python' else importlib.metadata.version(k) for k in d['models'][0]['runtime']}
    for r in d['models']:
        m=r['model']
        check(r in read(MC+'model_registry.json') and env==r['runtime'],m+' registry/runtime')
        check((r['threshold'],r['budget_threshold'])==CUT[m] and
              (r['persistence_seconds'],r['max_gap_seconds'],r['horizon_hours'])==(30,20,24)
              and r['direction']=='higher, strict >' and r['missing']=='break runs and exposure for unavailable scores','policy')
        schema(r)
        record('config',r['configuration'],r['configuration_sha256'])
        for path,h in r['artifacts'].items():record(m,path,h)
        cfg=read(r['configuration'])
        cfg=cfg['detector'] if m=='Global' else cfg
        check(cfg.get('features',cfg.get('sensors'))==r['features'] and cfg['threshold']==CUT[m][0],m)
    return d,env,entries

def helpers():
    scope=dict(pd=pd,np=np,json=json,iso=iso,Path=Path)
    cells=notebook(5)['cells']
    for i in [1,3,135,165,178,280]:
        for node in ast.parse(''.join(cells[i]['source'])).body:
            if isinstance(node,ast.FunctionDef) and node.name in {
                'resolve_project_root','calculate_zscore_anomalies','apply_alert_persistence',
                'identify_alert_episodes','if_episodes'}:
                exec(compile(ast.Module([node],type_ignores=[]),f'cell{i}','exec'),scope)
    check(scope['resolve_project_root'](ROOT)==ROOT,'root')
    return scope

class Run:
    def __init__(self,out=OUT):
        self.out=Path(out)
        self.ready=False
        self.start=time.perf_counter()
        self.phases=[]
        self.log=[]
    def save(self,name,obj):
        (self.out/(name+'.json')).write_bytes(serial(obj))
    def csv(self,name,data):
        pd.DataFrame(data).to_csv(self.out/(name+'.csv'),index=False,na_rep='NA',float_format='%.17g')
    def checkpoint(self,n,functions,scope,issues,tests='pending phase 5'):
        audit()
        mem=psutil.Process().memory_info()
        self.phases.append(dict(phase=n,utc=now(),status='passed',functions=functions,seconds=time.perf_counter()-self.start,
            peak_process_bytes=getattr(mem,'peak_wset',mem.rss),tests=tests,integrity='449 + 84 and frozen inputs verified',
            access=scope,limitations=issues))
        self.csv('phase_checkpoints',self.phases)
        self.start=time.perf_counter()
    def phase1(self):
        self.out.mkdir(parents=True,exist_ok=False)
        self.d,env,entries=audit()
        self.scope=helpers()
        self.rows=self.d['models']
        self.csv('frozen_artifact_verification',entries)
        self.csv('feature_schema_verification',[dict(model=r['model'],ordered=json.dumps(r['features']),sha256=r['schema_sha256'],verified=True) for r in self.rows])
        self.save('environment_information',env)
        self.save('protocol_verification',dict(raw=DIG,serialized=DIG,markdown_equal=True,policy='strict >, 30 s, 20 s gap, 24 h',original_status=self.d['status'],
            documents={p.name:sha(p.read_bytes()) for p in ROOT.glob('CODEX_STEP_14*.md')}))
        self.approval=dict(approved_sha256=DIG,protocol=MC+'heldout_test_protocol.json',authorization=APPROVAL,
            source='Project owner Step 15 request section 1, explicit approval of this digest',candidates=IDS,
            restrictions='No fitting, tuning, selection, changes to frozen files, or additional detectors',
            permitted_scope='Projected test inputs, state context, labels, processed timestamps and documented events only',
            verified=True,recorded_utc=now(),head=git('rev-parse','HEAD').decode().strip(),environment=env)
        self.save('authorization_record',self.approval)
        auth(read(self.out/'authorization_record.json'))
        self.checkpoint(1,'Run.phase1, audit, helpers','none','Earlier full-dataset EDA')
        self.ready=True

    def resume(self):
        """Resume the separately executed first gate only before the first data read."""
        check(not (self.out/'dataset_access_log.csv').exists(),'use a fresh output directory')
        self.approval=read(self.out/'authorization_record.json')
        auth(self.approval)
        self.d,env,_=audit()
        check(self.approval['environment']==env and self.approval['head']==git('rev-parse','HEAD').decode().strip(),'environment')
        self.rows=self.d['models']
        self.scope=helpers()
        self.phases=pd.read_csv(self.out/'phase_checkpoints.csv').to_dict('records')
        check(len(self.phases)==1,'resume')
        self.ready=True

    def load(self,path,cols,purpose):
        check(self.ready,'closed gate')
        a=read(self.out/'authorization_record.json')
        auth(a)
        check(a==self.approval,'record changed')
        permitted(path,cols,self.rows[1]['features'])
        entry=dict(timestamp=now(),path=path,columns=json.dumps(cols),purpose=purpose,
                   function='Run.load',authorized=True,rows=None)
        self.log.append(entry)
        self.csv('dataset_access_log',self.log)
        if path==EVENTS:
            x=pd.read_csv(ROOT/path,usecols=cols,parse_dates=['start'])
        else:
            x=pd.read_parquet(ROOT/path,columns=cols)
        entry['rows']=len(x)
        self.csv('dataset_access_log',self.log)
        check(list(x)==cols,'projection')
        return x.reset_index(drop=True)

    def phase2(self):
        audit()
        self.names=self.rows[1]['features']
        check(self.names==self.rows[2]['features'],'temporal schema')
        self.x=x=self.load(TEST,iso.META+self.names+iso.DIGITAL,'inference and state diagnostics')
        t=x.timestamp
        self.t=t
        config=read('configs/preprocessing_config.json')
        self.start_time=start=pd.Timestamp(config['test_start'])
        orig=self.load(PROC,['timestamp'],'original processed endpoint').timestamp
        check(orig.is_monotonic_increasing and orig.is_unique and orig.min()>=start,'processed time')
        G=orig.max()
        B=G+pd.Timedelta(1,unit=orig.dt.unit)
        self.bounds=dict(start=start,boundary=B,ground_end=G,horizon=H,max_gap=20)
        check(pd.Timestamp(config['validation_start'])<start and
              pd.Timestamp(read(self.rows[0]['configuration'])['exclusive_B'])==start,'split')
        check(t.is_monotonic_increasing and t.is_unique and t.isin(orig).all() and t.min()>=start
              and x.segment_id.notna().all() and x.segment_id.is_monotonic_increasing,'chronology')
        gap=t.diff().dt.total_seconds()
        self.gap=gap
        self.states=state.encode(x)
        self.csv('test_data_quality',[dict(feature=c,missing=x[c].isna().sum(),infinite=np.isinf(x[c]).sum(),
            invalid_binary=(~x[c].isin([0,1])).sum() if c in iso.DIGITAL else 0) for c in self.names+iso.DIGITAL])
        self.csv('sampling_intervals',gap.value_counts().sort_index().rename_axis('seconds').reset_index(name='count'))
        self.scores={}
        self.models={}
        costs=[]
        for r in self.rows:
            m=r['model']
            before=time.perf_counter()
            data=x[iso.META+r['features']]
            good=iso.valid_rows(data,r['features'])
            path=ROOT/next(iter(r['artifacts']))
            verify(path,next(iter(r['artifacts'].values())))
            cfg=read(r['configuration'])
            model=state.read_global(path) if m=='Global' else (iso if m=='IF-C' else pca).load_trusted(path,cfg)
            self.models[m]=model
            start_score=time.perf_counter()
            if m=='Global':
                copy=model.copy(deep=True)
                z,s,dom=self.scope['calculate_zscore_anomalies'](data.loc[good],model.Mean,model.Std)
                self.z=z.reindex(x.index)
                self.dom=dom.reindex(x.index)
                self.signed=self.z.where(self.z.abs().eq(s,axis=0)).bfill(axis=1).iloc[:,0]
                out=data[iso.META].copy()
                out['anomaly_score']=s
                out['dominant_sensor']=self.dom
                out['signed_dominant_z']=self.signed
                out['scoring_status']=np.where(good,'scored','unscorable')
                check(copy.equals(model),'parameters')
            elif m=='IF-C':
                out=iso.score(model,data,r['experiment'])
            else:
                check(model['k']==11,'retained components')
                out=pca.score(model,data)
                self.t2=out.hotelling_t2
                self.spe=out.squared_prediction_error
                np.testing.assert_allclose(self.spe,30*out.anomaly_score,rtol=1e-12)
            elapsed=time.perf_counter()-start_score
            align(data,out)
            s=out.anomaly_score
            check(np.array_equal(np.isfinite(s),good),'valid mask')
            self.scores[m]=s.copy()
            costs.append(dict(model=m,projection_load_seconds=start_score-before,score_seconds=elapsed,
                valid=good.sum(),rows_per_second=good.sum()/elapsed,score_sha256=score_hash(s),
                artifact_bytes=path.stat().st_size))
            self.csv('computational_metrics',costs)
        self.common=intersection(self.scores)
        labels=self.load(TEST,iso.META+iso.LABELS,'evaluation after score hashes')
        align(x,labels)
        check(labels.failure_label.eq(0).all() and labels.failure_within_24h.isin([0,1]).all(),'labels')
        self.y=labels.failure_within_24h.astype(int)
        self.events=self.load(EVENTS,['event_id','start'],'documented event metadata')
        self.events=self.events[self.events.start.between(start,B,inclusive='left')]
        self.meta=dict(rows=len(x),expected_rows=364956,first=str(t.min()),last=str(t.max()),dtype=str(t.dtype),
            processed_rows=len(orig),B=str(B),G=str(G),start=str(start),assumed_G=True,duplicates=int(t.duplicated().sum()),
            segments=x.segment_id.nunique(),gaps=int((gap>20).sum()),max_gap_s=float(gap.max()),median_s=float(gap.median()),
            positive=int(self.y.sum()),negative=int((self.y==0).sum()),prevalence=float(self.y.mean()),
            common=int(self.common.sum()),full_horizon=int(ev.full_horizon(t,B,G,H).sum()),invalid_states=int(self.states.isna().sum()),
            feature_provenance=read(self.rows[1]['configuration']).get('feature_provenance'))
        self.save('test_partition_metadata',self.meta)
        self.scope.update(if_val=x[iso.META],if_states={'validation':self.states},if_cfg=read(self.rows[0]['configuration'])['detector'])
        self.ready=False
        self.checkpoint(2,'Run.phase2, load, frozen scoring','four logged projections','G assumed. No upstream regeneration')

TEST='data/model_ready/test.parquet'
PROC='data/processed/test.parquet'
EVENTS='reports/failure_events.csv'
def permitted(path,cols,names):
    allowed={TEST:[iso.META+names+iso.DIGITAL,iso.META+iso.LABELS],PROC:[['timestamp']],EVENTS:[['event_id','start']]}
    check(cols in allowed.get(path,[]),'unauthorized projection')
def align(a,b):
    check(a[iso.META].equals(b[iso.META]),'alignment')
def score_hash(s):
    return sha(s.where(np.isfinite(s),np.nan).to_numpy(dtype='<f8').tobytes())
def intersection(scores):
    check(list(scores)==IDS,'candidates')
    return np.isfinite(pd.DataFrame(scores)).all(axis=1)

def ratio(a,b): return a/b if b else np.nan
def decisions(s,t):
    return iso.decisions(s,t).astype('Int8').where(np.isfinite(s))
def points(y,s,t):
    valid=np.isfinite(s)
    y,s=y[valid],s[valid]
    flag=s.gt(t)
    tn,fp,fn,tp=map(int,metrics.confusion_matrix(y,flag,labels=[0,1]).ravel())
    recall=ratio(tp,tp+fn)
    spec=ratio(tn,tn+fp)
    check(tp+fp==flag.sum() and tp+fn==y.sum(),'counts')
    return dict(tp=tp,fp=fp,tn=tn,fn=fn,precision=ratio(tp,tp+fp),recall=recall,specificity=spec,
        f1=ratio(2*tp,2*tp+fp+fn),balanced_accuracy=(recall+spec)/2,
        roc_auc=metrics.roc_auc_score(y,s) if y.nunique()==2 else np.nan,
        average_precision=metrics.average_precision_score(y,s) if y.sum() else np.nan,
        prevalence=y.mean(),normal_exceedance=ratio(fp,tn+fp),coverage=valid.mean(),rows=len(s))

def phase3(run):
    """Evaluate twelve independent streams, retaining continuity breaks."""
    run.start=time.perf_counter()
    run.results={}
    run.data={}
    x=run.x
    check(run.meta['full_horizon']==len(x),'boundary')
    tables={k:[] for k in ['threshold_verification','point_level_comparison','persistence_comparison',
        'operational_comparison','scoring_coverage','score_distribution_summary']}
    for scenario in SC:
        for m in IDS:
            key=dict(model=m,scenario=scenario)
            s=run.scores[m].where(run.common) if scenario.endswith('common') else run.scores[m]
            mask=s.notna()
            threshold=cut(m,scenario)
            pt=points(run.y,s,threshold)
            flags=decisions(s,threshold)
            tables['threshold_verification'].append(dict(**key,threshold=threshold,finite=mask.sum(),
                above=s.gt(threshold).sum(),equal=s.eq(threshold).sum(),below=s.lt(threshold).sum(),
                normal_above=pt['fp'],positive_above=pt['tp'],normal_rate=pt['normal_exceedance'],
                overall_rate=flags.mean(),decision_sha256=sha(flags.fillna(-1).to_numpy('int8').tobytes())))
            tables['point_level_comparison'].append(dict(**key,threshold=threshold,**pt))
            tables['score_distribution_summary'].append(dict(**key,mean=s.mean(),std=s.std(),minimum=s.min(),median=s.median(),maximum=s.max()))
            mon,episodes,pers,active=run.scope['if_episodes'](s,threshold)
            check(pers['raw']==flags.sum() and len(mon)==mask.sum(),'persistence')
            result=ev.evaluate_alerts(mon,episodes,run.events,**run.bounds)
            op=result['operational_metrics'].to_dict()
            days=op['Evaluable_monitored_days']
            if not run.results: run.base_seconds=days*86400
            matches=result['event_matches']
            ep=result['episode_evaluation']
            check(matches.Episode_id.is_unique and len(ep)==pers['episodes'],'episode identities')
            op.update(Monitoring_coverage_pct=100*op['Evaluable_monitored_seconds']/run.base_seconds,
                warning_pct=result['warning_coverage'].Coverage_pct.mean(),lead_seconds=matches.Lead_time_seconds.max(),
                longest_s=ep.loc[ep.Matched,'Duration_seconds'].max(),total_per_day=ratio(len(ep),days))
            tables['operational_comparison'].append(dict(**key,**op))
            tables['persistence_comparison'].append(dict(**key,**pers))
            tables['scoring_coverage'].append(dict(**key,total=len(s),valid=mask.sum(),excluded=(~mask).sum(),
                positive=run.y[mask].sum(),negative=(run.y[mask]==0).sum(),coverage=mask.mean(),
                warning_pct=op['warning_pct'],seconds=op['Evaluable_monitored_seconds']))
            run.results[m,scenario]=result
            run.data[m,scenario]=dict(**pt,**op,**pers)
            for name,df in result.items():
                if isinstance(df,pd.DataFrame):
                    tables.setdefault(name,[]).extend(df.assign(**key).to_dict('records'))
    run.tables={k:pd.DataFrame(v) for k,v in tables.items()}
    for k,df in run.tables.items():
        if not len(df.columns):
            df=pd.DataFrame(columns=['model','scenario',*result[k].columns])
            run.tables[k]=df
        run.csv(k,df)
    run.csv('common_population_summary',run.tables['scoring_coverage'].query("scenario=='primary_common'"))
    run.checkpoint(3,'phase3, points, if_episodes, evaluate_alerts','in memory only','Conditional coverage')

def delta(a,b,scale=1):
    return (b-a)*scale,100*ratio(b-a,a)
def conclusion():
    return dict(eligible=IDS,reference=IDS[:1],challengers=IDS[1:],winner=None,production_ready=False,
        conclusion='One partially observed event. Earliest and sustained warning differ. No general reliability estimate.')
def episode_detail(run,m,sc):
    """Recover the raw start without crossing any break. Preserve all activations."""
    s=run.scores[m].where(run.common) if sc.endswith('common') else run.scores[m]
    threshold=cut(m,sc)
    raw=s.gt(threshold)
    t=run.t
    br=run.gap.gt(20)|run.x.segment_id.ne(run.x.segment_id.shift())
    result=run.results[m,sc]
    links=result['event_matches'].set_index('Episode_id')
    rows=[]
    positions=pd.Index(t)
    for e in result['episode_evaluation'].itertuples():
        i,j=positions.get_loc(e.Alert_start),positions.get_loc(e.Last_active_time)
        k=i
        while k>0 and not br.iat[k] and raw.iat[k-1]: k-=1
        elapsed=(t.iat[i]-t.iat[k]).total_seconds()
        check(elapsed>=30 and (t.iat[i-1]-t.iat[k]).total_seconds()<30 and
              not br.iloc[k+1:j+1].any() and raw.iloc[k:j+1].all() and j-i+1==e.Observations,'run')
        peak=s.iloc[i:j+1].idxmax()
        values=run.x.loc[peak,iso.ANALOG].astype(float).to_dict()
        r=dict(model=m,scenario=sc,episode=e.alert_episode_id,status=e.Status,raw_start=t.iat[k],
            activation=t.iat[i],last=t.iat[j],qualification_s=elapsed,post_s=e.Duration_seconds,
            run_s=elapsed+e.Duration_seconds,active_rows=e.Observations,peak=e.Max_anomaly_score,
            mean=e.Mean_anomaly_score,peak_ratio=e.Max_anomaly_score/threshold,peak_row=peak,peak_time=t.iat[peak],
            states=e.State_counts,transitions=int(run.states.iloc[k:j+1].ne(run.states.iloc[k:j+1].shift()).sum()-1),
            missing_nearby=s.iloc[max(0,k-6):j+7].isna().sum(),**values)
        if e.Matched:
            link=links.loc[e.alert_episode_id]
            r.update(event=link.Event,onset=link.Failure_start,lead_s=link.Lead_time_seconds)
        for dur in [30,60,120,300]:
            pos=positions.searchsorted(t.iat[i]+pd.Timedelta(seconds=dur))
            r['confirmed_'+str(dur)]=t.iat[pos] if pos<=j else pd.NaT
        rows.append(r)
    return rows

def phase4(run):
    run.start=time.perf_counter()
    details=pd.DataFrame([row for m,sc in run.results for row in episode_detail(run,m,sc)])
    g=details.model.eq('Global')
    details.loc[g,'dominant']=run.dom.iloc[details.loc[g,'peak_row']].values
    details.loc[g,'signed_z']=run.signed.iloc[details.loc[g,'peak_row']].values
    pc=details.model.eq('PCA-C')
    idx=details.loc[pc,'peak_row'].to_numpy()
    q=pca.details(run.models['PCA-C'],run.x.loc[idx,run.names])
    np.testing.assert_allclose(q['squared'].sum(axis=1),run.spe.iloc[idx],rtol=1e-10,atol=1e-12)
    pct=pca.percentages(q['squared'])
    np.testing.assert_allclose(pct.sum(axis=1),100,atol=1e-8)
    details.loc[pc,'dominant']=np.array(run.names)[q['squared'].argmax(axis=1)]
    details.loc[pc,'T2']=q['t2']
    contributions=pd.DataFrame(dict(peak_row=np.repeat(idx,30),feature=np.tile(run.names,len(idx)),
        observed=q['z'].ravel(),reconstructed=q['estimate'].ravel(),squared=q['squared'].ravel(),percent=pct.ravel())).drop_duplicates()
    contributions['sensor']=contributions.feature.map(lambda f:next(a for a in iso.ANALOG if f.startswith(a)))
    run.csv('pca_contributions',contributions)
    run.csv('global_signed_z',run.z.loc[details.loc[g,'peak_row'].unique()].rename_axis('peak_row').reset_index())
    run.csv('episode_details',details)
    matches=details[details.status.eq('Matched')].copy()
    run.csv('matched_episode_details',matches)
    bands=[]
    for (m,sc),res in run.results.items():
        for e in res['event_detection'].itertuples():
            a=matches[(matches.model==m)&(matches.scenario==sc)&(matches.event==e.Event)]
            for band in ['single','multi_under_30',30,60,120,300]:
                if isinstance(band,int):
                    b=a[a.post_s>=band]
                    confirmed=b['confirmed_'+str(band)].min()
                else:
                    b=a[a.active_rows.eq(1) if band=='single' else a.active_rows.gt(1)&a.post_s.lt(30)]
                    confirmed=pd.NaT
                bands.append(dict(model=m,scenario=sc,event=e.Event,band=band,count=len(b),exists=bool(len(b)),
                    earliest_lead_s=b.lead_s.max(),first_confirmation=confirmed,
                    confirmed_lead_s=(e.Failure_start-confirmed).total_seconds()))
    run.csv('warning_reliability_comparison',bands)
    daily=details.groupby(['model','scenario',details.activation.dt.normalize().rename('day'),'status']).size().unstack(fill_value=0)
    days=pd.DatetimeIndex(run.t.dt.normalize().unique())
    daily=daily.reindex(pd.MultiIndex.from_product([IDS,SC,days],names=['model','scenario','day']),fill_value=0)
    run.csv('daily_workload',daily.reset_index())
    states=[]
    for (m,sc),res in run.results.items():
        s=run.scores[m].where(run.common) if sc.endswith('common') else run.scores[m]
        a=pd.DataFrame(dict(state=run.states,available=s.notna(),above=s.gt(cut(m,sc))))
        states.append(a.groupby('state',observed=True).sum().reset_index().assign(model=m,scenario=sc))
    run.csv('state_diagnostics',pd.concat(states))
    compare=[]
    for name in ['point_level_comparison','operational_comparison','persistence_comparison']:
        old=pd.read_csv(ROOT/MC/(name+'.csv'),float_precision='round_trip')
        for r in old[old.model.isin(IDS)].to_dict('records'):
            m,sc=r['model'],r['scenario']
            current=run.data[m,sc]
            for k in current.keys() & r.keys():
                if k=='threshold': continue
                scale=100 if k in ['coverage','normal_exceedance','precision','recall','specificity','prevalence'] else 1
                diff,relative=delta(r[k],current[k],scale)
                compare.append(dict(model=m,scenario=sc,metric=k,validation=r[k],test=current[k],
                    change=diff,change_unit='percentage points' if scale==100 or k.endswith('_pct') else 'native',
                    relative_pct=relative))
    comp=pd.DataFrame(compare).sort_values(['scenario','model','metric'])
    run.csv('validation_test_comparison',comp)
    run.csv('generalization_summary',comp[comp.scenario.eq('primary_full')])
    allrows=pd.DataFrame([dict(model=m,scenario=sc,threshold=cut(m,sc),**v) for (m,sc),v in run.data.items()])
    run.csv('diagnostic_threshold_comparison',allrows)
    run.csv('candidate_assessment',allrows[allrows.scenario=='primary_full'].assign(
        role=['reference','challenger','challenger'],inference='verified',production_ready=False,
        explanation=['signed Z','isolation path score','squared residual'],evidence='one partial event'))
    run.save('research_conclusion',conclusion())
    for r in run.rows:
        m=r['model']
        folder=run.out/m
        folder.mkdir()
        run.save(m+'/frozen_reference',r)
        for k,df in {**run.tables,'warning_bands':pd.DataFrame(bands),'episode_details':details,'matched':matches}.items():
            run.csv(m+'/'+k,df[df.model==m])
    run.checkpoint(4,'phase4, episode_detail, delta','memory and validation reports','Historical common set used eight models. Test uses three.')

def comparable(run):
    """Normalize the common denominator in a separate report, preserving the initial export."""
    df=pd.read_csv(run.out/'validation_test_comparison.csv',float_precision='round_trip')
    old=pd.read_csv(ROOT/MC/'scoring_coverage.csv')
    a=float(old.common.iloc[0]/old.total.iloc[0])
    ix=df.metric.eq('coverage') & df.scenario.str.endswith('common')
    df.loc[ix,'validation']=a
    df.loc[ix,'change']=100*(df.loc[ix,'test']-a)
    df.loc[ix,'relative_pct']=df.loc[ix,'change']/a
    run.csv('aligned_validation_test_comparison',df)
    run.save('reporting_audit',dict(utc=now(),first_read=run.log[0]['timestamp'],
        issue='Initial validation_test_comparison.csv used validation point coverage within common rows versus test coverage over all inputs in six common coverage rows.',
        remedy='Use aligned_validation_test_comparison.csv. Both denominators are total input rows. Original preserved. No effect on inference, populations or evaluation.',
        metadata='Before observation reads, PyArrow schema-only checks confirmed ns timestamps and required field names on both test paths after phase 1. Access CSV records projections returning data.'))

def figures(run):
    """Bound observation plots. Curves and all aggregate quantities use full inputs."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                         'axes.grid':True,'grid.alpha':.18,'figure.dpi':105})
    colors=['#165777','#b45025','#188569']
    out=run.out/'plots'
    out.mkdir()
    index=[]
    def fig(n=1):
        f,axes=plt.subplots(n,1,figsize=(10,3.9 if n==1 else 2.05*n+1.5),squeeze=False)
        return f,axes[:,0]
    def save(f,name,title,note,scope='Global / IF-C / PCA-C   |   Primary, available rows'):
        f.suptitle(title+'\n'+scope,fontsize=11,color='#123850')
        f.text(.045,.025,note+'   •   One partial event. Descriptive only.',fontsize=8)
        f.tight_layout(rect=(.02,.065,.99,.96))
        f.savefig(out/(name+'.png'))
        plt.close(f)
        index.append(dict(file=name+'.png',title=title,scope=scope,interpretation=note))
    t=run.t
    y=run.y
    d=run.tables
    ep=pd.read_csv(run.out/'episode_details.csv',parse_dates=['activation'])
    ep=ep[ep.scenario=='primary_full']
    matched=ep[ep.status=='Matched']
    f,ax=fig(3)
    t.groupby(t.dt.normalize()).size().plot.bar(ax=ax[0],color=colors[0])
    ax[0].set_xticks([]);ax[0].set(xlabel='July to August, days in order',ylabel='Rows / observed date')
    for a,mask,title in zip(ax[1:],[run.gap<=20,run.gap>20],['Within continuity limit','Recording gaps']):
        a.hist(run.gap[mask],bins=35,color=colors[1],log=True)
        a.set(xlabel=title+' (seconds)',ylabel='Intervals (log)')
    save(f,'sampling','Recording coverage and interval distributions','Median 10 s. The 91 long gaps exclude time from exposure.')
    f,ax=fig(2)
    missing=run.x[run.names].isna().sum()
    missing.plot.bar(ax=ax[0],color=colors[0]);ax[0].set_xticks(range(30),range(1,31))
    ax[0].set(xlabel='Feature number in frozen temporal order',ylabel='Missing rows')
    ax[1].bar(['Negative','Positive'],y.value_counts().sort_index(),color=colors[:2])
    ax[1].set(ylabel='Rows',xlabel='Documented 24 h target')
    save(f,'quality','Temporal inputs and evaluation labels','Longer rolling features lose 2,777 rows. Positives occupy 1.69% of all rows.')
    f,ax=fig(2)
    for i,m in enumerate(IDS):
        valid=run.scores[m].notna()
        for a,mask in zip(ax,[valid,~valid]):
            z=t[mask]
            a.scatter(z.iloc[::max(1,len(z)//6000)],np.full(len(z.iloc[::max(1,len(z)//6000)]),i),s=4,color=colors[i])
            a.set(yticks=range(3),yticklabels=IDS,xlabel='Recording date')
    ax[0].set_ylabel('Available');ax[1].set_ylabel('Missing')
    save(f,'availability','Scoring availability and missing positions','Temporal availability equals the common mask. Available rows sampled for display.')
    for i,m in enumerate(IDS):
        s=run.scores[m]
        f,ax=fig(3)
        for label in [0,1]:
            ax[0].hist(s[y==label].dropna(),bins=80,log=True,alpha=.6,label='Target '+str(label))
        ax[0].legend();ax[0].set(ylabel='Rows (log)',xlabel='Score')
        sample=s.groupby(np.arange(len(s))//60).idxmax().dropna().astype(int)
        ax[1].scatter(t.iloc[sample],s.iloc[sample],s=2,color=colors[i])
        ax[1].set(ylabel='Peak score',xlabel='Date, maximum per 60 rows')
        a=ep[ep.model==m]
        ax[2].scatter(a.activation,a.peak,s=10,color=colors[i])
        ax[2].set(ylabel='Episode peak',xlabel='Activation date')
        for j,b in enumerate(ax):getattr(b,'axvline' if j==0 else 'axhline')(CUT[m][0],color='black',ls='--')
        save(f,m+'_scores',m+' score distribution, timeline and activations',
            ['30 ties remain below the strict decision boundary.','166 episodes follow 3,638 crossings.','78 episodes follow 3,234 crossings.'][i],m+'   |   Primary available, dashed cutoff')
    f,ax=fig(2)
    run.dom.value_counts().plot.bar(ax=ax[0],rot=0,color=colors[0])
    row=matched[matched.model=='Global'].iloc[0].peak_row
    run.z.loc[row].plot.bar(ax=ax[1],rot=0,color=colors[1])
    ax[0].set(ylabel='Dominant rows',xlabel='Sensor');ax[1].set(ylabel='Signed Z',xlabel='Sensor at first matched episode peak')
    save(f,'z','Global sensor deviations','DV_pressure dominates the first matched peak. Attribution does not identify cause.')
    c=pd.read_csv(run.out/'pca_contributions.csv')
    c=c[c.peak_row==matched[matched.model=='PCA-C'].iloc[0].peak_row]
    f,ax=fig(3)
    ax[0].plot(range(1,31),c.observed,label='Observed')
    ax[0].plot(range(1,31),c.reconstructed,label='Reconstructed')
    ax[0].legend();ax[0].set(xlabel='Feature number',ylabel='Standard units')
    ax[1].bar(range(1,31),c.percent);ax[1].set(xlabel='Feature number',ylabel='SPE share (%)')
    c.groupby('sensor').percent.sum().plot.bar(ax=ax[2],rot=0,color=colors[2])
    ax[2].set(ylabel='SPE share (%)',xlabel='Source sensor')
    save(f,'residual','PCA-C first matched peak','Motor current rolling variation contributes the largest squared residual.')
    f,ax=fig()
    ax[0].scatter(run.t2[::50],run.spe[::50],s=4,alpha=.35)
    ax[0].set(xlabel='Hotelling T²',ylabel='Squared prediction error')
    save(f,'spe','PCA-C subspace and residual diagnostics','Every 50th row. Only SPE divided by 30 drives alerts.')
    f,ax=fig(2)
    for i,m in enumerate(IDS):
        s=run.scores[m].dropna()
        for j,fn in enumerate([metrics.roc_curve,metrics.precision_recall_curve]):
            a,b,_=fn(y.loc[s.index],s)
            if j:a,b=b,a
            ax[j].plot(a,b,label=m,color=colors[i])
            ax[j].legend()
    ax[0].set(xlabel='False positive rate',ylabel='True positive rate')
    ax[1].set(xlabel='Recall',ylabel='Precision')
    save(f,'curves','ROC and precision–recall curves','All AP values exceed prevalence. No operating point selected from curves.')
    f,axes=plt.subplots(4,3,figsize=(10,10))
    for row,sc in zip(axes,SC):
        for a,m in zip(row,IDS):
            v=run.data[m,sc]
            cm=np.array([[v['tn'],v['fp']],[v['fn'],v['tp']]])
            a.imshow(np.log1p(cm),cmap='Blues',alpha=.45)
            for (i,j),val in np.ndenumerate(cm):a.text(j,i,str(val),ha='center')
            a.set(xticks=[0,1],yticks=[0,1],xlabel=m+' prediction',ylabel=sc+' truth')
    save(f,'confusion','Point classification counts','Negative rows dominate every scenario. Shading uses log counts.','All frozen scenarios')
    full=pd.DataFrame([dict(model=m,**run.data[m,'primary_full']) for m in IDS]).set_index('model')
    for name,fields,title,note in [
        ('rates',['precision','recall','f1','average_precision','prevalence'],'Point metrics and prevalence','Low point recall coexists with event detection.'),
        ('persistence',['raw','persistent','episodes'],'Readings and episodes','IF-C suppresses the greatest share of raw readings.'),
        ('workload',['Unmatched_episodes_per_monitored_day','total_per_day'],'Episodes per monitored day','Global generated the lowest review workload.'),
        ('matches',['Matched_episodes','Unmatched_episodes'],'Episode counts','56 IF-C matches refer to one event.'),
        ('coverage',['coverage','warning_pct'],'Coverage (%)','Row availability exceeds 99%, yet only about 71% of F4 was monitored.')]:
        f,ax=fig()
        display=full[fields].copy()
        if name=='coverage':display['coverage']*=100
        display.plot.bar(ax=ax[0],rot=0)
        ax[0].set(xlabel='Detector',ylabel={'rates':'Fraction','workload':'Episodes/day','coverage':'Percent'}.get(name,'Count'))
        save(f,name,title,note)
    f,ax=fig(3)
    for i,m in enumerate(IDS):
        z=matched[matched.model==m]
        ax[0].scatter(z.lead_s/3600,z.post_s,label=m,color=colors[i])
        ax[1].hist(ep.loc[ep.model==m,'post_s'],bins=30,alpha=.5,label=m,color=colors[i],log=True)
        ax[2].scatter(full.loc[m,'Monitoring_coverage_pct'],full.loc[m,'Unmatched_episodes_per_monitored_day'],label=m)
    ax[0].set(xlabel='Lead (hours)',ylabel='Active span (s)')
    ax[1].set(xlabel='All episode spans (s)',ylabel='Count (log)')
    ax[2].set(xlabel='Relative monitoring (%)',ylabel='Unmatched/day')
    for a in ax:a.legend()
    save(f,'reliability','Duration, lead and exposure','IF-C warns first but no matched episode lasts beyond 30 s.')
    daily=pd.read_csv(run.out/'daily_workload.csv',parse_dates=['day'])
    f,ax=fig(3)
    for a,m in zip(ax,IDS):
        z=daily[(daily.model==m)&(daily.scenario=='primary_full')]
        a.bar(z.day,z.Unmatched,label='Unmatched')
        a.bar(z.day,z.Matched,bottom=z.Unmatched,label='Matched')
        a.set(ylabel=m+' episodes',xlabel='Date');a.legend()
    save(f,'daily','Daily activations','Matches cluster on F4. Blank dates may lack exposure.')
    for e in run.events.itertuples():
        for minutes in [1440,60,30,10]:
            f,ax=fig(5)
            ix=t.between(e.start-pd.Timedelta(minutes=minutes),e.start,inclusive='left')
            hours=(t[ix]-e.start).dt.total_seconds()/60
            for a,m in zip(ax,IDS):
                a.scatter(hours,run.scores[m][ix],s=3)
                a.axhline(CUT[m][0],ls='--',color=colors[1]);a.set_ylabel(m+' score')
            ax[3].scatter(hours,run.x.DV_pressure[ix],s=3);ax[3].set_ylabel('DV pressure\nsource units')
            ax[4].scatter(hours,run.states.cat.codes[ix],s=3)
            ax[4].set(ylabel='Switch code',xlabel='Minutes relative to onset')
            for a in ax:a.set_xlim(-minutes,0)
            save(f,str(e.event_id)+'_'+str(minutes),f'{e.event_id}  |  Final {minutes} minutes','Dots show observed rows only. Dashed cutoffs alone do not establish persistence.')

    f,ax=fig(2)
    for a,field in zip(ax,['equal','above']):
        d['threshold_verification'].pivot(index='model',columns='scenario',values=field).plot.bar(ax=a,rot=0)
        a.set(ylabel=field+' (rows)',xlabel='Detector')
    save(f,'ties','Threshold ties and strict crossings','Global alone has exact ties on available rows.','Primary and diagnostic, full and common')
    f,ax=fig(3)
    for a,k in zip(ax,['normal_exceedance','lead_seconds','Unmatched_episodes_per_monitored_day']):
        allsc=pd.DataFrame({sc:[run.data[m,sc][k] for m in IDS] for sc in SC},index=IDS)
        allsc.plot.bar(ax=a,rot=0)
        a.set(ylabel={'normal_exceedance':'Normal fraction','lead_seconds':'Lead (s)'}.get(k,'Unmatched/day'),xlabel='Detector')
    save(f,'transfer','Diagnostic cutoffs and operational transfer','All detect F4. PCA-C lead falls to 5,996 s under its diagnostic cutoff.','Primary and diagnostic, full and common')
    general=pd.read_csv(run.out/'generalization_summary.csv')
    f,ax=fig(3)
    for a,field in zip(ax,['normal_exceedance','coverage','Unmatched_episodes_per_monitored_day']):
        general[general.metric==field].set_index('model')[['validation','test']].plot.bar(ax=a,rot=0)
        a.set(ylabel=field.replace('Unmatched_episodes_per_monitored_day','Unmatched/day'),xlabel='Detector')
    save(f,'shift','Validation to test','Normal exceedance fell for all three. PCA-C unmatched rate rose slightly.')
    f,ax=fig(2)
    for a,field in zip(ax,['lead_seconds','roc_auc']):
        general[general.metric==field].set_index('model')[['validation','test']].plot.bar(ax=a,rot=0)
        a.set(ylabel=field,xlabel='Detector')
    save(f,'lead','Lead and ranking across periods','PCA-C lost lead while ranking improved. Each period has a different event.')
    f,ax=fig(2)
    for a,period in zip(ax,['test','change']):
        fields=['precision','recall','f1','roc_auc','average_precision','balanced_accuracy']
        mat=general.pivot(index='model',columns='metric',values=period)[fields]
        if period=='change':mat[['precision','recall']]/=100
        a.imshow(mat,cmap='YlGnBu',aspect='auto',alpha=.55)
        a.set(yticks=range(3),yticklabels=mat.index,xticks=range(6),xticklabels=fields,ylabel=period+' (fraction)')
        for (i,j),v in np.ndenumerate(mat.values):a.text(j,i,f'{v:.3f}',ha='center')
    save(f,'heatmap','Test point metrics and absolute changes','ROC areas improved substantially. Correlated points limit inference.')
    f,ax=fig(2)
    for a,r in zip(ax,run.rows[1:]):
        z=pd.read_csv(ROOT/r['historical_report']/'score_distribution.csv').set_index('split').loc['validation']
        s=run.scores[r['model']]
        pd.DataFrame({'validation':[z['mean'],z['50%'],z['std']],'test':[s.mean(),s.median(),s.std()]},
            index=['Mean','Median','Standard deviation']).plot.bar(ax=a,rot=0)
        a.set(ylabel=r['model']+' score',xlabel='Distribution summary')
    save(f,'distributions','Temporal score distributions','PCA-C mean fell more than its median. No test cutoff estimated.','IF-C and PCA-C   |   Available rows before thresholding')
    f,ax=fig(2)
    for m in IDS:
        a=full.loc[m]
        ax[0].scatter(a.Unmatched_episodes_per_monitored_day,a.lead_seconds/3600,label=m)
    ax[0].legend();ax[0].set(xlabel='Unmatched/day',ylabel='Lead (hours)')
    full.suppression_pct.plot.bar(ax=ax[1],rot=0,color=colors)
    ax[1].set(ylabel='Suppression (%)',xlabel='Detector')
    save(f,'tradeoff','Workload, lead and suppression','IF-C combines the earliest activation with the highest daily burden.')
    run.csv('figure_index',index)

def tests(run):
    rows=[]
    loader=unittest.TestLoader()
    for path in sorted((ROOT/'tests').glob('test_*.py')):
        suite=loader.discover(str(ROOT/'tests'),pattern=path.name)
        result=unittest.TextTestRunner().run(suite)
        rows.append(dict(suite=path.stem,executed=result.testsRun,failures=len(result.failures),
            errors=len(result.errors),skips=len(result.skipped)))
        run.csv('automated_test_summary',rows)
        check(result.wasSuccessful() and not result.skipped,'suite '+path.name)
    return sum(r['executed'] for r in rows)

def inspect_outputs(run):
    from PIL import Image
    for path in run.out.rglob('*'):
        if path.suffix=='.csv':
            with path.open(encoding='utf8',newline='') as handle:
                rows=csv.reader(handle)
                header=next(rows)
                check(len(header)==len(set(header)) and all(header) and all(len(r)==len(header) for r in rows),path)
        if path.suffix=='.json':check(isinstance(read(path),(dict,list)),path)
        if path.suffix=='.png':
            with Image.open(path) as im:im.verify()
    for name in pd.read_csv(run.out/'figure_index.csv').file:
        check((run.out/'plots'/name).is_file(),name)
    for name in ['operational_comparison','point_level_comparison','threshold_verification','scoring_coverage',
                 'persistence_comparison','diagnostic_threshold_comparison']:
        df=pd.read_csv(run.out/(name+'.csv'))
        check(len(df)==12 and set(zip(df.model,df.scenario))=={(m,s) for m in IDS for s in SC},name)
    for r in run.rows:
        check(read(run.out/r['model']/'frozen_reference.json')==r,'reference')
        check(score_hash(run.scores[r['model']])==pd.read_csv(run.out/'computational_metrics.csv').set_index('model').loc[r['model'],'score_sha256'],'score drift')

def manifest(run,name):
    mapping={p.relative_to(run.out).as_posix():sha(p.read_bytes()) for p in run.out.rglob('*')
        if p.is_file() and p.name not in [name+'.json','phase_checkpoints.csv']}
    run.save(name,mapping)
    for path,h in read(run.out/(name+'.json')).items(): verify(run.out/path,h)

def phase5(run):
    n=tests(run)
    audit()
    calls=[ast.unparse(node.func) for node in ast.walk(ast.parse(Path(__file__).read_text(encoding='utf8'))) if isinstance(node,ast.Call)]
    banned={'fit','fit_transform','partial_fit','fit_predict','calibrate','budget','quantile','to_parquet','to_pickle'}
    check(not {c.split('.')[-1] for c in calls}&banned,'prohibited calls')
    run.save('historical_integrity_verification',dict(historical=449,comparison=84,protocol=DIG,
        previous_cells_unchanged=True,tests=n,static_calls=sorted(set(calls)),
        scope='Step 15 module AST and reviewed notebook additions. No guarantee outside these paths.'))
    inspect_outputs(run)
    manifest(run,'phase5_manifest')
    run.checkpoint(5,'comparable, figures, tests, inspect_outputs, manifest','memory and historical summaries',
        'Instrumented reads only. Includes interactive time between figures and test execution.',str(n)+' passed')

def phase6(run):
    run.start=time.perf_counter()
    for suffix in ['COMPLETE_REPORT','INTERVIEW_PREP']:
        path=ROOT/('CODEX_STEP_15_'+suffix+'.md')
        check(path.exists(),path)
    check(len(notebook(5)['cells'])>=407,'append')
    inspect_outputs(run)
    for path,h in read(run.out/'phase5_manifest.json').items():verify(run.out/path,h)
    run.checkpoint(6,'phase6, report and artifact verification','none','Timing covers final verification only','see automated_test_summary')
    manifest(run,'artifact_integrity_manifest')
    run.save('final_checksums',dict(checkpoints=sha((run.out/'phase_checkpoints.csv').read_bytes()),
        manifest=sha((run.out/'artifact_integrity_manifest.json').read_bytes()),
        documents={name:sha((ROOT/name).read_bytes()) for name in [NB,'CODEX_STEP_15_COMPLETE_REPORT.md','CODEX_STEP_15_INTERVIEW_PREP.md']}))

def replay(reason):
    """Explicit replay only. Preserve the original evidence and both original reports."""
    check(reason.strip() and (OUT/'final_checksums.json').exists(),'reason and completed original required')
    auth(read(OUT/'authorization_record.json'))
    run=Run(ROOT/'reports'/'heldout_replays'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    run.phase1()
    run.save('replay_reason',dict(reason=reason,original=str(OUT)))
    run.phase2()
    phase3(run)
    phase4(run)
    run.start=time.perf_counter()
    comparable(run)
    figures(run)
    phase5(run)
    phase6(run)
    return run.out
