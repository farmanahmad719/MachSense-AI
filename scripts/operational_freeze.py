"""Step 13 gate and immutable training reference registry."""
import json,sys,subprocess
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from scripts.development_diagnostics import verify_runs,require,read,digest,ROOT,BASE,OUT as PRIOR
from scripts.forecast_features import features,SETS
from scripts.forecast_folds import mask,partitions,HOURS,FOLDS,OUT as SPEC,G
from scripts.forecast_ranking import reload_pair,score,ENV
from scripts.verify_targets import source

OP=BASE/'operational_evaluation/v1'
FORM=BASE/'formal_comparison/v1'
IND=BASE/'independent_evaluation/v1'
BOOK=ROOT/'notebooks/06_failure_prediction.ipynb'
SNAP=ROOT/'archive/notebooks/failure_prediction/steps_01_12/v1'/BOOK.name
REG=OP/'threshold_registry.json'
LOCK=OP/'threshold_registry.sha256'
APP=OP/'approval.json'

def write(path,obj):
    with path.open('x',encoding='utf8') as f:
        json.dump(obj,f,indent=2,allow_nan=False,default=str)

def rel(p):
    return p.relative_to(ROOT).as_posix()

def gate():
    require(__debug__ and digest(APP)=='41fb2eb5856fc71e1090987762e4a35e0766afeda23922bd09b31e2a74ee7e37','approval')
    auth=read(APP)
    require(digest(ROOT/auth['policy'])==auth['sha256'],'policy')
    old=read(PRIOR/'manifest.json')
    for group in ['10','11','12','shared']:
        for name,val in old[group].items():
            p=ROOT/name
            if p==BOOK and SNAP.exists(): p=SNAP
            require(digest(p)==val,name)
    df,records,hashes,plan=verify_runs()
    require(hashes==read(PRIOR/'artifact_hashes.json') and ENV==plan['environment'],'history/environment')
    require(plan['features']==SETS and plan['folds']==read(SPEC/'fold_specification.json'),'specifications')
    return df,records

def allowed(path):
    if path not in [source(k,'processed') for k in ['train','validation']]:
        raise PermissionError(path)

def audit_paths(stage):
    log=[]
    def hook(event,args):
        if event!='open' or not isinstance(args[0],(str,bytes)):return
        p=Path(args[0].decode() if isinstance(args[0],bytes) else args[0]).absolute()
        if p.is_relative_to(ROOT/'data'):
            allowed(p)
            log.append(rel(p))
    sys.addaudithook(hook)
    return log

def populations(stage):
    ref=pd.read_csv(SPEC/'feature_availability.csv').set_index(['fold','side','hours','configuration'])
    for i,side,a,b,ids,d in partitions(True):
        if side!=stage: continue
        x=features(d)[0]
        require(x.index.equals(d.index) and d.timestamp.min()>=a and d.timestamp.max()<b,'time')
        for h in HOURS:
            eligible=mask(d,h,b).to_numpy(dtype=bool)
            y=d[f'failure_within_{h}h'].to_numpy(dtype=float,na_value=np.nan)
            ready={}
            for k,names in SETS.items():
                ok=eligible & np.isfinite(x[names].to_numpy()).all(axis=1)
                r=ref.loc[i,side,h,k]
                require([eligible.sum(),ok.sum(),y[ok].sum(),(y[ok]==0).sum()]==[r.eligible,r.ready,r.positive,r.negative],'counts')
                require(sorted(d.loc[ok & (y==1),'next_failure_event_id'].unique())==ids,'events')
                ready[k]=ok
            yield i,h,d,x,y,eligible,ready

def threshold(values,labels,side):
    if side!='train':raise PermissionError(side)
    v=np.asarray(values,dtype=np.float64)
    normal=v[(np.asarray(labels)==0)&np.isfinite(v)]
    n=len(normal)
    if not n:return dict(available=False,normal_n=0,threshold=None)
    u,c=np.unique(normal,return_counts=True)
    a=np.sort(normal)
    r=.99*(n-1)
    lo,hi=int(np.floor(r)),int(np.ceil(r))
    t=float(a[lo]+(r-lo)*(a[hi]-a[lo]))
    if not np.isfinite(t):return dict(available=False,normal_n=n,threshold=None)
    return dict(available=True,normal_n=n,threshold=t,minimum=float(u[0]),maximum=float(u[-1]),
        below=int((a<t).sum()),equal=int((a==t).sum()),above=int((a>t).sum()),
        rate=float((a>t).mean()),tie_share=float((a==t).mean()),distinct=len(u),
        mode=float(u[c.argmax()]),modal_share=float(c.max()/n))

def confirm(reg=REG,lock=LOCK):
    require(digest(reg)==lock.read_text().strip(),'registry modified')
    return read(reg)

def inputs():
    return {rel(p):digest(p) for p in [source(s,'processed') for s in ['train','validation']]}

def freeze():
    df,records=gate()
    require(not REG.exists() and not LOCK.exists(),'already frozen')
    if not SNAP.exists():
        SNAP.parent.mkdir(parents=True,exist_ok=True)
        with SNAP.open('xb') as f:f.write(BOOK.read_bytes())
    require(digest(SNAP)==digest(BOOK),'snapshot')
    log=audit_paths('train')
    paths=inputs()
    rows={}
    populations_log=[]
    with threadpool_limits(1,user_api='blas'):
        for i,h,d,x,y,eligible,ready in populations('train'):
            for k,ok in ready.items():
                subset=x.loc[ok,SETS[k]]
                populations_log.append(dict(fold=i,hours=h,configuration=k,total=len(d),eligible=int(eligible.sum()),ready=len(subset),feature_unavailable=int(eligible.sum()-ok.sum())))
                for key in df.index[(df.fold==i)&(df.hours==h)&(df.configuration==k)]:
                    r,path=records[key]
                    m,z=reload_pair(r['algorithm'],path.parent)
                    scores=score(r['algorithm'],m,z,subset,SETS[k])
                    result=threshold(scores,y[ok],'train')
                    rows[key]=dict(id=key,fold=i,hours=h,configuration=k,algorithm=r['algorithm'],weight=r['weight'],
                        artifact=rel(path.parent),dtype=str(scores.dtype),nonfinite=int((~np.isfinite(scores)).sum()),**result)
                    del m,z,scores
            print(i,h,len(rows),flush=True)
    require(len(rows)==96,'missing')
    write(REG,dict(policy=read(APP)['sha256'],approval=digest(APP),inputs=paths,rows=rows))
    with LOCK.open('x') as f:f.write(digest(REG))
    confirm()
    pd.DataFrame(rows.values()).to_csv(OP/'threshold_summary.csv',index=False)
    write(OP/'training_access.json',dict(opens=log,hashes=paths,populations=populations_log))
    write(OP/'evaluation_configuration.json',dict(environment=ENV,registry_sha256=digest(REG),
        git=subprocess.check_output(['git','--no-optional-locks','status','-sb'],cwd=ROOT,text=True).splitlines(),
        policy=read(ROOT/read(APP)['policy']),snapshot=rel(SNAP),snapshot_sha256=digest(SNAP),
        paths=list(paths),folds=read(SPEC/'fold_specification.json'),features=SETS,ground_end=str(G)))

if __name__=='__main__':freeze()
