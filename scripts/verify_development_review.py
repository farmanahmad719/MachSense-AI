"""Verify evidence without loading models or accessing datasets."""
import json
from hashlib import sha256
import nbformat
from scripts.development_diagnostics import OUT, ROOT, PRE, PLAN, digest, read, require, verify_runs

def evidence():
    _,_,hashes,_ = verify_runs()
    require(hashes==read(OUT/'artifact_hashes.json'),'artifact set')
    notebook=ROOT/'notebooks/06_failure_prediction.ipynb'
    from scripts.notebook_history import evidence as historical
    sealed=read(OUT/'manifest.json')['shared']
    doc=read(historical(notebook.relative_to(ROOT).as_posix(),sealed[notebook.relative_to(ROOT).as_posix()]))
    cells=doc['cells']
    require(len(set(c['id'] for c in cells))==len(cells),'duplicate cells')
    nbformat.validate(nbformat.from_dict(doc))
    require(doc['metadata']['mach_sense']['completed_steps']==list(range(1,13)),'steps')
    require([c['id'] for c in cells[-9:] if c['cell_type']=='code']==
        [f'development-review-{i}' for i in (10,11,12)],'review cells')
    result={}
    for step,n,files in [
        (10,5,['artifact_hashes.json','scores.csv','ap_components.csv','forest_blocks.csv',
               'matched.csv','stability.csv','ties.png','bands.png']),
        (11,4,['output_contract.json']),
        (12,8,['threshold_policy.json','threshold_policy.md','operational_specification.md'])]:
        log=OUT/f'tests_{step}.txt'
        text=log.read_text()
        require(f'Ran {n} tests' in text and text.strip().endswith('OK'),log.name)
        paths=[OUT/name for name in files]+[log,ROOT/f'tests/test_review_{step}.py',
            ROOT/f'CODEX_NOTEBOOK_06_STEP_{step}_REPORT.md']
        result[str(step)]={f.relative_to(ROOT).as_posix():digest(f) for f in paths}
    paths=[notebook,PLAN,PRE/'audit.json',PRE/'comparison.csv',ROOT/'src/evaluate.py',
        ROOT/'src/anomaly_alerts.py']+[ROOT/'scripts'/f'{name}.py' for name in
        ['append_review','development_diagnostics','ranking_contract','verify_development_review']]
    result['shared']={name:digest(historical(name,sealed[name])) for name in (f.relative_to(ROOT).as_posix() for f in paths)}
    result['through_step_9_cells_sha256']=sha256(json.dumps(cells[:-9],sort_keys=True).encode()).hexdigest()
    return result

if __name__=='__main__':
    require(evidence()==read(OUT/'manifest.json'),'review evidence mismatch')
    print('Historical evidence, 96 experiments and Steps 10–12 verified.')
