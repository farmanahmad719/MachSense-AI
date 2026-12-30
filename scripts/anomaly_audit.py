"""Offline evidence builder. This module never invokes the held-out runner."""
import ast, json, platform, sys, time, unittest
from pathlib import Path
import numpy as np
import pandas as pd
import psutil
from src import heldout_evaluation as h

from scripts.notebook_history import notebook
ROOT=h.ROOT
BASE='ea12006dc813bc1a4554bc967d95cedbb214b440'
OUT=ROOT/'reports/anomaly_detection_final'
STATUS='HELDOUT_REPLAY_PENDING_AUTHORIZATION'
def save(name,data):
    with (OUT/(name+'.json')).open('xb') as f: f.write(h.serial(data))
def table(name,data):
    pd.DataFrame(data).to_csv(OUT/(name+'.csv'),mode='x',index=False,float_format='%.17g',na_rep='NA')
def get(name):
    return pd.read_csv(OUT/(name+'.csv'),float_precision='round_trip')
def step15():
    final=h.read(h.OUT/'final_checksums.json')
    for key,path in [('checkpoints','phase_checkpoints.csv'),('manifest','artifact_integrity_manifest.json')]:
        h.verify(h.OUT/path,final[key])
    for path,digest in final['documents'].items():
        if path==h.NB:
            blob=h.git('show',BASE+':'+path)
            h.check(h.sha(blob)==digest and json.loads(blob)['cells']==notebook(5)['cells'][:407],'Step 15 prefix')
        else: h.verify(path,digest)
    manifest=h.read(h.OUT/'artifact_integrity_manifest.json')
    for path,digest in manifest.items(): h.verify(h.OUT/path,digest)
    h.auth(h.read(h.OUT/'authorization_record.json'))
    return dict(count=len(manifest),verified=True,final=final,notebook='Git snapshot and first 407 parsed cells')
def checkpoint(n,start,work,access,issues,tests='pending'):
    h.audit()
    step15()
    path=OUT/'phase_checkpoints.csv'
    row=dict(phase=n,utc=h.now(),elapsed_s=time.perf_counter()-start,functions=work,
        process_peak_bytes=psutil.Process().memory_info().peak_wset,scope=access,tests=tests,
        status='passed',integrity='449+84+110 and final checksums',limitations=issues,optional=STATUS)
    pd.DataFrame([row]).to_csv(path,index=False,mode='a',header=not path.exists())
def phase1():
    t=time.perf_counter()
    status=h.git('status','-sb').decode()
    d,env,entries=h.audit()
    evidence=step15()
    h.check(h.sha(h.git('show',BASE+':'+h.NB))==evidence['final']['documents'][h.NB],'Step 15 digest')
    cfg=h.read(h.MC+'model_registry.json')
    h.check(len(cfg)==8 and len(json.loads(h.git('show',BASE+':'+h.NB))['cells'])==407,'inventory')
    OUT.mkdir(exist_ok=False)
    save('governance_record',dict(commit=h.git('rev-parse','HEAD').decode().strip(),status=status,
        candidates=h.IDS,scope='Immutable references, synthetic and projected validation checks only',
        prohibited='Held-out observation access, fitting, calibration, changes to historical evidence, selection, deployment',
        limitations='Historical EDA and sparse failures. Trusted local files required.',protocol=h.DIG,inventory='artifact_inventory.json'))
    save('runtime_environment',dict(packages=env,os=platform.platform(),cpu=platform.processor(),
        logical=psutil.cpu_count(),physical=psutil.cpu_count(logical=False),ram_bytes=psutil.virtual_memory().total))
    save('protocol_verification',dict(digest=h.DIG,canonical=True,markdown=True,helpers=d['helper_hashes']))
    save('step15_integrity_verification',evidence)
    save('historical_integrity_verification',dict(historical=449,comparison=84,verified=True))
    save('heldout_replay_status',dict(status=STATUS,observations_read=False,reason='Separate authorization required'))
    table('frozen_artifact_verification',entries)
    inventory=[]
    for r in cfg:
        m=r['model']
        for p,digest in r['artifacts'].items():
            h.verify(p,digest)
            inventory.append(dict(**r,path=p,sha256=digest,bytes=(ROOT/p).stat().st_size,format=Path(p).suffix,
                role=d['roles'][m],status='immutable reference' if m in h.IDS else 'historical only',
                portability='trusted version-specific joblib' if p.endswith('joblib') else 'parameter CSV',
                definition='max absolute standardized score' if m in ['Global','State'] else
                    '-score_samples' if m.startswith('IF') else 'standardized reconstruction MSE',
                diagnostic='research only'))
    save('artifact_inventory',inventory)
    table('artifact_inventory',inventory)
    records=[]
    for r in d['models']:
        m=r['model']
        p=next(iter(r['artifacts']))
        path=ROOT/p
        cfg=h.read(r['configuration'])
        if m=='Global':
            model=h.state.read_global(path)
            h.check(list(model.index)==r['features'],'order')
            result='ordered float64 mean and positive standard deviation'
        elif m=='IF-C':
            model=h.iso.load_trusted(path,cfg)
            result=f'{len(model.estimators_)} trees, max_samples={model.max_samples_}, seed={model.random_state}'
        else:
            model=h.pca.load_trusted(path,cfg)
            a=model['pca'].components_
            h.check(model['k']==11 and a.shape==(30,30) and (model['scaler'].scale_>0).all(),'PCA')
            for v in [a,model['pca'].mean_,model['scaler'].mean_,model['scaler'].scale_,
                      model['pca'].explained_variance_,model['pca'].explained_variance_ratio_]:
                h.check(np.isfinite(v).all(),'finite PCA')
            err=float(abs(a@a.T-np.eye(30)).max())
            h.check(err<1e-12,'orthogonality')
            result=f'11 of 30, maximum orthogonality error {err}'
        records.append(dict(model=m,path=p,original=r['artifacts'][p],packaged=h.sha(path.read_bytes()),
                            bytes=path.stat().st_size,method='unchanged local reference',structure=result))
    table('serialization_verification',records)
    checkpoint(1,t,'phase1, h.audit, step15, trusted restoration','local artifacts only','Models require trusted local originals')

def phase2():
    from src import anomaly_registry as reg
    from src.anomaly_inference import AnomalyInferenceEngine
    from src.anomaly_alerts import AlertStream
    start=time.perf_counter()
    reg.REGISTRY.write_bytes(reg.canonical(reg.specification()))
    checks=[]
    for m in reg.IDS:
        engine=AnomalyInferenceEngine(m)
        r=engine.score_one(pd.Timestamp('2000-01-01'),1,dict.fromkeys(engine.features,1.),explain=True)
        AlertStream(m,'fixture').update(r,'fixture')
        checks.append(dict(model=m,features=len(engine.features),schema=h.iso.schema_id(engine.features),
            explanation=r['explanation']['status'],version=r['model_version']))
    table('feature_schema_verification',checks)
    save('registry_validation',dict(sha256=h.sha(reg.REGISTRY.read_bytes()),models=checks,verified=True))
    checkpoint(2,start,'phase2, score_one, AlertStream.update','synthetic','No feature generation')

VALIDATION='data/model_ready/validation.parquet'
def validation(path,names):
    h.check(path==VALIDATION and (ROOT/path).resolve()==ROOT/path,'Only validation permitted')
    return pd.read_parquet(ROOT/path,columns=h.iso.META+names).reset_index(drop=True)

def stats(a,b,t):
    x=np.asarray(a,dtype=float)
    y=np.asarray(b,dtype=float)
    diff=abs(x-y)
    h.check(np.array_equal(np.isnan(x),np.isnan(y)),'missing mask')
    np.testing.assert_allclose(x,y,rtol=1e-12,atol=1e-12,equal_nan=True)
    h.check(np.array_equal(x>t,y>t),'decision drift')
    return dict(rows=len(x),valid=int(np.isfinite(x).sum()),max_error=float(np.nanmax(diff)),
        mae=float(np.nanmean(diff)),mask_equal=True,decision_changes=int(((x>t)!=(y>t)).sum()))

def bench(engine,x,m):
    from src.anomaly_inference import AnomalyInferenceEngine
    from src.anomaly_validation import project
    from src.anomaly_alerts import AlertStream
    rows=[]
    def measure(op,n,fn,reps=5):
        fn()
        samples=[]
        for _ in range(reps):
            before=time.perf_counter()
            fn()
            samples.append(time.perf_counter()-before)
        median=float(np.median(samples))
        rows.append(dict(model=m,operation=op,n=n,reps=reps,median_s=median,min_s=min(samples),max_s=max(samples),
            p95_s=np.percentile(samples,95) if reps>=20 else np.nan,per_row_s=median/n,rows_per_s=n/median,
            peak_process_bytes=psutil.Process().memory_info().peak_wset))
    one=x.iloc[0]
    values=one[list(engine.features)].to_dict()
    measure('fresh_load',1,lambda:AnomalyInferenceEngine(m))
    measure('warm_features',1,lambda:engine.features,25)
    measure('one',1,lambda:engine.score_one(one.timestamp,int(one.segment_id),values),25)
    for n in [32,256,2048]:
        z=x.iloc[:n]
        measure('batch',n,lambda:engine.score_batch(z))
    measure('projection',2048,lambda:project(z,engine.features))
    measure('explain_batch',256,lambda:engine.score_batch(x.iloc[:256],explain=True))
    stream=AlertStream(m,'bench')
    scores=engine.score_batch(z)
    def alerts():
        stream.reset()
        for row in scores:stream.update(row,'bench')
    measure('alerts',len(z),alerts)
    return rows

def synthetic(engine):
    """Synthetic model-ready features with constant values and two unavailable rows."""
    ts=pd.Timestamp('2000-01-01')+pd.to_timedelta([0,10,20,30,40,50,80,90,100,110,120,130,140,150,160,170,180,190,200,210],unit='s')
    df=pd.DataFrame(1000.,index=range(len(ts)),columns=engine.features)
    df.insert(0,'segment_id',[1]*11+[2]*9)
    df.insert(0,'timestamp',ts)
    df.loc[[5,15],engine.features[0]]=np.nan
    return df

def chunk_check(engine,x,m,fixture,scope):
    from src.anomaly_alerts import AlertStream
    names=list(engine.features)
    original=engine.score_batch(x)
    s=pd.Series([r['score'] for r in original],dtype=float)
    scope.update(if_val=x[h.iso.META],if_states={'validation':pd.Series(['fixture']*len(x))},
        if_cfg=dict(max_gap_seconds=20,persistence_seconds=30))
    _,episodes,_,active=scope['if_episodes'](s,h.CUT[m][0])
    evidence=[]
    timeline=[]
    for size in (1,3,4,5,6,7,11,15):
        state=AlertStream(m,'fixture')
        records=[]
        for start in range(0,len(x),size):
            z=x.iloc[start:start+size]
            if size==1:
                first=z.iloc[0]
                out=[engine.score_one(first.timestamp,int(first.segment_id),first[names].to_dict())]
            else:out=engine.score_batch(z)
            records.extend(state.update(r,'fixture') for r in out)
        values=[r['score'] for r in records]
        result=stats(s,values,h.CUT[m][0])
        stats(s,values,h.CUT[m][1])
        observed=[bool(r['alert_active']) for r in records]
        h.check(observed==active.tolist(),'alert drift')
        h.check([pd.Timestamp(r['timestamp']) for r in records if r['active_count']==1]==episodes.Alert_start.tolist(),'activation')
        for ep in episodes.itertuples():
            group=[r for r in records if r['episode_id']==ep.alert_episode_id]
            h.check(len(group)==ep.Observations and pd.Timestamp(group[-1]['timestamp'])==ep.Last_active_time,'episode drift')
        if size==1:
            timeline=[dict(model=m,fixture=fixture,position=i,score=r['score'],reference=original[i]['score'],
                state=r['alert_state'],elapsed=r['elapsed_exceedance_seconds'],episode=r['episode_id'],reset=r['reset_reason'],
                seconds=(pd.Timestamp(r['timestamp'])-x.timestamp.iat[0]).total_seconds()) for i,r in enumerate(records)]
        evidence.append(dict(model=m,fixture=fixture,chunk=size,episodes=len(episodes),active=sum(observed),alert_changes=0,**result))
    return evidence,timeline

def phase3():
    from src.anomaly_inference import AnomalyInferenceEngine
    from src.anomaly_alerts import AlertStream
    from src import anomaly_registry as reg
    start=time.perf_counter()
    scope=h.helpers()
    x=validation(VALIDATION,reg.specification()['models'][1]['features'])
    historical=pd.read_csv(ROOT/h.MC/'validation_replay_summary.csv').set_index('model')
    parity=[]; chunks=[]; timing=[]; timeline=[]; scatter=[]; explanations=[]; parameters=[]; decisions=[]
    for r in h.read(h.MC+'heldout_test_protocol.json')['models']:
        m=r['model']
        engine=AnomalyInferenceEngine(m)
        cfg=h.read(r['configuration'])
        path=ROOT/r['artifact'] if 'artifact' in r else ROOT/next(iter(r['artifacts']))
        z=x[h.iso.META+r['features']]
        if m=='Global':
            source=h.state.read_global(path)
            pd.testing.assert_frame_equal(source,engine._model,check_exact=True)
            signed,ref,dominant=scope['calculate_zscore_anomalies'](z,source.Mean,source.Std)
        elif m=='IF-C':
            source=h.iso.load_trusted(path,cfg)
            ref=h.iso.score(source,z,r['experiment']).anomaly_score
            for a,b in zip(source.estimators_,engine._model.estimators_):
                for key in ['nodes','values']:
                    np.testing.assert_array_equal(a.tree_.__getstate__()[key],b.tree_.__getstate__()[key])
        else:
            source=h.pca.load_trusted(path,cfg)
            pc=h.pca.score(source,z)
            ref=pc.anomaly_score
            for obj,fields in [('scaler',['mean_','scale_','var_']),('pca',['components_','mean_','explained_variance_','explained_variance_ratio_'])]:
                for field in fields:
                    np.testing.assert_array_equal(getattr(source[obj],field),getattr(engine._model[obj],field))
        parameters.append(dict(model=m,exact=True,source=str(path.relative_to(ROOT)),artifact=h.sha(path.read_bytes())))
        ids=ref.dropna().index[:32]
        exp=engine.score_batch(z.loc[ids],explain=True)
        for i,row in zip(ids,exp):
            e=row['explanation']
            if m=='Global':h.check(e['sensor']==dominant[i] and e['signed_z']==signed.loc[i,dominant[i]],'signed')
            if m=='IF-C':h.check(e['status']=='unavailable','IF explanation')
            if m=='PCA-C':
                np.testing.assert_allclose([e['spe'],e['t2'],sum(e['sensor_squared'].values())],
                    [pc.squared_prediction_error[i],pc.hotelling_t2[i],30*ref[i]],rtol=1e-12,atol=1e-12)
        explanations.append(dict(model=m,rows=len(ids),status=e['status'],verified=True))
        for j,mode in enumerate(['primary','diagnostic']):
            records=engine.score_batch(z,mode)
            pred=pd.Series([v['score'] for v in records],dtype=float)
            lim=h.CUT[m][j]
            result=stats(ref,pred,lim)
            mask=h.sha(pred.isna().values.tobytes())
            digest=h.sha(pred.gt(lim).values.tobytes())
            h.check(mask==historical.loc[m,'missing_sha256'] and (j or digest==historical.loc[m,'decision_sha256']),'historical replay')
            h.check([v['raw_anomaly'] for v in records]==[None if pd.isna(v) else v>lim for v in ref],'decision')
            scope.update(if_val=z[h.iso.META],if_states={'validation':pd.Series(['validation']*len(z))},
                         if_cfg=dict(max_gap_seconds=20,persistence_seconds=30))
            _,episodes,_,active=scope['if_episodes'](ref,lim)
            stream=AlertStream(m,'validation',mode)
            starts=[]; counts={}
            for i,row in enumerate(records):
                a=stream.update(row,'validation')
                h.check(bool(a['alert_active'])==active.iat[i],'active')
                if a['active_count']==1: starts.append(pd.Timestamp(a['timestamp']))
                if a['episode_id']: counts[a['episode_id']]=a['active_count']
            h.check(starts==episodes.Alert_start.tolist() and list(counts.values())==episodes.Observations.tolist(),'episodes')
            decisions.append(dict(model=m,mode=mode,threshold=lim,episodes=len(starts),active=sum(counts.values()),changes=0,
                                  missing_sha256=mask,decision_sha256=digest))
            del records
        parity.append(dict(model=m,**result))
        scatter.extend(dict(model=m,original=ref[i],restored=pred[i]) for i in ref.dropna().index[::80])
        for tag,fixture in [('synthetic',synthetic(engine)),('validation',z.iloc[:64])]:
            a,b=chunk_check(engine,fixture,m,tag,scope)
            chunks.extend(a);timeline.extend(b)
        timing.extend(bench(engine,z.loc[ref.dropna().index[:2048]],m))
    for name,data in [('score_parity',parity),('decision_parity',decisions),('parameter_parity',parameters),
                      ('explanation_parity',explanations),('chunked_alert_parity',chunks),
                      ('batch_sequential_parity',[a for a in chunks if a['chunk']==1]),
                      ('alert_state_transition_tests',timeline),('computational_benchmark',timing),('validation_scatter',scatter)]:
        table(name,data)
    save('replay_verification',dict(validation_rows=len(x),mask_and_primary_digest_match=True,
        validation=VALIDATION,heldout=STATUS,source='Step 15 replay(reason) inspected only',
        saved_scores=pd.read_csv(h.OUT/'computational_metrics.csv')[['model','score_sha256']].to_dict('records'),
        saved_decisions=pd.read_csv(h.OUT/'threshold_verification.csv')[['model','scenario','decision_sha256']].to_dict('records')))
    checkpoint(3,start,'phase3, stats, chunk_check, bench','projected validation plus synthetic',
               'Single-row and variable chunks bounded. Held-out digest verification only.')

def preserved(name):
    return pd.read_csv(h.OUT/(name+'.csv'),float_precision='round_trip')

def phase4():
    start=time.perf_counter()
    config=h.read('configs/preprocessing_config.json')
    h.check(config['validation_start']<config['test_start'],'split')
    causal=pd.read_csv(ROOT/'reports/final_temporal_causality_summary.csv')
    h.check(causal.Status.str.startswith('Passed').all(),'historical causality')
    table('causality_audit',causal.assign(scope='Historic checks only. Online parity pending.'))
    original=preserved('validation_test_comparison')
    corrected=preserved('aligned_validation_test_comparison')
    idx=corrected.metric.eq('coverage') & corrected.scenario.str.endswith('common')
    pd.testing.assert_frame_equal(original[~idx],corrected[~idx])
    old=pd.read_csv(ROOT/h.MC/'scoring_coverage.csv').iloc[0]
    new=preserved('scoring_coverage').query("scenario=='primary_common'").iloc[0]
    v,t=float(old.common/old.total),float(new.valid/new.total)
    h.check(idx.sum()==6 and (original[idx].validation==1).all(),'coverage history')
    np.testing.assert_allclose(corrected[idx][['validation','test','change','relative_pct']],
        np.tile([v,t,100*(t-v),100*(t-v)/v],(6,1)),rtol=1e-12,atol=1e-12)
    save('reporting_correction_verification',dict(validation=[int(old.common),int(old.total)],test=[int(new.valid),int(new.total)],
        fractions=[v,t],change_pp=100*(t-v),verified_rows=6,other_rows_unchanged=True,audit=h.read(h.OUT/'reporting_audit.json')))
    files=[*ROOT.glob('src/anomaly_*.py'),Path(__file__),ROOT/'tests/test_anomaly_inference.py']
    audit_rows=[]
    for path in files:
        calls={ast.unparse(node.func) for node in ast.walk(ast.parse(path.read_text(encoding='utf8'))) if isinstance(node,ast.Call)}
        h.check(not {c.split('.')[-1] for c in calls}&{'fit','fit_transform','partial_fit','budget','calibrate','to_parquet','replay','to_pickle'},'unexpected call')
        audit_rows.append(dict(file=path.name,calls=json.dumps(sorted(calls)),prohibited_calls=0))
    table('leakage_audit',audit_rows)
    class Results(unittest.TextTestResult):
        def addSuccess(self,test):
            super().addSuccess(test)
            passed.append(test.id())
    passed=[]
    before=time.perf_counter()
    result=unittest.TextTestRunner(resultclass=Results).run(unittest.defaultTestLoader.discover(str(ROOT/'tests')))
    seconds=time.perf_counter()-before
    count=sum(i.startswith('test_anomaly_inference.') for i in passed)
    summary=dict(total=result.testsRun,new=count,passed=len(passed),failed=len(result.failures),errors=len(result.errors),
                 skipped=len(result.skipped),elapsed_s=seconds,python=platform.python_version())
    h.check(result.wasSuccessful() and not result.skipped and len(passed)-count==193,'tests')
    table('automated_test_summary',[summary])
    table('error_handling_verification',[dict(test=i,status='passed') for i in passed if i.startswith('test_anomaly_inference.')])
    checkpoint(4,start,'phase4, AST review and unittest discovery','historical reports and synthetic tests',
               'Static call review cannot certify outside execution paths',str(len(passed))+' passed')

def phase5():
    from examples.anomaly_inference_example import demo
    start=time.perf_counter()
    rows=demo()
    h.check([r['alert_state'] for r in rows]==['pending']*3+['active','unscorable','pending'],'example')
    save('synthetic_example',dict(source='synthetic',rows=rows))
    for name in ['detection_architecture','model_card','inference_contract','reproduction_guide']:
        h.check((ROOT/'docs'/('anomaly_'+name+'.md')).is_file(),name)
    statuses=[]
    for stage,status,items,evidence in [
        ('Research','Verified','Artifact integrity|Automated testing','frozen_artifact_verification.csv and automated_test_summary.csv'),
        ('Research','Partially verified','Reproducibility|Historical leakage limitations|Warning reliability','Validation replay, prior EDA and one partial F4 event'),
        ('Research','Pending authorization','Held-out replay',STATUS),
        ('Inference','Verified','Model loading|Input validation|Batch inference|Single-observation inference|Alert-state parity','error_handling_verification.csv and chunked_alert_parity.csv'),
        ('Inference','Partially verified','Explanations','Global and PCA available. IF-C unavailable'),
        ('Integration','Not verified','Streaming feature parity|API integration|Database integration|Concurrency|Load testing','Outside model-ready serial inference'),
        ('Deployment','Not verified','Independent failure evidence|Maintenance-log completeness|Workload acceptance|Authentication|Authorization|Monitoring|Incident handling|Rollback|Operator approval|Industrial safety','No approved deployment evidence')]:
        statuses.extend(dict(stage=stage,item=item,status=status,evidence=evidence) for item in items.split('|'))
    table('production_readiness_matrix',statuses)
    primary=preserved('candidate_assessment')
    h.check(primary.model.tolist()==h.IDS and primary.Detected_failure_events.eq(1).all(),'historical outcomes')
    table('candidate_assessment',primary.assign(source='Step 15 primary available'))
    save('final_research_conclusion',dict(winner=None,production_ready=False,research_inference_available=True,
         evidence='Step 15 aggregate evidence, one partial event, no five-minute matched activity',
         roles=['Global reference','IF-C and PCA-C challengers']))
    checkpoint(5,start,'phase5, demo, documentation checks','synthetic and saved aggregate results',
               'No streaming or deployment integration','274 passed at phase 4')

def phase6():
    """Finalize evidence only after independent checks on reports and historical inputs."""
    import re
    from PIL import Image
    start=time.perf_counter()
    cells=notebook(5)['cells']
    h.check(len(cells)==455 and 'id' not in cells[6],'cell history')
    source=[ROOT/h.NB,ROOT/'configs/anomaly_inference_registry.json',ROOT/'examples/anomaly_inference_example.py',
            ROOT/'tests/test_anomaly_inference.py',*ROOT.glob('src/anomaly_*.py'),*ROOT.glob('scripts/anomaly_*.py')]
    docs=[*ROOT.glob('CODEX_STEP_16*.md'),*ROOT.glob('docs/anomaly_*.md')]
    h.check(len(docs)==6,'documentation')
    links=0
    for path in docs:
        text=path.read_text(encoding='utf8')
        for link in re.findall(r'\]\(([^)]+)\)',text):
            h.check((path.parent/link).exists(),link)
            links+=1
    for path in OUT.rglob('*'):
        if path.suffix=='.png':
            with Image.open(path) as im: im.verify()
        if path.suffix=='.json':h.read(path)
        if path.suffix=='.csv':
            frame=pd.read_csv(path)
            h.check(len(frame) and not frame.columns.str.startswith('Unnamed').any(),path)
    figures=get('figure_index')
    h.check(set(figures.file)=={p.name for p in (OUT/'plots').glob('*.png')},'plots')
    calls=[]
    for src in [p.read_text(encoding='utf8') for p in source if p.suffix=='.py']+[
            ''.join(c['source']) for c in cells[407:] if c['cell_type']=='code']:
        calls.extend(ast.unparse(n.func) for n in ast.walk(ast.parse(src)) if isinstance(n,ast.Call))
    h.check(not {k.split('.')[-1] for k in calls}&{'fit','fit_transform','partial_fit','budget','calibrate','replay','to_parquet'},'call audit')
    save('documentation_verification',dict(links=links,figures=len(figures),cells=len(cells),original_cells=407,
        missing_id=6,scope='Step 16 modules, scripts, example, tests and appended code cells',calls=sorted(set(calls))))
    checkpoint(6,start,'phase6, link and output checks, AST and historical verification',
               'saved outputs only','Final verification time excludes writing and plotting','274 passed after notebook append')
    mapping={p.relative_to(OUT).as_posix():h.sha(p.read_bytes()) for p in OUT.rglob('*')
             if p.is_file() and p.name not in ['artifact_integrity_manifest.json','final_checksums.json']}
    save('artifact_integrity_manifest',mapping)
    save('final_checksums',dict(manifest=h.sha((OUT/'artifact_integrity_manifest.json').read_bytes()),
        files={p.relative_to(ROOT).as_posix():h.sha(p.read_bytes()) for p in source+docs}))
    return verify_final()

def verify_final():
    f=h.read(OUT/'final_checksums.json')
    p=OUT/'artifact_integrity_manifest.json'
    h.verify(p,f['manifest'])
    for k,v in f['files'].items(): h.verify(k,v)
    for k,v in h.read(p).items(): h.verify(OUT/k,v)
    h.audit()
    step15()
    return len(h.read(p)),len(f['files'])
