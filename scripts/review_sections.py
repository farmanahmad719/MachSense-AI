"""Append executed evidence views without rerunning any historical cell."""
import json
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from scripts.operational_freeze import BOOK,OP,FORM,IND,rel,digest,ROOT,read,write,require

def append(step,sections):
    doc=read(BOOK)
    completed=doc['metadata']['mach_sense']['completed_steps']
    require(completed==list(range(1,step)),'step order')
    cells=doc['cells']
    count=max(c.get('execution_count') or 0 for c in cells)+1
    shell=InteractiveShell.instance()
    folder={13:OP,14:FORM,15:IND}[step]
    setup=f"""from pathlib import Path
import json
import pandas as pd
from IPython.display import Image, display
root = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
folder = root / '{rel(folder)}'
def table(name):
    return pd.read_csv(folder / (name + '.csv'))
def record(name):
    return json.loads((folder / (name + '.json')).read_bytes())
def figure(name):
    display(Image(filename=str(folder / 'plots' / (name + '.png')), width=1050))
"""
    for j,(title,objective,code,note) in enumerate(sections,1):
        key=f'mach-review-{step}-{j}'
        heading=('## ' if j==1 else '### ')+f'{step}.{j} · {title}\n{objective}'
        if j==1:code=setup+code
        with capture_output() as cap:
            result=shell.run_cell(code)
        result.raise_error()
        require(not cap.stderr and (cap.stdout or cap.outputs),cap.stderr or key)
        out=[]
        if cap.stdout:out.append(dict(output_type='stream',name='stdout',text=cap.stdout.splitlines(True)))
        out.extend(dict(output_type='display_data',metadata=o.metadata,data=o.data) for o in cap.outputs)
        cells.extend([dict(id=key+'-intro',cell_type='markdown',metadata={},source=heading.splitlines(True)),
            dict(id=key,cell_type='code',metadata={},source=code.splitlines(True),execution_count=count,outputs=out),
            dict(id=key+'-note',cell_type='markdown',metadata={},source=note.splitlines(True))])
        count+=1
    completed.append(step)
    require(len({c['id'] for c in cells})==len(cells),'ids')
    nbformat.validate(nbformat.from_dict(doc))
    BOOK.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n',encoding='utf8')

def seal(folder,step,sources):
    files=[p for p in folder.rglob('*') if p.is_file()]
    files+=[ROOT/f'CODEX_NOTEBOOK_06_STEP_{step}_REPORT.md']+[ROOT/name for name in sources]
    write(folder/'artifact_integrity_manifest.json',{'step':step,'sha256':{rel(p):digest(p) for p in sorted(files)}})

def verify_seal(folder):
    for f,h in read(folder/'artifact_integrity_manifest.json')['sha256'].items():
        require(digest(ROOT/f)==h,f)
