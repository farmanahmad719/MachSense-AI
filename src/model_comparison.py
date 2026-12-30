"""Frozen model comparison. Only the projected validation partition is permitted."""
from scripts.notebook_history import notebook
import ast
import hashlib
import json
import platform
import subprocess
import time
from pathlib import Path
from importlib.metadata import version

import numpy as np
import pandas as pd
import psutil
from sklearn import metrics

from . import isolation_forest as iso, pca_detector as pca, state_aware as state
from .evaluate import evaluate_alerts

IDS = ['Global','State','IF-A','IF-B','IF-C','PCA-A','PCA-B','PCA-C']
KEYS = ['analog','analog_digital','temporal']
SCENARIOS = ['primary_full','primary_common','budget_common','budget_full']


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def table(path):
    return pd.read_csv(path, float_precision='round_trip')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def serialize(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def verify(root, manifest):
    for name, expected in manifest.items():
        path = (root/name).resolve()
        check(path.is_relative_to(root) and iso.checksum(path)==expected, name)


def projected(root, path, columns):
    allowed = root/'data/model_ready/validation.parquet'
    check(path.resolve()==allowed and path==allowed, 'Validation only')
    return pd.read_parquet(path, columns=columns)


def aligned(left,right):
    check(left.equals(right), 'Misaligned validation observations')


def intersection(scores):
    check(all(s.index.equals(scores[0].index) for s in scores), 'Index mismatch')
    return np.isfinite(pd.concat(scores,axis=1)).all(axis=1)


def registry(rows):
    check([r['model'] for r in rows]==IDS,'Missing, duplicate or reordered model')
    for r in rows:
        check(iso.schema_id(r['features'])==r['schema_sha256'],'Schema mismatch')
        check(np.isfinite([r['threshold'],r['budget_threshold']]).all(),'Missing cutoff')


class Comparison:
    def __init__(self, root):
        self.root = root
        self.reports = root/'reports'
        self.out = self.reports/'model_comparison'
        self.pc = self.reports/'pca'
        self.notebook = root/'notebooks/05_anomaly_detection.ipynb'
        self.policy = read(self.reports/'statistical_baseline_v2/evaluation_configuration.json')
        self.cfg = self.policy['detector']
        self.start = time.perf_counter()
        self.phases = []
        self.proc = psutil.Process()
        git = lambda *args: subprocess.check_output(['git',*args],cwd=root,text=True).strip()
        self.env = {k:version(k) for k in ['numpy','pandas','scikit-learn','scipy','joblib','psutil','pyarrow','bottleneck','matplotlib']}
        self.env['python'] = platform.python_version()
        self.gov = dict(branch=git('branch','--show-current'), head=git('rev-parse','HEAD'),
                        status=git('status','--short'), runtime=self.env, policy=self.policy,
                        purpose='validation research selection only', production_certification=False,
                        test_access=False, scenarios=SCENARIOS)
        check(self.gov['branch']=='feature/state-aware-anomaly-detection','Branch')
        (self.out/'plots').mkdir(parents=True,exist_ok=True)
        self.save('governance_configuration',self.gov)

    def save(self,name,obj):
        (self.out/(name+'.json')).write_bytes(serialize(obj))

    def csv(self,name,rows):
        df = pd.DataFrame(rows)
        df.to_csv(self.out/(name+'.csv'),index=False,na_rep='NA',float_format='%.17g')
        return df

    def rel(self,path):
        return path.relative_to(self.root).as_posix()

    def audit(self):
        folders = ['statistical_baseline','statistical_baseline_v2','state_aware_baseline',
                   'isolation_forest','pca']
        paths = [p for d in folders for p in (self.reports/d).rglob('*') if p.is_file()]
        paths += list((self.root/'models').glob('*/*.joblib'))
        paths += [self.root/'src'/(s+'.py') for s in ['evaluate','isolation_forest','state_aware','pca_detector']]
        paths += [self.reports/'failure_events.csv',self.reports/'baseline_feature_registry.csv',
                  self.reports/'final_temporal_causality_summary.csv',self.root/'configs/preprocessing_config.json']
        self.history = {self.rel(p):iso.checksum(p) for p in paths}
        baseline = self.out/'historical_integrity_manifest.json'
        if baseline.exists():
            check(self.history==read(baseline),'Historical files changed since first replay')
        self.save('historical_integrity_manifest',self.history)
        for d in folders[-2:]:
            manifest = read(self.reports/d/'artifact_integrity_manifest.json')
            verify(self.root,manifest)
            check(sum(k.startswith('models/') for k in manifest)==3,d)
        self.old = {s:table(self.pc/'comparison'/(s+'.csv')).set_index('model') for s in SCENARIOS}
        self.orig = self.old['primary_full']
        check(list(self.orig.index)==IDS,'Historical model order')
        self.old_budget = table(self.pc/'diagnostics/budget.csv')
        self.configs = {}
        self.rows = []
        for i,m in enumerate(IDS):
            family = ['statistical_baseline_v2','state_aware_baseline'][i] if i<2 else ('isolation_forest' if i<5 else 'pca')
            key = KEYS[(i-2)%3] if i>=2 else m
            folder = self.reports/family
            if i>=2:
                folder /= key
            conf = folder/(['evaluation_configuration.json','state_aware_configuration.json'][i] if i<2 else 'model_configuration.json')
            cfg = self.cfg if i==0 else read(conf)
            self.configs[m] = cfg
            names = [iso.ANALOG,iso.ANALOG+iso.DIGITAL][i] if i<2 else cfg['features']
            if i==0:
                check(names==cfg['sensors'],m)
                files = [cfg['parameter_artifact']['path']]
            elif i==1:
                files = [self.rel(folder/n) for n in ['state_parameters.csv','global_fallback.csv']]
            else:
                files = [cfg['artifact']]
                check(files[0]==f'models/{family}/{family}_{key}.joblib',m)
                check(cfg['artifact_sha256']==self.history[files[0]],m)
                check(cfg['schema_sha256']==iso.schema_id(names),m)
                check(all(self.policy[k]==v for k,v in cfg['evaluation'].items()),m)
                check(cfg.get('budget',cfg.get('matched_budget'))['threshold']==self.old_budget.threshold[i],m)
                if i>=5:
                    check(names==self.rows[i-3]['features'],m)
            check(cfg['threshold']==self.orig.loc[m,'threshold'],m)
            check([cfg[k] for k in ['persistence_seconds','max_gap_seconds','warning_horizon_hours']]==[30,20,24],m)
            self.rows.append(dict(model=m,family=family,experiment=key,features=names,feature_count=len(names),
                schema_sha256=iso.schema_id(names),configuration=self.rel(conf),configuration_sha256=iso.checksum(conf),
                artifacts={f:self.history[f] for f in files},historical_report=self.rel(folder),
                reference_rows=int(self.orig.loc[m,'reference']),reference='eligible normal training, both labels zero',
                representation=key if i>=2 else ('analog' if not i else 'analog conditioned on six bits'),
                preprocessing=['float64 global Z','state lookup Z','float32 unscaled','float64 frozen scaler'][min(3,i if i<2 else (2 if i<5 else 3))],
                threshold=cfg['threshold'],budget_threshold=float(self.old_budget.threshold[i]),
                calibration='finite validation normal, both labels zero, linear P99',direction='higher, strict >',
                missing='break runs and exposure for unavailable scores',fallback='global per unsupported sensor or invalid bits' if i==1 else 'none',
                explanation=self.orig.loc[m,'explanation'],persistence_seconds=30,max_gap_seconds=20,horizon_hours=24,
                runtime=self.env))
        registry(self.rows)
        self.gov['models'] = self.rows
        self.save('governance_configuration',self.gov)

    def register(self):
        self.save('model_registry',self.rows)
        self.csv('model_registry',[{k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in self.rows])
        self.models = {r['model']:self.load(r) for r in self.rows}

    def load(self,r):
        verify(self.root,r['artifacts'])
        path = self.root/next(iter(r['artifacts']))
        m = r['model']
        if m=='Global':
            params = state.read_global(path)
            check(list(params.index)==iso.ANALOG,m)
            return params
        if m=='State':
            return state.restore(path.parent)[0]
        return (iso if m.startswith('IF') else pca).load_trusted(path,self.configs[m])

    def infer(self,r,x):
        m = r['model']
        model = self.models[m]
        iso.validate_schema(x,r['features'])
        if m=='Global':
            out = x[iso.META].copy()
            _,out['anomaly_score'],out['dominant_sensor'] = self.z(x,model.Mean,model.Std)
            return out
        if m=='State':
            return state.score(x,model)[0]
        if m.startswith('IF'):
            return iso.score(model,x,r['experiment'])
        return pca.score(model,x)

    def replay(self):
        cols = iso.META+iso.LABELS+list(dict.fromkeys(f for r in self.rows for f in r['features']))
        path = self.root/'data/model_ready/validation.parquet'
        t = time.perf_counter()
        v = self.v = projected(self.root,path,cols)
        log = self.out/'dataset_access_log.csv'
        reads = table(log).to_dict('records') if log.exists() else []
        self.csv('dataset_access_log',reads+[dict(path=self.rel(path),columns=json.dumps(cols),rows=len(v),
                                           load_seconds=time.perf_counter()-t,scope='projected validation only')])
        check(list(v)==cols and len(v)==self.policy['validation_rows'] and v.timestamp.is_unique
              and v.timestamp.is_monotonic_increasing and v.segment_id.notna().all(),'Validation schema')
        self.y = v.failure_within_24h.where(v.failure_label.eq(0))
        check(self.y.isin([0,1]).all(),'Labels')
        self.states = state.encode(v)
        check(v.timestamp.max()==pd.Timestamp(self.policy['last_prediction']) and
              pd.Timestamp(self.policy['exclusive_B'])==pd.Timestamp(read(self.root/'configs/preprocessing_config.json')['test_start']),
              'Boundary changed')
        scope = dict(np=np,pd=pd,json=json,iso=iso,sa_metrics=metrics,if_val=v,
                     if_states={'validation':self.states},if_cfg=self.cfg)
        cells = notebook(5)['cells']
        names = {'calculate_zscore_anomalies','apply_alert_persistence','identify_alert_episodes',
                 'sa_ratio','sa_evaluate_points','if_episodes'}
        for i in (135,165,178,248,280):
            for node in ast.parse(''.join(cells[i]['source'])).body:
                if isinstance(node,ast.FunctionDef) and node.name in names:
                    exec(compile(ast.Module([node],type_ignores=[]),f'cell{i}','exec'),scope)
        self.z,self.points,self.episodes = [scope[n] for n in ['calculate_zscore_anomalies','sa_evaluate_points','if_episodes']]
        self.scores,self.timings = {},[]
        meta = v[iso.META+iso.LABELS].copy()
        for r in self.rows:
            m = r['model']
            x = v[iso.META+r['features']]
            t = time.perf_counter()
            out = self.infer(r,x)
            elapsed = time.perf_counter()-t
            aligned(meta,pd.concat([out[iso.META],v[iso.LABELS]],axis=1))
            valid = np.asarray(iso.valid_rows(x,r['features'])) if m!='State' else state.finite_rows(x)
            s = self.scores[m] = out.anomaly_score
            np.testing.assert_array_equal(s.notna(),valid)
            check(valid.sum()==self.orig.loc[m,'rows'],m)
            if m=='State':
                self.state = out
            if m=='Global':
                self.dominant = out.dominant_sensor
            repeat = self.infer(r,x).anomaly_score
            np.testing.assert_allclose(s,repeat,atol=1e-12,rtol=1e-12)
            for cut in [r['threshold'],r['budget_threshold']]:
                aligned(iso.decisions(s,cut),repeat.gt(cut))
            self.timings.append(dict(model=m,scenario='primary_full',rows=len(s),valid=valid.sum(),
                inference_seconds=elapsed,process_peak_bytes=self.proc.memory_info().peak_wset,
                missing_sha256=digest(s.isna().values.tobytes()),decision_sha256=digest(s.gt(r['threshold']).values.tobytes()),
                repeat_changes=0))
        self.csv('validation_replay_summary',self.timings)

    def populations(self):
        self.common = intersection(list(self.scores.values()))
        self.pool = self.common & self.y.eq(0)
        expected = self.old['primary_common']
        check(expected.rows.eq(self.common.sum()).all() and (expected.fp+expected.tn).eq(self.pool.sum()).all(),'Population')
        self.bounds = dict(start=pd.Timestamp(self.policy['partition_start']),boundary=pd.Timestamp(self.policy['exclusive_B']),
                           ground_end=pd.Timestamp(self.policy['assumed_G']),horizon=pd.Timedelta(hours=24),max_gap=20)
        self.events = pd.read_csv(self.reports/'failure_events.csv',parse_dates=['start'])
        self.events = self.events[self.events.start.between(self.bounds['start'],self.bounds['boundary'],inclusive='left')]
        self.f3 = self.events.loc[self.events.event_id.eq('F3'),'start'].item()
        self.csv('scoring_coverage',[dict(model=m,scenario='available',total=len(s),valid=s.count(),
              excluded=s.isna().sum(),coverage=s.notna().mean(),common=self.common.sum()) for m,s in self.scores.items()])

    def compare(self):
        cap = int(self.scores['Global'][self.pool].gt(self.cfg['threshold']).sum())
        budgets,limits,points,ops,pops,persistence = [],[],[],[],[],[]
        self.streams = {}
        for i,r in enumerate(self.rows):
            m = r['model']
            x = self.scores[m][self.pool]
            cut,count = iso.budget(x,cap)
            b = r['budget_threshold']
            ties = int(x.eq(b).sum())
            h = self.old_budget.iloc[i]
            check((m=='Global' or cut==b) and count==x.gt(b).sum()==h.achieved and
                  cap==h.target and ties==h.ties and cap-count==h.shortfall,m)
            budgets.append(dict(model=m,scenario='budget_common',primary=r['threshold'],threshold=b,
                target=cap,achieved=count,shortfall=cap-count,ties=ties,normal=len(x),rate=count/len(x)))
        self.budgets = self.csv('matched_alarm_budget_verification',budgets)
        for scenario in SCENARIOS:
            mask = self.common if scenario.endswith('common') else self.y.notna()
            for r in self.rows:
                m = r['model']
                key = dict(model=m,scenario=scenario)
                cut = r['budget_threshold' if scenario.startswith('budget') else 'threshold']
                s = self.scores[m].where(mask)
                normal = s[self.y.eq(0)].dropna()
                pt = self.points(self.y[mask],s[mask],[cut]).iloc[0].to_dict()
                mon,ep,ps,active = self.episodes(s,cut)
                ev = evaluate_alerts(mon,ep,self.events,**self.bounds)
                op = ev['operational_metrics'].to_dict()
                op['Monitoring_coverage_pct'] = 100*op['Evaluable_monitored_seconds']/self.orig.loc['Global','Evaluable_monitored_seconds']
                old = self.old[scenario].loc[m]
                for k,v in {**pt,**op}.items():
                    if k in ['tp','fp','tn','fn','threshold','rows','Evaluable_monitored_seconds'] or k.endswith(('_events','_episodes')):
                        check(v==old[k],(key,k,v,old[k]))
                    else:
                        np.testing.assert_allclose(v,old[k],atol=1e-12,rtol=1e-12,err_msg=str((key,k)))
                matches = ev['event_matches']
                check(pd.to_datetime(old.first_activation)==pd.to_datetime(matches.Alert_start).min() if len(matches)
                      else pd.isna(old.first_activation),key)
                if scenario=='primary_full':
                    folder = self.root/r['historical_report']
                    for what,fields in [('episode_evaluation',['Alert_start','Last_active_time','Observations','Status']),
                                        ('event_matches',['Event','Alert_start','Lead_time_seconds'])]:
                        prior = table(folder/(what+'.csv'))
                        for f in fields:
                            np.testing.assert_array_equal(ev[what][f].astype(str) if f!='Lead_time_seconds' else ev[what][f],
                                                          prior[f].astype(str) if f!='Lead_time_seconds' else prior[f])
                check(ps['raw']==pt['tp']+pt['fp'] and len(matches)==op['Matched_episodes'],key)
                self.streams[scenario,m] = (s,cut,active,ev)
                limits.append(dict(**key,threshold=cut,normal=len(normal),ties=normal.eq(cut).sum(),
                                   exceedances=normal.gt(cut).sum(),rate=normal.gt(cut).mean()))
                points.append(dict(**key,**pt))
                warning = ev['warning_coverage'].Coverage_pct.item()
                ops.append(dict(**key,**op,warning_pct=warning,lead_seconds=matches.Lead_time_seconds.max()))
                pops.append(dict(**key,total=len(s),valid=s.count(),excluded=s.isna().sum(),normal=len(normal),
                    positive=s.count()-len(normal),coverage=s.count()/len(s),seconds=op['Evaluable_monitored_seconds'],warning_pct=warning))
                persistence.append(dict(**key,**ps))
        self.limits = self.csv('threshold_verification',limits)
        self.pt = self.csv('point_level_comparison',points)
        self.op = self.csv('operational_comparison',ops)
        self.pop = self.csv('population_comparison',pops)
        self.ps = self.csv('persistence_comparison',persistence)

    def checkpoint(self,n,cells,tests='deferred to phase 5'):
        verify(self.root,self.history)
        self.phases.append(dict(phase=n,cells=cells,seconds=time.perf_counter()-self.start,
                                process_peak_bytes=self.proc.memory_info().peak_wset,tests=tests,history='verified'))
        self.csv('phase_checkpoints',self.phases)
        self.start = time.perf_counter()
        print(self.phases[-1])

    def ties(self):
        v = self.v
        self.dt = v.timestamp.diff().dt.total_seconds()
        self.link = v.segment_id.eq(v.segment_id.shift()) & self.dt.le(20)
        self.transition = self.link & self.states.ne(self.states.shift())
        rows,groups,states,runs = [],[],[],[]
        for r in self.rows:
            m,cut = r['model'],r['threshold']
            s = self.scores[m].where(self.y.eq(0))
            f = s.value_counts()
            key = dict(model=m,scenario='primary_full_normal')
            ties = int(s.eq(cut).sum())
            check(ties==self.limits.query("model==@m and scenario=='primary_full'").ties.item(),m)
            rows.append(dict(**key,distinct=len(f),repeated_rows=f[f>1].sum(),largest=f.max(),ties=ties,
                             near_only=np.isclose(s,cut,rtol=1e-12,atol=1e-12).sum()-ties))
            ids = (~(s.eq(s.shift()) & self.link)).cumsum()
            block = v.timestamp[s.notna()].groupby(ids).agg(['size','first','last'])
            block = block[block['size']>1]
            seconds = (block['last']-block['first']).dt.total_seconds()
            for (n,t),num in block.groupby(['size',seconds]).size().items():
                runs.append(dict(**key,observations=n,seconds=t,runs=num))
            for value in dict.fromkeys([*f.index[:5],cut]):
                mask = s.eq(value)
                if not mask.any():
                    continue
                sub = v[mask]
                group = dict(**key,score=value,at_threshold=value==cut)
                counts = self.states[mask].value_counts()
                for code,num in counts[counts>0].items():
                    states.append(dict(**group,state=code,rows=num))
                groups.append(dict(**group,rows=len(sub),analog_vectors=len(sub[iso.ANALOG].drop_duplicates()),
                    input_vectors=len(sub[r['features']].drop_duplicates()),segments=sub.segment_id.nunique(),
                    largest_segment=sub.segment_id.value_counts().max(),days=sub.timestamp.dt.date.nunique(),
                    first=sub.timestamp.min(),last=sub.timestamp.max(),transitions=self.transition[mask].sum(),
                    longest_run_rows=ids[mask].value_counts().max(),example=json.dumps(sub[r['features']].iloc[0].to_dict())))
        plateaus = []
        for r in self.rows[2:]:
            m = r['model']
            s = self.scores[m][self.y.eq(0)].dropna()
            for row in table(self.root/r['historical_report']/'threshold_candidates.csv').itertuples():
                check(s.eq(row.threshold).sum()==row.ties,m)
                plateaus.append(dict(model=m,scenario='available normal historical diagnostics',
                    quantile=row[1],threshold=row.threshold,ties=row.ties,strict_exceedances=s.gt(row.threshold).sum()))
        self.csv('historical_cutoff_masses',plateaus)
        self.tie = self.csv('score_tie_summary',rows)
        self.groups = self.csv('repeated_score_diagnostics',groups)
        self.csv('score_tie_state_analysis',states)
        self.runs = self.csv('repeated_score_runs',runs)

    def ranking(self):
        check((self.pt[['tp','fp','tn','fn']].sum(axis=1)==self.pt.rows).all(),'Confusion counts')
        return self.pt.assign(ap_minus_prevalence=self.pt.average_precision-self.pt.prevalence)

    def reliability(self):
        v = self.v
        rows = []
        for (scenario,m),(s,cut,active,ev) in self.streams.items():
            raw = iso.decisions(s,cut)
            starts = np.maximum.accumulate(np.where(raw & ~(raw.shift(fill_value=False)&self.link),np.arange(len(v)),-1))
            matches = ev['event_matches'].set_index('Episode_id')
            for ep in ev['episode_evaluation'].itertuples():
                j,k = v.timestamp.searchsorted([ep.Alert_start,ep.Last_active_time])
                i = starts[j]
                check(i>=0 and active.iloc[j:k+1].all() and k-j+1==ep.Observations,m)
                times = v.timestamp.iloc[i:k+1]
                qual,post = durations(times.iloc[0],ep.Alert_start,ep.Last_active_time)
                check(qual>=30 and post==ep.Duration_seconds,m)
                peak = s.iloc[j:k+1].idxmax()
                feature = None
                if m.startswith('PCA'):
                    model = self.models[m]
                    names = model['features']
                    feature = names[np.argmax(pca.details(model,v.loc[[peak],names])['squared'])]
                elif m in ('Global','State'):
                    feature = (self.dominant if m=='Global' else self.state.dominant_sensor).iloc[peak]
                match = matches.loc[ep.alert_episode_id] if ep.Matched else None
                onset = match.Failure_start if ep.Matched else pd.NaT
                rows.append(dict(model=m,scenario=scenario,episode=ep.alert_episode_id,status=ep.Status,
                    event=match.Event if ep.Matched else None,onset=onset,lead_seconds=lead(onset,ep.Alert_start),
                    raw_start=times.iloc[0],activation=ep.Alert_start,last=ep.Last_active_time,
                    qualification_seconds=qual,post_seconds=post,run_seconds=qual+post,raw_rows=k-i+1,
                    active_rows=k-j+1,single=k==j,peak=ep.Max_anomaly_score,peak_over_cut=ep.Max_anomaly_score/cut,
                    peak_feature=feature,active_states=ep.State_counts,raw_transitions=self.transition.iloc[i:k+1].sum(),
                    transition_at_activation=self.transition.iloc[j],max_internal_gap_seconds=self.dt.iloc[i+1:k+1].max(),
                    unavailable_within_6_rows=s.iloc[max(0,i-6):k+7].isna().sum(),
                    raw_area_score_seconds=np.trapezoid(s.iloc[i:k+1]-cut,(times-times.iloc[0]).dt.total_seconds())))
        self.ep = self.csv('episode_reliability',rows)
        self.matches = self.csv('matched_episode_details',self.ep.dropna(subset=['event']))
        check(len(self.matches)==self.op.Matched_episodes.sum(),'All matches')

    def bands(self):
        rows = []
        for scenario,m in self.streams:
            e = self.matches.query('model==@m and scenario==@scenario')
            for band,mask in [('single',e.single),('multi_under_30',~e.single & e.post_seconds.lt(30)),
                              *[(f'at_least_{n}',e.post_seconds.ge(n)) for n in (30,60,120,300)]]:
                rows.append(dict(model=m,scenario=scenario,event='F3',band=band,count=mask.sum(),
                                 exists=mask.any(),earliest_lead_seconds=e.loc[mask,'lead_seconds'].max()))
        self.sensitivity = self.csv('warning_duration_sensitivity',rows)

    def workload(self):
        o = self.op
        rate = 'Unmatched_episodes_per_monitored_day'
        np.testing.assert_allclose(o[rate],[workload(n,t) for n,t in zip(o.Unmatched_episodes,o.Evaluable_monitored_seconds)])
        base = o[o.model=='Global'].set_index('scenario')[rate]
        o['relative_to_global'] = [relative(x,base[s]) for x,s in zip(o[rate],o.scenario)]
        self.csv('operational_comparison',o)
        self.primary = o[o.scenario=='primary_full'].set_index('model')
        self.plot_evidence()

    def plot_evidence(self):
        import matplotlib.pyplot as plt
        from sklearn.metrics import roc_curve,precision_recall_curve
        def full(df):
            return df[df.scenario=='primary_full'].set_index('model')
        pt,ps,op = full(self.pt),full(self.ps),self.primary
        budget = self.budgets.set_index('model')
        self.bars('coverage',full(self.pop)[['coverage']]*100,'Scorable rows (%)')
        self.bars('budget',budget[['target','achieved','shortfall']],'Normal exceedances (rows)','budget_common')
        self.bars('ties',self.tie.set_index('model')[['ties','largest']],'Normal rows')
        self.bars('ap',pt[['average_precision','prevalence']],'Fraction')
        self.bars('precision_recall',pt[['precision','recall']],'Fraction')
        self.bars('persistence',ps[['raw','persistent']],'Rows')
        self.bars('workload',op[['Unmatched_episodes_per_monitored_day']],'Unmatched per monitored day')
        self.bars('episodes',op[['Matched_episodes','Unmatched_episodes']],'Episodes')
        self.heat('operational',op[['Monitoring_coverage_pct','Episode_precision_pct','Event_recall_pct']],'Percent')
        self.heat('point',pt[['precision','recall','specificity','f1','balanced_accuracy','roc_auc','average_precision']],'Fraction')
        e = self.ep.query("scenario=='primary_full'")
        self.bars('single',e.groupby('model').single.mean().to_frame()*100,'Episodes with one active row (%)')
        self.heat('duration_bands',self.sensitivity.query("scenario=='primary_full'").pivot(index='model',columns='band',values='count'),'Matched episodes')
        self.heat('tie_states',table(self.out/'score_tie_state_analysis.csv').query('at_threshold').pivot(
            index='model',columns='state',values='rows').fillna(0).rename(columns=lambda v:str(v).zfill(6)),'Normal rows at cutoff')
        fig,axes = plt.subplots(1,2,figsize=(13,5))
        for m,s in self.scores.items():
            y,x = self.y[self.common],s[self.common]
            a,b,_ = roc_curve(y,x)
            axes[0].plot(a,b,label=m)
            a,b,_ = precision_recall_curve(y,x)
            axes[1].plot(b,a,label=m)
        for ax,x,y in zip(axes,['False positive rate','Recall'],['True positive rate','Precision']):
            ax.set(xlabel=x,ylabel=y)
            ax.legend(fontsize=7)
        self.figure(fig,'ranking','common | threshold sweep')
        for name,xlabel,ylabel in [('confusion','Prediction 0 / 1','Actual 0 / 1'),('scores','Score (native units)','Rows'),
                ('frequency','Mass rank','Normal rows'),('runs','Repeated duration (s)','Runs'),
                ('duration','Post activation (s)','Episodes'),('active','Active rows','Episodes'),
                ('daily','Validation date','Episodes'),('telemetry','Seconds from modal example','Sensor reading')]:
            fig,axes = plt.subplots(2,4,figsize=(16,7))
            for ax,m in zip(axes.flat,IDS):
                z = e[e.model==m]
                s = self.scores[m]
                if name=='confusion':
                    matrix = pt.loc[m,['tn','fp','fn','tp']].to_numpy(float).reshape(2,2)
                    ax.imshow(np.log1p(matrix),cmap='Blues',vmax=19)
                    for (i,j),value in np.ndenumerate(matrix):
                        ax.text(j,i,str(int(value)),ha='center',color='white' if value>10000 else 'black')
                    ax.set(xticks=[0,1],yticks=[0,1])
                elif name=='scores':
                    for label in (0,1):
                        ax.hist(s[self.y==label].dropna(),bins=55,histtype='step',log=True,label=f'y={label}')
                    ax.legend()
                elif name=='frequency':
                    ax.plot(range(1,21),s[self.y==0].value_counts().values[:20],'o-')
                elif name=='runs':
                    d = self.runs[self.runs.model==m]
                    ax.scatter(d.seconds,d.runs,s=6)
                    ax.set_yscale('log')
                elif name=='daily':
                    z.groupby([z.activation.dt.date,'status']).size().unstack(fill_value=0).plot.bar(stacked=True,ax=ax,fontsize=6)
                elif name=='telemetry':
                    i = s[s.eq(s[self.y==0].mode().iloc[0]) & self.y.eq(0)].index[0]
                    sub = self.v.iloc[max(i-12,0):i+13]
                    for f in ['TP2','DV_pressure','Motor_current']:
                        ax.scatter((sub.timestamp-self.v.timestamp[i]).dt.total_seconds(),sub[f],label=f,s=8)
                    ax.legend(fontsize=7)
                else:
                    ax.hist(z.post_seconds if name=='duration' else z.active_rows)
                ax.set(title=m,xlabel=xlabel,ylabel=ylabel)
            self.figure(fig,name)
        minutes = (self.v.timestamp-self.f3).dt.total_seconds()/60
        for n in [1440,60,30,10]:
            fig,axes = plt.subplots(6,1,figsize=(13,10),sharex=True)
            mask = minutes.between(-n,0)
            for ax,m in zip(axes,['Global','IF-C','PCA-C']):
                s,cut,active,_ = self.streams['primary_full',m]
                ax.scatter(minutes[mask],s[mask]/cut,s=3)
                ax.axhline(1,ls='--',color='gray')
                ax.scatter(minutes[mask&active],s[mask&active]/cut,s=20,color='red',label='active')
                ax.set_ylabel(m+' / cutoff')
                ax.legend()
            for ax,f in zip(axes[3:],['DV_pressure','Motor_current','state']):
                ax.scatter(minutes[mask],self.states.cat.codes[mask] if f=='state' else self.v.loc[mask,f],s=4)
                ax.set_ylabel(f+' (code)' if f=='state' else f+' (raw)')
            axes[-1].set_xlabel('Minutes relative to F3 onset')
            self.figure(fig,f'F3_{n}_minutes')
        fig,ax = plt.subplots(figsize=(9,5))
        for m,g in e.dropna(subset=['event']).groupby('model'):
            ax.scatter(g.lead_seconds/3600,g.post_seconds,label=m)
        ax.set(xlabel='Lead (h)',ylabel='Post activation (s)')
        ax.legend()
        self.figure(fig,'matched_duration')
        ties = self.tie.set_index('model')
        self.bars('budget_shortfall',budget[['shortfall']],'Unfilled normal rows','budget_common')
        self.bars('near_threshold',ties[['ties','near_only']],'Normal rows, disjoint groups')
        days = pd.date_range(self.v.timestamp.min().normalize(),self.v.timestamp.max().normalize())
        daily = e[e.status=='Unmatched'].groupby([e.activation.dt.normalize(),'model']).size().unstack()
        daily = daily.reindex(days).fillna(0)
        self.csv('daily_workload',daily.rename_axis('date').reset_index().assign(scenario='primary_full'))
        self.heat('daily_unmatched',daily.T.rename(columns=lambda t:t.strftime('%m-%d')),'Unmatched activations')


    def figure(self,fig,name,scope='primary_full'):
        import matplotlib.pyplot as plt
        fig.suptitle(name.replace('_',' ').title()+' | Validation | '+scope)
        fig.tight_layout()
        fig.savefig(self.out/'plots'/(name+'.png'),dpi=120,bbox_inches='tight')
        plt.close(fig)

    def bars(self,name,df,y,scope='primary_full'):
        ax = df.plot.bar(figsize=(10,5),rot=25)
        ax.set(xlabel='Detector',ylabel=y)
        self.figure(ax.figure,name,scope)

    def heat(self,name,df,unit,scope='primary_full'):
        import matplotlib.pyplot as plt
        fig,ax = plt.subplots(figsize=(11,6))
        fig.colorbar(ax.imshow(df.to_numpy(float),aspect='auto',cmap='YlGnBu'),label=unit)
        ax.set_xticks(range(len(df.columns)),df.columns,rotation=22,ha='right')
        ax.set_yticks(range(len(df)),df.index)
        self.figure(fig,name,scope)

def durations(first,activation,last):
    check(first<=activation<=last,'Episode chronology')
    return (activation-first).total_seconds(),(last-activation).total_seconds()


def lead(onset,activation):
    return (onset-activation).total_seconds() if pd.notna(onset) else np.nan


def workload(count,seconds):
    return count*86400/seconds if seconds>0 else np.nan


def relative(value,base):
    return value/base-1 if base else np.nan


class Decision(Comparison):
    """Research evidence and proposed protocol."""

    def robustness(self):
        v = self.v
        support = np.select([self.state.state_is_supported,self.state.state_reference_count.eq(0)],
                            ['supported','unseen'],default='rare')
        groups = dict(state=self.states,support=support,transition=np.where(self.link,
                      np.where(self.transition,'changed','stable'),'disconnected'),
                      day=v.timestamp.dt.strftime('%Y-%m-%d'),segment=v.segment_id)
        tables = []
        for (scenario,m),(s,cut,active,ev) in self.streams.items():
            valid = s.notna()
            exp = self.dt.where(valid & valid.shift(fill_value=False) & self.link,0)
            check(exp.sum()==ev['operational_metrics'].Evaluable_monitored_seconds,'Group exposure')
            x = pd.DataFrame(dict(score=s,seconds=exp,raw=s.gt(cut),active=active,
                fallback=self.state.fallback_used & valid,episodes=v.timestamp.isin(ev['episode_evaluation'].Alert_start)))
            for kind,g in groups.items():
                by = x.groupby(g,observed=True)
                summary = by[['seconds','raw','active','fallback','episodes']].sum()
                if m!='State':
                    summary['fallback'] = np.nan
                summary['rows'] = by.size()
                summary['valid'] = by.score.count()
                summary['coverage'] = summary.valid/summary.rows
                sparse = summary.valid.lt(100)
                summary['sparse'] = sparse
                summary['rate'] = (summary.raw/summary.valid).mask(sparse)
                summary['median'] = by.score.median().mask(sparse)
                summary['p95'] = by.score.quantile(.95).mask(sparse)
                tables.append(summary.rename_axis('group').reset_index().assign(model=m,scenario=scenario,kind=kind))
        result = pd.concat(tables,ignore_index=True)
        t = result.kind.isin(['day','segment'])
        self.csv('state_robustness',result[~t])
        self.csv('temporal_robustness',result[t])
        shift = pd.read_csv(self.reports/'state_aware_baseline/state_distribution.csv',dtype={'state':str})
        self.csv('state_shift',shift.assign(scenario='training metadata versus validation'))
        for kind in ['state','day','segment','transition']:
            a = result[(result.kind==kind)&(result.scenario=='primary_full')]
            field = 'episodes' if kind in ['day','segment'] else 'rate'
            matrix = a.pivot(index='model',columns='group',values=field)
            if len(matrix.columns)>14:
                matrix = matrix[matrix.sum().nlargest(14).index]
            self.heat(kind+'_'+field,matrix,field+' (top 14 groups at most)')

    def benchmark(self):
        rows = []
        base = self.v.loc[self.common].iloc[:32768]
        for r in self.rows:
            m = r['model']
            stats = []
            for _ in range(4):
                t = time.perf_counter()
                model = self.load(r)
                a = time.perf_counter()
                x = base[iso.META+r['features']]
                b = time.perf_counter()
                out = self.infer(r,x)
                c = time.perf_counter()
                if m.startswith('PCA'):
                    for _,detail in pca.batches(model,x):
                        detail['squared'].argmax(axis=1)
                d = time.perf_counter()
                stats.append([a-t,b-a,c-b,d-c if m.startswith('PCA') else np.nan,len(out)/(c-b)])
                del model,out
            record = dict(model=m,scenario='first 32768 common',features=r['feature_count'],
                artifact_bytes=sum((self.root/f).stat().st_size for f in r['artifacts']),
                historical_fit_seconds=self.orig.loc[m,'fit_seconds'],peak_process_bytes=self.proc.memory_info().peak_wset,
                context='lag 6, up to 5min, EMA 30' if m.endswith('-C') else 'current')
            for name,values in zip(['load_seconds','projection_seconds','inference_seconds','extra_residual_seconds','rows_per_second'],np.array(stats[1:]).T):
                record[name] = np.median(values)
                record[name+'_iqr'] = np.subtract(*np.percentile(values,[75,25]))
            rows.append(record)
        self.bench = self.csv('computational_benchmark',rows).set_index('model')
        for name,unit in [('inference_seconds','Batch seconds'),('rows_per_second','Rows/s'),
                          ('features','Input columns'),('artifact_bytes','Bytes')]:
            self.bars(name,self.bench[[name]],unit,'first 32768 common | median of three')

    def criteria(self):
        items = []
        for criterion,metric in [('integrity','SHA-256'),('replay','counts and tolerance'),('schema','ordered hashes'),
                ('alignment','timestamp, segment, labels'),('leakage','projected inputs'),('direction','strict upper tail'),
                ('serialization','trusted reload'),('tests','all five suites')]:
            items.append(['technical',criterion,metric,'Reproducible comparison','engineering review',
                          'pending suite' if criterion=='tests' else 'phase checks','mandatory',
                          'not assessable' if criterion=='tests' else 'pass'])
        for criterion,metric,why,owner,evidence in [
            ('missed failure','event recall','bound failure risk','safety lead','one event'),
            ('warning','actionable lead s','allow intervention','maintenance planner','duration bands only'),
            ('workload','unmatched/day','staff capacity','operators','conditional rates'),
            ('availability','monitored fraction','avoid blind periods','operations','relative exposure only'),
            ('latency','end-to-end p99 s','meet response time','platform team','batch timings only'),
            ('ground truth','verified coverage','interpret unmatched','log custodian','G assumed'),
            ('independence','distinct failures','check transfer','reliability team','one reused event'),
            ('streaming','feature and decision parity','avoid deployment skew','platform team','offline only'),
            ('safety','approved hazard review','safe response','safety board','absent')]:
            items.append(['industrial',criterion,metric,why,owner+' approval and limits',evidence,'unverified','not assessable'])
        items.append(['research','warning evidence','F3 activation','retain plausible warnings','human selection',
                      'decision matrix with trade-offs','provisional','not assessable'])
        self.criteria_table = pd.DataFrame(items,columns='gate criterion metric rationale stakeholder evidence verification result'.split())
        self.csv('operational_acceptance_criteria',self.criteria_table)

    def pareto(self):
        import matplotlib.pyplot as plt
        rows,pairs = [],[]
        base = dict(Detected_failure_events=1,Unmatched_episodes_per_monitored_day=-1)
        for name,scenario,directions in [('operations','primary_common',base),
               ('cost','primary_common',dict(**base,rows_per_second=1,artifact_bytes=-1)),
               ('cap','budget_common',base),('detected','primary_common',dict(**base,lead_seconds=1)),
               ('ranking','primary_common',dict(**base,average_precision=1))]:
            df = self.op[self.op.scenario==scenario].set_index('model').join(self.bench[['rows_per_second','artifact_bytes']])
            df = df.join(self.pt[self.pt.scenario==scenario].set_index('model')[['average_precision']])
            x = df[list(directions)]*pd.Series(directions)
            for m,v in x.iterrows():
                wins = [k for k,u in x.iterrows() if dominates(u.values,v.values)]
                rows.append(dict(frontier=name,scenario=scenario,model=m,directions=json.dumps(directions),
                    status='unassessable' if v.isna().any() else ('dominated' if wins else 'frontier'),dominators=','.join(wins)))
                pairs.extend(dict(frontier=name,scenario=scenario,model=m,dominates_by=k) for k in wins)
        self.front = self.csv('pareto_frontiers',rows)
        self.csv('pareto_dominance_pairs',pairs)
        for name,col,label in [('detected','lead_seconds','Earliest lead (s)'),('operations','Detected_failure_events','Detected events'),
                    ('cap','Detected_failure_events','Detected events'),('cost','rows_per_second','Batch rows/s'),
                    ('availability','Monitoring_coverage_pct','Relative exposure (%)')]:
            scenario = 'budget_common' if name=='cap' else ('primary_full' if name=='availability' else 'primary_common')
            df = self.op[self.op.scenario==scenario].set_index('model').join(self.bench[['rows_per_second']])
            fig,ax = plt.subplots(figsize=(11,6))
            for i,(m,row) in enumerate(df.dropna(subset=[col]).iterrows()):
                x,y = row.Unmatched_episodes_per_monitored_day,row[col]
                color = 'teal' if m in self.front.query("frontier==@name and status=='frontier'").model.values else 'slategray'
                ax.scatter(x,y,color=color)
                ax.annotate(m,(x,y),xytext=(0,6+12*(i%3)),textcoords='offset points')
            ax.margins(.17)
            ax.set(xlabel='Unmatched episodes per monitored day',ylabel=label)
            self.figure(fig,'tradeoff_'+name,scenario+(' | teal = frontier across declared objectives' if name!='availability' else ''))

    def costs(self):
        from itertools import combinations
        import matplotlib.pyplot as plt
        rows,pairs = [],[]
        for scenario in ['primary_common','budget_common']:
            d = self.op[self.op.scenario==scenario].set_index('model')
            for m,a in d.iterrows():
                for r in np.logspace(-2,4,25):
                    rows.append(dict(model=m,scenario=scenario,ratio=r,
                        hypothetical_cost=r*a.Missed_failure_events+a.Unmatched_episodes))
            for a,b in combinations(IDS,2):
                ratio = breakeven(*d.loc[a,['Missed_failure_events','Unmatched_episodes']],
                                  *d.loc[b,['Missed_failure_events','Unmatched_episodes']])
                pairs.append(dict(model=a,other=b,scenario=scenario,ratio=ratio))
            wide = pd.DataFrame(rows).query('scenario==@scenario').pivot(index='model',columns='ratio',values='hypothetical_cost')
            ax = wide.T.plot(logx=True,logy=True,figsize=(10,5))
            ax.set(xlabel='Miss / investigation cost ratio',ylabel='Investigation equivalents')
            self.figure(ax.figure,'hypothetical_'+scenario,scenario)
            wide.columns = [f'{x:.2g}' for x in wide.columns]
            self.heat('sensitivity_'+scenario,np.log10(wide),'log10 hypothetical cost by ratio',scenario)
        self.csv('cost_sensitivity',rows)
        self.csv('cost_break_even',pairs)


def dominates(a,b):
    return bool(np.all(a>=b) and np.any(a>b))


def breakeven(ma,ua,mb,ub):
    values = np.array([ma,ua,mb,ub],float)
    check(np.isfinite(values).all() and values.min()>=0,'Invalid cost inputs')
    ratio = (ub-ua)/(ma-mb) if ma!=mb else np.nan
    return ratio if ratio>=0 else np.nan


class Study(Decision):
    """Freeze the proposal only after evidence checks."""

    def select(self):
        decision = propose(self.primary.index[self.primary.Detected_failure_events.gt(0)])
        check(set(decision['eligible'])==set(self.orig.index[self.orig.Detected_failure_events.gt(0)])|{'Global'},
              'Review unexpected detection set before freezing')
        self.save('model_selection_decision',decision)
        text = [
            ('signed sensor attribution','late warning','longest active match and simplest reference'),
            ('low workload','support fallback and ties','measure conditioning and masking'),
            ('raw nonlinear baseline','costly and weak ranking','isolate raw representation'),
            ('switch context','large ties','measure binary input effects'),
            ('earliest observed warning','high workload and limited attribution','challenge warning lead'),
            ('best available ROC area','weak warning evidence','check ranking versus activation'),
            ('few episodes','binary score plateau','compare digital reconstruction'),
            ('residual attribution','two singleton matches','challenge temporal reconstruction')]
        rows = []
        for m,(strength,weakness,why) in zip(IDS,text):
            a = self.primary.loc[m]
            rows.append(dict(model=m,technical='conditional on final tests',detected=bool(a.Detected_failure_events),
                strengths=strength,weaknesses=weakness,rationale=why,role=decision['roles'][m],
                evidence='one reused validation event',lead_seconds=a.lead_seconds,available_unmatched=a.Unmatched_episodes,
                common_unmatched=self.old['primary_common'].loc[m,'Unmatched_episodes'],
                capped_common_unmatched=self.old['budget_common'].loc[m,'Unmatched_episodes'],
                exposure_days=a.Evaluable_monitored_days,rows_per_second=self.bench.loc[m,'rows_per_second']))
        self.matrix = self.csv('candidate_decision_matrix',rows)
        self.decision = decision

    def protocol(self):
        doc = dict(**self.decision,models=[r for r in self.rows if r['model'] in self.decision['eligible']],
            scenarios=SCENARIOS,primary='primary_full by model, paired primary_common on confirmatory set intersection',
            diagnostics='budget_common and budget_full use saved validation cutoffs unchanged. Report actual normal rates. No equal-rate guarantee.',
            procedure=[
             'Stop until a human approves the externally recorded protocol digest and explicitly authorizes held-out access.',
             'Verify approved hashes for code, notebook functions, configurations, artifacts and ordered inputs before loading.',
             'Read only required held-out fields after authorization. Separate labels. No fitting, tuning or selection.',
             'Score with the registered pipelines. Apply strict > with no rounding. Keep unavailable positions.',
             'Restart at missing scores, segment changes and gaps over 20 s. State changes alone do not reset. Activate after 30 elapsed seconds.',
             'Regenerate episodes and v2 evaluation per scenario. Save all outcomes and diagnostics, including failures.',
             'Preserve negative results. No replacement or revision after viewing outcomes. Label any later eight-model analysis exploratory with its own intersection.'],
            boundary='Start at configured test_start. Use the predeclared exclusive partition end B. For an open final partition use the successor tick of its last original processed timestamp at source resolution. Never subtract H from model-ready end.',
            coverage='Use documented reliable log endpoint G capped at original processed coverage. If undocumented, assume last original processed timestamp only for conditional documented-event reporting. Do not infer log completeness.',
            evaluation='H=24h. t+H<B and t+H<=G. Sum max(0,min(b,B-H,G-H)-a) on connected intervals. Separate zero and partial coverage. Match activation in [onset-H,onset) to earliest future positive-coverage event.',
            primary_metrics=['eligible event recall','unmatched per monitored day','episode precision','earliest lead seconds per event','eligible seconds','warning coverage'],
            secondary=['scoring coverage','confusion counts','precision','recall','specificity','F1','balanced accuracy','ROC area','AP and prevalence','ties and actual rates','persistence and durations','matched, unmatched, unevaluable and missed counts','state and gap diagnostics'],
            plots=['coverage','ROC and PR','confusion matrices','workload versus lead','event timelines','state burden','active duration'],
            reports=['access audit','replay checks','population and threshold tables','point and operational tables','episodes and event matches','all negative findings'],
            acceptance='Require technical gates and preserve missing lead as undefined. Industrial limits and safety approval absent. No deployment or unique winner from sparse events.',
            sources={k:v for k,v in self.history.items() if k.startswith(('src/','configs/'))},
            helper_hashes={str(i):digest(''.join(notebook(5)['cells'][i]['source']).encode()) for i in [135,165,178,248,280]})
        validate_protocol(doc,self.rows)
        self.save('heldout_test_protocol',doc)
        self.protocol_hash = digest(serialize(doc))
        md = ['# Frozen held-out research protocol',doc['status'],self.protocol_hash,
              'Global is the reference. Both temporal challengers remain provisional.']
        for k,v in doc.items():
            if k=='models':
                for r in v:
                    md += ['## '+r['model']]+['- **'+a+'**  '+str(b) for a,b in r.items()]
            elif isinstance(v,list):
                md += ['## '+k.replace('_',' ')]+['- '+str(item) for item in v]
            else:
                md += ['**'+k.replace('_',' ')+'**  '+str(v)]
        (self.out/'heldout_test_protocol.md').write_text('\n\n'.join(md),encoding='utf8')
        return self.protocol_hash

    def tests(self):
        import unittest
        import io
        records = []
        for name in ['evaluation','state_aware','isolation_forest','pca_detector','model_comparison']:
            suite = unittest.TestLoader().discover(str(self.root/'tests'),pattern='test_'+name+'.py')
            stream = io.StringIO()
            result = unittest.TextTestRunner(stream=stream).run(suite)
            check(result.testsRun and result.wasSuccessful() and not result.skipped,stream.getvalue())
            records.append(dict(suite=name,passed=result.testsRun,failures=len(result.failures),errors=len(result.errors)))
        self.results = self.csv('validation_test_summary',records)
        self.criteria_table.loc[self.criteria_table.criterion=='tests',['evidence','result']] = ['five suites','pass']
        self.csv('operational_acceptance_criteria',self.criteria_table)
        self.matrix['technical'] = 'pass within replay scope'
        self.csv('candidate_decision_matrix',self.matrix)
        return self.results

    def finish(self):
        from PIL import Image
        import nbformat
        import copy
        doc = notebook(5)
        nbformat.validate(nbformat.from_dict(copy.deepcopy(doc)))
        # Compare against the Step 13 notebook even after Step 14 is committed.
        baseline = 'deb9065677d88db754e62f438fe1d59484034e72'
        original = json.loads(subprocess.check_output(['git','show',baseline+':'+self.rel(self.notebook)],cwd=self.root))
        check(doc['cells'][:327]==original['cells'],'Historical cells')
        source = Path(__file__).read_text(encoding='utf8')
        for cell in doc['cells'][327:]:
            if cell['cell_type']=='code':
                source += '\n'+''.join(cell['source'])
        calls = [node.func.attr for node in ast.walk(ast.parse(source)) if isinstance(node,ast.Call)
                 and isinstance(node.func,ast.Attribute)]
        check(not set(calls).intersection({'fit','fit_transform','partial_fit','calibrate'}) and calls.count('read_parquet')==1,'Static audit')
        check(iso.checksum(self.out/'heldout_test_protocol.json')==self.protocol_hash,'Protocol changed')
        for r in self.rows:
            verify(self.root,r['artifacts'])
            check((self.root/r['configuration']).exists(),r['model'])
        for path in self.out.rglob('*'):
            if path.suffix=='.csv':
                df = table(path)
                check(len(df) and not any(k.startswith('Unnamed') for k in df),path)
            elif path.suffix=='.json':
                check(isinstance(read(path),(dict,list)),path)
            elif path.suffix=='.png':
                with Image.open(path) as im:
                    im.verify()
        self.checkpoint(5,'364,366',str(self.results.passed.sum())+' passed')
        manifest = {self.rel(p):iso.checksum(p) for p in self.out.rglob('*')
                    if p.is_file() and p.name!='artifact_integrity_manifest.json'}
        self.save('artifact_integrity_manifest',manifest)
        verify(self.root,read(self.out/'artifact_integrity_manifest.json'))
        return len(manifest)


def propose(detected):
    ids = [m for m in IDS if m in detected or m=='Global']
    return dict(eligible=ids,reference=['Global'],challengers=ids[1:],winner=None,
        production_ready=False,status='PENDING_HUMAN_APPROVAL',
        roles={m:'reference' if m=='Global' else ('challenger' if m in ids else 'scientific comparator') for m in IDS})


def validate_protocol(doc,rows):
    check(doc['status']=='PENDING_HUMAN_APPROVAL' and doc['scenarios']==SCENARIOS,'Approval or scenario drift')
    check(doc['models']==[r for r in rows if r['model'] in doc['eligible']],'Contract changed')
    check([r['model'] for r in doc['models']]==doc['eligible'] and doc['eligible']==['Global']+doc['challengers'],'Candidates')
    for k in ['boundary','coverage','evaluation','primary_metrics','secondary','procedure','plots','acceptance']:
        check(doc.get(k),k)
