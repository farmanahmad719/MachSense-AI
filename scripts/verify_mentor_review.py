"""Archive-aware read-only audit after Notebook 06 Step 15."""
import base64
import json
from hashlib import sha256
import subprocess
import nbformat
import pandas as pd
import numpy as np
from scripts.operational_freeze import (ROOT,OP,FORM,IND,BOOK,SNAP,REG,PRIOR,APP,gate,confirm,read,digest,require,rel)
from scripts.operational_review import FROZEN
from scripts.review_sections import verify_seal
from scripts.independent_review import verify_protocol

from scripts.notebook_history import notebook, evidence

def verify_complete():
    df,records=gate()
    require(digest(REG)==FROZEN and len(confirm()['rows'])==len(records)==96,'registry')
    for folder in [OP,FORM,IND]:
        verify_seal(folder)
    verify_protocol()
    snapshot=read(SNAP)
    doc=notebook(6,15)
    prior=snapshot['cells']
    require(doc['cells'][:len(prior)]==prior,'historical cell changed')
    require(doc['metadata']['mach_sense']['completed_steps']==list(range(1,16)),'steps')
    require(len(set(c['id'] for c in doc['cells']))==len(doc['cells']),'ids')
    nbformat.validate(nbformat.from_dict(doc))
    plots={digest(p) for folder in [OP,FORM,IND] for p in (folder/'plots').glob('*.png')}
    images=0
    code=0
    for c in doc['cells'][len(prior):]:
        if c['cell_type']!='code':continue
        compile(''.join(c['source']),c['id'],'exec')
        require(c['execution_count'] and c['outputs'],c['id'])
        code+=1
        for item in c['outputs']:
            require(item['output_type']!='error',c['id'])
            if 'image/png' in item.get('data',{}):
                require(sha256(base64.b64decode(item['data']['image/png'])).hexdigest() in plots,'plot')
                images+=1
    require(code==41,'substeps')
    replay=read(OP/'score_replay_verification.json')
    require(len(replay['traces'])==96 and all(digest(ROOT/p)==h for p,h in replay['traces'].items()),'traces')
    access=read(OP/'data_access_audit.json')
    require(set(access['training']['opens']+access['evaluation'])=={'data/processed/train.parquet','data/processed/validation.parquet'},'access')
    require(set(access['evaluation_arrays'])=={rel(p) for _,p in records.values()},'evaluation paths')
    d=pd.read_csv(OP/'operational_metrics.csv').set_index(['id','support'])
    eps=pd.read_csv(OP/'episode_evaluation.csv',parse_dates=['Alert_start','exceedance_start','last_active'])
    require(((eps.Alert_start-eps.exceedance_start).dt.total_seconds()>=30).all(),'backdated')
    require(((eps.last_active-eps.Alert_start).dt.total_seconds()==eps.duration_s).all(),'duration')
    for status in ['Matched','Unmatched','Unevaluable']:
        n=eps[eps.Status==status].groupby(['id','support']).size().reindex(d.index,fill_value=0)
        require((n==d[status.lower()]).all(),status)
    require(d.lead_min.isna().equals(d.detected.eq(0)) and (d.longest_s<=d.active_before_s).all(),'lead')
    for path in [ROOT/'mentor_review_v1.json']:
        if path.exists():
            for f,h in read(path)['sha256'].items():require(digest(evidence(f,h))==h,f)
    subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
    print(dict(original_cells=len(prior),total_cells=len(doc['cells']),executed_new=code,embedded=images,plots=len(plots),
        configurations=len(records),episodes=len(eps),verified=True))

if __name__=='__main__':verify_complete()
