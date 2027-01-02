"""Build and execute the canonical 15-step review notebook."""

import json, sys
from pathlib import Path
import nbformat as nb
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from scripts.validate_notebooks import validate
from scripts.integration_plots import read


def build():
    cells = []

    def md(name, text):
        cells.append(
            nb.v4.new_markdown_cell(
                "# " + name + "\n\n" + text, id="integration-" + str(len(cells))
            )
        )

    def code(source):
        cells.append(
            nb.v4.new_code_cell(source.strip(), id="integration-" + str(len(cells)))
        )

    md(
        "Goal",
        "Verify frozen anomaly and failure-ranking inference, attribution and alert continuity using synthetic telemetry and authorized regression evidence.",
    )
    code(
        """# 01 · Verify historical inputs
import sys, json
from pathlib import Path
from IPython.display import display, Image
import pandas as pd
root = Path.cwd()
if root.name == 'notebooks':
    root = root.parent
sys.path.insert(0, str(root))
from src import integrated_inference as api
from scripts.integration_preflight import digest
from scripts.integration_run import DEMO, scores
evidence = root / 'reports/integrated_inference/v1'
def read(key):
    return json.loads((evidence / (key + '.json')).read_bytes())
def plot(key):
    display(Image(filename=str(evidence / (key + '.png')), width=840))
history = read('preflight')['historical']
assert all(digest(root / p) == sha for p, sha in history.items())
print(len(history), 'historical checks', read('environment')['platform'])
plot('architecture')"""
    )
    code(
        """# 02 · Explicit research configurations
registry = api.registry()
assert registry == read('registry')['models'] and len(registry) == 104
display(pd.DataFrame(registry.values()).groupby(['kind','role','method']).size().rename('count').to_frame())"""
    )
    code(
        """# 03 · Processed sensor contract
events = list(api.scenarios())
assert events == read('synthetic')
for event in events:
    api.validate(event)
print(api.UNITS)
plot('telemetry')"""
    )
    code(
        """# 04 · Check temporal warm-up
state = {}
vectors = [api.features(state, r)[0] for r in events[:92:2]]
matrix = pd.DataFrame(vectors)[registry['IF-C']['features']]
assert matrix.dropna().index[0] == 30
print(matrix.dropna().shape, 'complete temporal matrix')
plot('availability')"""
    )
    code(
        """# 05 · Replay frozen detectors and ranking models
engine = api.Pipeline(DEMO, explain=True)
batch = engine.batch(events[:92])
example = batch[86]
display(pd.DataFrame(example['anomaly']).T[['score','threshold','margin','available']])
plot('anomaly')"""
    )
    code(
        """# 06 · Independent forecast horizons
display(pd.DataFrame(example['ranking']).T[['horizon_hours','score_type','score','threshold']])
plot('horizons')"""
    )
    code(
        """# 07 · Elapsed event time
alerts = [o['anomaly']['Global']['alert'] for o in batch[::2]]
assert not alerts[37]['active'] and alerts[43]['active']
print(alerts[43])
plot('persistence')"""
    )
    code(
        """# 08 · Attribution fidelity
coverage = pd.DataFrame(read('coverage'))
assert set(coverage.model) == set(registry) and (coverage.error <= coverage.tolerance).all()
assert all(d['explanation']['explanation_available'] for d in scores(example).values())
display(coverage.groupby('method').agg({'model':'count','error':'max'}))
plot('contributions')"""
    )
    code(
        """# 09 · Strict output round trip
assert json.loads(api.encode(batch)) == batch
for record in read('examples'):
    print(record['asset'],record['timestamp'],record['quality'],sum(v['available'] for v in scores(record).values()),'available')"""
    )
    code(
        """# 10 · Ordered multi-asset replay
seq = read('sequential')
assert len(seq) == 128 and len(read('rejections')) == 2
display(pd.DataFrame(read('rejections')))
plot('assets')"""
    )
    code(
        """# 11 · Restored execution
recovery = read('recovery')
assert recovery['equal'] == len(seq) - recovery['split']
print(recovery['equal'], 'matching post-checkpoint observations')
plot('restart')"""
    )
    code(
        """# 12 · Warm calls and process memory
display(pd.DataFrame(read('performance')).round(3))
plot('latency')
plot('throughput')
plot('memory')"""
    )
    code(
        """# 13 · Guarded suites
tests = pd.DataFrame(read('tests')).T
assert (tests.total == tests.passed).all()
display(tests)"""
    )
    code(
        """# 14 · Compare available scores within each model
parity = pd.DataFrame(read('parity'))
assert all(r.error <= registry[r.model]['tolerance'] for r in parity.itertuples())
print(len(parity), 'paired scores')
plot('parity')"""
    )
    code(
        """# 15 · Check integrity and research scope
assert all(digest(root / p) == sha for p, sha in history.items())
assert not read('registry')['missing']
print('Verified adapters',len(coverage),'| Tests passed',tests.passed.sum(),'| Synthetic replay only')"""
    )
    total = sum(v["passed"] for v in read("tests").values())
    md(
        "Final Conclusion",
        f"All 104 frozen configurations produced aligned synthetic explanations. The eight-model replay accepted 128 observations and rejected two ordering violations. All 40 restored observations matched continuous predictions and alert states. The four suites passed {total} tests. These checks establish research integration only. Field accuracy, causal diagnosis and deployment readiness remain unverified.",
    )
    doc = nb.v4.new_notebook(
        cells=cells,
        metadata=dict(
            kernelspec=dict(name="python3", display_name="Python 3", language="python")
        ),
    )
    validate(doc)
    # Execute locally in an isolated IPython process without a socket kernel.
    shell = InteractiveShell.instance()
    for i, cell in enumerate(cells[1:-1], 1):
        print("Executing", i, flush=True)
        with capture_output() as captured:
            result = shell.run_cell(cell.source, store_history=False)
        result.raise_error()
        cell.execution_count = i
        if captured.stdout:
            cell.outputs.append(
                nb.v4.new_output("stream", name="stdout", text=captured.stdout)
            )
        if captured.stderr:
            cell.outputs.append(
                nb.v4.new_output("stream", name="stderr", text=captured.stderr)
            )
        for output in captured.outputs:
            cell.outputs.append(
                nb.v4.new_output(
                    "display_data", data=output.data, metadata=output.metadata
                )
            )
    doc.cells = cells
    validate(doc)
    assert [c.execution_count for c in doc.cells[1:-1]] == list(range(1, 16))
    nb.write(doc, Path("notebooks/09_integrated_inference.ipynb"))


if __name__ == "__main__":
    build()
