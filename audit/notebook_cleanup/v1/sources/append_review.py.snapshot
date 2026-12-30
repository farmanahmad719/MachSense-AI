"""Execute just the requested review cell. Never replay historical training cells."""

import json
from pathlib import Path
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "notebooks/06_failure_prediction.ipynb"
SETUP = """from pathlib import Path
import json
import pandas as pd
from IPython.display import Image, display
root = Path.cwd()
if root.name == 'notebooks':
    root = root.parent
evidence = root / 'reports/failure_prediction/steps_10_12/v1'
"""


def append(step, title, code, note):
    doc = json.loads(FILE.read_bytes())
    completed = doc["metadata"]["mach_sense"]["completed_steps"]
    if completed != list(range(1, step)):
        raise ValueError("Unexpected prior step")
    old = doc["cells"]
    prefix = f"development-review-{step}"
    count = max(c.get("execution_count") or 0 for c in old) + 1
    shell = InteractiveShell.instance()
    with capture_output() as cap:
        result = shell.run_cell(SETUP + code)
    result.raise_error()
    if cap.stderr:
        raise RuntimeError(cap.stderr)
    outputs = [dict(output_type="stream", name="stdout", text=cap.stdout.splitlines(True))]
    outputs.extend(
        dict(output_type="display_data", metadata=o.metadata, data=o.data) for o in cap.outputs
    )
    old.extend(
        [
            dict(
                id=prefix + "-intro",
                metadata={},
                cell_type="markdown",
                source=[f"## Step {step} · {title}"],
            ),
            dict(
                id=prefix,
                metadata={},
                cell_type="code",
                source=(SETUP + code).splitlines(True),
                execution_count=count,
                outputs=outputs,
            ),
            dict(
                id=prefix + "-note", metadata={}, cell_type="markdown", source=note.splitlines(True)
            ),
        ]
    )
    completed.append(step)
    nbformat.validate(nbformat.from_dict(doc))
    FILE.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    print(cap.stdout)


def step10():
    append(
        10,
        "Ranking robustness and search feasibility",
        """scores = pd.read_csv(evidence / 'scores.csv')
assert len(scores) == scores.id.nunique() == 96
forest = scores.query("algorithm == 'RF' and hours == 1")
print(forest[['id','distinct','mode_share','ap','common_ap','auc']].round(6).to_string(index=False))
print('24-hour AP / prevalence range', scores.query('hours == 24').ratio.agg(['min','max']).round(4).tolist())
for plot in ['ties', 'bands']:
    display(Image(filename=str(evidence / (plot + '.png'))))""",
        """On F2 every positive tied at zero for the 1, 6 and 12-hour forests. On F3 the final 60 positives contributed 93.6–97.6% of unweighted one-hour forest AP.  
All 24-hour runs fell below prevalence. Defer search until independent events support nested chronological validation. [Diagnostics](../CODEX_NOTEBOOK_06_STEP_10_REPORT.md)""",
    )


def step11():
    append(
        11,
        "Calibration feasibility and score semantics",
        """contract = json.loads((evidence / 'output_contract.json').read_text())
print(contract['calibration_decision'], contract['output'])
print(contract['score_types'])
print(contract['availability'])""",
        """Each evaluation fold contains one documented failure. Adjacent positives cannot support independent calibration verification.  
Retain uncalibrated scores and explicit missingness. [Calibration review](../CODEX_NOTEBOOK_06_STEP_11_REPORT.md)""",
    )


def step12():
    append(
        12,
        "Proposed threshold and episode policy",
        """policy = json.loads((evidence / 'threshold_policy.json').read_text())
assert policy['status'] == 'PENDING_HUMAN_APPROVAL' and not policy['authorized_real_actions']
print(policy['status'])
print('Candidate training quantile', policy['q'], '· strict', policy['strict_operator'])
print('Persistence and maximum gap (seconds)', policy['persistence_seconds'], policy['max_gap_seconds'])
for step in (10, 11, 12):
    log = (evidence / f'tests_{step}.txt').read_text()
    print(step, next(line for line in log.splitlines() if line.startswith('Ran ')), log.strip().splitlines()[-1])""",
        """A nominal 1% training point budget cannot guarantee an episode workload. Missing scores reset continuity.  
Stop for [mentor review](../CODEX_NOTEBOOK_06_STEP_12_REPORT.md). Training-score generation, real thresholds and Step 13 each require separate approval.""",
    )
