"""Append executed evidence views without rerunning any historical cell."""

import json
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from scripts.operational_freeze import BOOK, OP, FORM, IND, rel, digest, ROOT, read, write, require


def append(step, sections):
    doc = read(BOOK)
    completed = doc["metadata"]["mach_sense"]["completed_steps"]
    require(completed == list(range(1, step)), "step order")
    cells = doc["cells"]
    count = max(c.get("execution_count") or 0 for c in cells) + 1
    shell = InteractiveShell.instance()
    folder = OP.parents[1] / "frozen_inference/v1"
    setup = f"""from pathlib import Path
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
    for j, (title, objective, code, note) in enumerate(sections, 1):
        key = f"mach-review-{step}-{j}"
        heading = ("## " if j == 1 else "### ") + f"{step}.{j} · {title}\n{objective}"
        if j == 1:
            code = setup + code
        with capture_output() as cap:
            result = shell.run_cell(code)
        result.raise_error()
        require(not cap.stderr and (cap.stdout or cap.outputs), cap.stderr or key)
        out = []
        if cap.stdout:
            out.append(dict(output_type="stream", name="stdout", text=cap.stdout.splitlines(True)))
        out.extend(
            dict(output_type="display_data", metadata=o.metadata, data=o.data) for o in cap.outputs
        )
        cells.extend(
            [
                dict(
                    id=key + "-intro",
                    cell_type="markdown",
                    metadata={},
                    source=heading.splitlines(True),
                ),
                dict(
                    id=key,
                    cell_type="code",
                    metadata={},
                    source=code.splitlines(True),
                    execution_count=count,
                    outputs=out,
                ),
                dict(
                    id=key + "-note",
                    cell_type="markdown",
                    metadata={},
                    source=note.splitlines(True),
                ),
            ]
        )
        count += 1
    completed.append(step)
    require(len({c["id"] for c in cells}) == len(cells), "ids")
    nbformat.validate(nbformat.from_dict(doc))
    BOOK.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf8")


sections = [
    (
        "Frozen inference · integrity",
        "Check the historical snapshot and frozen authority digests.",
        """import hashlib
preflight = record('preflight')
assert hashlib.sha256((root/preflight['snapshot']).read_bytes()).hexdigest() == preflight['snapshot_sha256']
print(preflight['thresholds_sha256'], preflight['prospective_sha256'], sep='\\n')""",
        "The original 261 cells are archived. Model IDs encode folds, so F2 in an ID evaluates failure event F3.",
    ),
    (
        "Model registry",
        "Check family and event counts.",
        """models = pd.DataFrame(record('model_registry').values())
print(pd.crosstab(models.family, models.evaluated_event).to_string())""",
        "The registry contains every original configuration. No candidate was selected.",
    ),
    (
        "Serialization",
        "Verify the original local artifact references.",
        """loads = table('serialization_verification')
print(loads.groupby('family')[['loaded','scaler','verified']].sum().to_string())
figure('architecture')""",
        "The reference package avoids copying model binaries. Integrity hashes rely on a trusted source.",
    ),
    (
        "Input contract",
        "Inspect the processed sensor order.",
        """schema = record('input_schema')
print(schema['ordered_fields'])
print(schema['timestamp'])""",
        "Only six current measurements follow stream metadata. Raw ingestion and unit conversion remain unverified.",
    ),
    (
        "Causal histories",
        "Check the observation-based warm-up.",
        """print(record('feature_contract')['ordered_sets']['B'])
figure('feature_flow')
figure('warmup')""",
        "Set B requires seven consecutive observations. Invalid TP2 or motor current affects dependent histories.",
    ),
    (
        "Scoring interface",
        "Exercise the local loader on a synthetic sequence.",
        """import sys
if str(root) not in sys.path:
    sys.path.insert(0, str(root))
from src.failure_inference import load_model, StreamState
from scripts.inference_exercise import fixture
demo = load_model('LR-U-F1-1h-B')
sample = demo.score_batch(fixture().iloc[:9])
print(pd.DataFrame(sample)[['timestamp','data_available','score','unavailability_reason']].tail(4).to_string(index=False))""",
        "Only synthetic values enter the model. The signed margin is an uncalibrated ranking score.",
    ),
    (
        "Strict decisions",
        "Check equality and missing values.",
        """from src.failure_inference import decision
cut = sample[-1]['threshold']
print('Equality, zero, missing', [decision(v,cut) for v in [cut,0,None]])""",
        "Equality excludes the observation from exceedance. Missing input produces no decision.",
    ),
    (
        "Stateful alerts",
        "Inspect persistence on a constructed timeline.",
        """figure('persistence')""",
        "Activation starts at the first observed qualifying point. Missing input breaks continuity.",
    ),
    (
        "Output contract",
        "Inspect an abstention and an available score.",
        """print(json.dumps([sample[0],sample[7]],indent=1))""",
        "Availability and alert state are separate fields. The output carries no maintenance instruction.",
    ),
    (
        "Batch and stream equivalence",
        "Inspect maximum absolute differences.",
        """parity = table('synthetic_score_parity').merge(loads[['id','family']],on='id')
print(parity.groupby('family')[['max_single_error','max_chunk_error','max_repeat_error']].max().to_string())
figure('parity')""",
        "All 96 fixtures agreed on discrete states. Floating-point scores were numerically equivalent within the declared tolerance.",
    ),
    (
        "Replay evidence",
        "Separate synthetic repeatability and saved native windows.",
        """check = record('deterministic_replay')
print(check['synthetic']['exact_repeat_batches'], 'of 288 warm repeats numerically identical')
print(check['historical']['exact_checks'])
print('Full-fold replay',check['historical']['complete_fold_replay'])""",
        "All 203 matched episode spans were reproduced from native windows. Complete out-of-window continuity and shared streams are unavailable.",
    ),
    (
        "Robustness",
        "Read the actual test outcomes.",
        """print(table('robustness_test_results').status.value_counts().to_string())""",
        "Tests exercise contracts, integrity, resets and historical behavior. They provide no independent reliability estimate.",
    ),
    (
        "Synthetic cost",
        "Compare local median timings in milliseconds.",
        """timing = table('computational_metrics')
print(timing.groupby('family')[['load_ms','first_batch_ms','warm_batch_ms','warm_single_ms','rows_per_s']].median().round(3).to_string())
figure('latency')""",
        "Batch throughput includes warm-up rows. These observations provide no industrial latency guarantee.",
    ),
    (
        "Package size",
        "Inspect the artifact and state footprints.",
        """figure('sizes')""",
        "Size includes the original fitted scaler where applicable. Serialized state bytes only approximate state memory.",
    ),
    (
        "Engineering audit",
        "Review the final evidence limits.",
        """audit = record('final_audit')
print(len(audit['steps']), 'steps')
print(audit['readiness'], *audit['operational_status'], sep='\\n')
figure('readiness')""",
        "All configurations missed event F2 and 31 of 48 detected F3. Neither warning reliability nor production readiness follows.",
    ),
    (
        "Final evidence",
        "Locate the completed research record.",
        """print(audit['engineering_status'])
print('Selected model', audit['selection'])""",
        "Stop at Notebook 06 Step 16. See the [engineering report](../CODEX_NOTEBOOK_06_STEP_16_REPORT.md) and [complete review](../CODEX_NOTEBOOK_06_COMPLETE_REPORT.md).",
    ),
]
if __name__ == "__main__":
    append(16, sections)
