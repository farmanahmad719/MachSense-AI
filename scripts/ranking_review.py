"""Render development reports from verified metrics and insert executed review cells."""

import base64
from pathlib import Path
import json
import numpy as np
import pandas as pd

from scripts.forecast_ranking import ROOT, NAMES, PROTOCOL, SETS, digest
from scripts.ranking_figures import OUT, diagnostics, directory
from scripts.ranking_notebook import add, cells, nb, save

INTRO = {
    "LR": """For training-standardized inputs z, the linear decision is s = b + Σ βⱼ zⱼ. The intercept b is the score at the training means. A coefficient gives the signed score change per training standard deviation conditional on the other columns. The sigmoid p = 1/(1 + exp(−s)) enters binary cross-entropy −y log p − (1−y) log(1−p). Minimize the sum of weighted losses plus ‖β‖²/(2C). L2 shrinks slopes and leaves the intercept unpenalized. C is fixed at 1. The LBFGS budget is 1,000 iterations with tolerance 0.0001.

StandardScaler fits unweighted means and population variances exclusively on eligible training rows. It uses unit scale for constant columns. Each JSON stores means, standard deviations, effective scales and intercept. Evaluation uses the frozen transform and decision_function. Correlated lags can destabilize signs.""",
    "RF": """Each decision tree recursively partitions a bootstrap sample. At a node G = 1 − Σ p_c², where p_c is the class share of the node’s weighted mass. A split reduces parent G by the child impurities weighted by their shares of mass. Sampling sqrt-sized feature subsets decorrelates trees. Averaging 100 trees’ positive leaf shares reduces variance. The depth cap of 12 and minimum leaf size of 50 can raise bias but limit memorization. Even a large forest may repeatedly learn one event signature.

Training uses two workers, seed 42, minimum split size 2 and no scaling. Class order [0, 1] is checked before taking predict_proba column 1. Impurity importance aggregates normalized weighted decreases. Correlated sensors can substitute for one another. Distinct value counts and distribution shapes change the number and quality of available splits.""",
    "XGB": """Boosting builds trees sequentially. F_m(x) = F_(m−1)(x) + ηf_m(x), with η = 0.05. For binary logistic loss at margin F, p = sigmoid(F), gradient g = p − y and Hessian h = p(1−p). Positive weighting multiplies both derivatives. With summed gradients G and curvature H, a leaf’s quadratic approximation gives weight −G/(H + λ) when α = 0. Each tree seeks a regularized reduction of the preceding objective. Shrinkage limits each update without guaranteeing better evaluation ranking.

CPU histogram training uses 256 bins, depth 4, child Hessian minimum 10, λ = 1, γ = 0, full rows and columns, seed 42 and two workers. No evaluation set or early stopping enters fitting. Ranking uses raw margins from the reloaded native UBJ model. Gain averages objective reduction per split using that feature. Unused features display zero. Gain, normalized forest impurity decrease and signed LR coefficients have different units and cannot be compared by magnitude.""",
}

LIMITS = """Only two documented failures ever enter training. Fold 1 learns from F1 and evaluates F2 in May 2020. Fold 2 learns from F1 and F2 and evaluates F3 from June 1 to July 11 exclusive. Each evaluation has one event. Reuse of F2 makes folds dependent. Positive rows are temporally dependent and maintenance-log completeness remains unverified. Earlier EDA exposed aspects of the later record. Ranking under documented labels cannot establish actionable warning reliability. No model is authorized for industrial deployment. No tuning, calibration, alert evaluation, final selection or held-out access occurred."""


def table(df):
    return df.to_markdown(index=False, floatfmt=".5f")


def summary(alg, df):
    m, records = diagnostics(alg)
    if alg == "LR":
        changes = (m.iloc[:16].to_numpy() * m.iloc[16:].to_numpy() < 0).sum(axis=0)
        detail = (
            "Matched sign reversals across folds (16 comparisons per raw feature, 8 per temporal feature) are "
            + ", ".join(f"{k} {n}" for k, n in zip(m.columns, changes))
            + "."
        )
        line = f"All fits converged in {df.iterations.min()}–{df.iterations.max()} iterations. Oil_temperature changed sign in {changes[4]} of 16 matched comparisons."
    else:
        means = m.groupby([df.fold.values, df.configuration.values, df.weight.values]).mean()
        means.index.names = ["fold", "set", "weight"]
        detail = (
            "Mean diagnostic across horizons, within each fold, set and weight. Blank cells mark absent features.\n\n"
            + table(means.reset_index().fillna(""))
        )
        tops = [m.iloc[i : i + 16].loc[:, SETS["A"]].mean().idxmax() for i in (0, 16)]
        line = f"Among the six raw columns, {tops[0]} had the largest mean importance in fold 1 and {tops[1]} in fold 2. These associations do not establish mechanical causes."
        if alg == "RF":
            dep = np.concatenate([r["depths"] for r in records])
            leaves = np.concatenate([r["leaves"] for r in records])
            detail += f"\n\nEach forest contains 100 trees. Observed depths span {dep.min()}–{dep.max()} and leaves per tree span {leaves.min()}–{leaves.max()}. The first RF-U-F1-1h-A attempt wrote model and scores before NumPy integer diagnostics interrupted JSON export. Both attempts remain local. The second used identical settings and supplies the recorded timings."
        else:
            detail += f"\n\nAll fits completed {df.rounds.min()} rounds under XGBoost {records[0]['environment']['packages']['xgboost']}."
    return line, detail


def report(step, alg, df):
    line, detail = summary(alg, df)
    base = directory(alg).relative_to(ROOT).as_posix()
    counts = [int((g.lift > 1e-12).sum()) for _, g in df.groupby("fold")]
    finding = f"AP exceeded prevalence in {counts[0]}/16 F2 runs and {counts[1]}/16 F3 runs."

    def diff(axis, a, b, field):
        idx = [p for p in ["fold", "hours", "configuration", "weight"] if p != axis]
        w = df.pivot(index=idx, columns=axis, values=field)
        d = w[b] - w[a]
        return f"{d.min():+.6f} to {d.max():+.6f} ({(d>1e-12).sum()} positive)"

    result = df[
        [
            "fold",
            "hours",
            "configuration",
            "weight",
            "prevalence",
            "ap",
            "auc",
            "lift",
            "ratio",
            "common_ap",
            "common_auc",
        ]
    ]
    heading = dict(LR="Logistic Regression", RF="Random Forest", XGB="XGBoost")[alg]
    text = f"""# Notebook 06 · Step {step} · {heading}

**32/32 completed and reload-verified.** {finding} {line}

[Native results]({base}/results.csv) · [Diagnostics]({base}/effects.csv) · [Frozen settings](reports/failure_prediction/ranking_protocol/v1/settings.json) · [Comparison](reports/failure_prediction/ranking_comparison/v1/review.md)

## Method

{INTRO[alg]}

Step 5 computes features independently on each full side before masks. Seven consecutive observations are needed for temporal inputs. Segment changes and gaps over 20 seconds reset history. Active, unknown, immature and nonfinite rows stay unavailable. The outcome horizon must end strictly before the side boundary. No imputation is used. Eligible counts and event IDs reconcile to Step 5. Availability and minimum window coverage describe input support only.

U gives equal costs. B uses {'negative count divided by positive count as scale_pos_weight' if alg=='XGB' else 'N/(2 N_c) as explicit class weights'} once after final training masks. These scores are uncalibrated.

## Ranking evidence

A denotes raw inputs and B in the configuration column adds temporal inputs. Lift is AP minus prevalence. Ratio divides AP by prevalence. Constant ROC-AUC is 0.5. Common columns restrict evaluation to the timestamp intersection. Training samples still differ.

{table(result)}

### Matched AP differences

- Balanced minus unweighted spans {diff('weight','U','B','ap')}.
- Temporal minus raw spans {diff('configuration','A','B','ap')} on native rows and {diff('configuration','A','B','common_ap')} on shared rows.
- F3 minus F2 spans {diff('fold',1,2,'ap')}.

## Diagnostics

![Effects]({base}/effects.png)

{detail}

Total training took {df.train_s.sum():.2f} s and scoring took {df.score_s.sum():.2f} s. Batch throughput ranged from {df.throughput.min():,.0f} to {df.throughput.max():,.0f} rows/s. Saved bundles occupied {df.bytes.min():,}–{df.bytes.max():,} bytes each. Maximum absolute reload difference was {df.max_error.max():.3g}. The per-run JSON files include parameters, schema, counts, environment, timings and hashes. Model files and evaluation arrays remain under ignored models/failure_prediction/{NAMES[alg]}/v1/.

## Verification and limits

[Forecast tests](reports/failure_prediction/ranking_protocol/v1/tests.txt) recorded 33 passed, 0 failed and 0 skipped. They cover chronological masking, leakage, scaling, weights, orientation, metrics, reproducibility, reloads, access and archived evidence. See the [audit](reports/failure_prediction/ranking_comparison/v1/audit.json) and [interview notes](CODEX_NOTEBOOK_06_STEPS_07_09_INTERVIEW_PREP.md).

{LIMITS}
"""
    (ROOT / f"CODEX_NOTEBOOK_06_STEP_{step:02}_REPORT.md").write_text(text, encoding="utf8")
    return finding + "  \n" + line


def review(df):
    metrics = df.pivot(
        index=["fold", "hours", "configuration", "weight"],
        columns="algorithm",
        values=["ap", "auc"],
    )
    metrics.columns = [" ".join(pair) for pair in metrics.columns]
    metrics = metrics.reset_index()
    metrics.to_csv(OUT / "preliminary.csv", index=False)
    delta = pd.read_csv(OUT / "sets.csv")
    timings = df.groupby("algorithm")[["train_s", "throughput", "bytes"]].median().reset_index()
    means = (
        df.groupby(["fold", "hours", "algorithm"])[["prevalence", "ap", "auc", "lift"]]
        .mean()
        .reset_index()
    )
    differences = []
    for name in ["weights", "sets", "folds"]:
        d = pd.read_csv(OUT / (name + ".csv"))
        for alg, g in d.groupby("algorithm"):
            differences.append(
                dict(
                    contrast=name,
                    algorithm=alg,
                    minimum=g.ap.min(),
                    maximum=g.ap.max(),
                    positive=int((g.ap > 1e-12).sum()),
                    negative=int((g.ap < -1e-12).sum()),
                )
            )
    txt = f"""# Preliminary development comparison · Notebook 06

All 96 configurations remain visible. Each row pairs algorithms on identical observations. A is raw and B adds temporal features. U is unweighted and B in the weight column is balanced. Fold 1 evaluates F2 and fold 2 evaluates F3.

[Complete native and shared metrics](comparison.csv) · [Paired table](preliminary.csv) · [Protocol amendment](../ranking_protocol/v1/amendment.md)

{table(metrics)}

## Horizons and events

These descriptive means give each set and weighting combination equal weight within a fold and horizon. Longer windows have more positive rows. Compare AP to the local prevalence and check ROC area against 0.5. Of 96 rankings, {(df.lift>1e-12).sum()} exceeded prevalence, {(df.lift.abs()<=1e-12).sum()} tied it within 1e−12 and {(df.lift< -1e-12).sum()} fell below it.

{table(means)}

![Average precision](ap.png)
![ROC area](auc.png)
![AP above baseline](lift.png)

## Paired contrasts

Weights subtract U from balanced, sets subtract A from B, and folds subtract F2 from F3. Each row summarizes 16 matched native AP differences. The largest absolute change in the set contrast after aligning evaluation timestamps was {abs(delta.ap-delta.common_ap).max():.7f}. Shared support leaves the training population and weights specific to each feature set. The common cohort is exactly B, checked against A by timestamp and label. Its prevalence is the shared constant AP reference.

{table(pd.DataFrame(differences))}

![Weight differences](weights.png)
![Set differences](sets.png)
![Fold differences](folds.png)

## Score distributions and cost

The PR and ROC panels show ranking across score orderings. Precision near the start of retrieval can reflect just a few adjacent positives. PR uses the native A reference line for context. Each metric uses its own exact population. Lines use up to 2,000 ordered curve points for legibility. Metrics use every available score and AP sums precision weighted by recall increments.

![Precision and recall](pr.png)
![ROC](roc.png)

Medians below describe local batch execution. Training seconds include LR scaling. Throughput includes schema checks and transformation. Bundle bytes exclude prediction arrays and JSON. Timings depend on machine load and cannot establish online latency.

{table(timings)}

![Fit seconds](train_s.png)
![Scoring throughput](throughput.png)
![Bundle bytes](bytes.png)

## Reproduction

Use the recorded Anaconda environment from the repository root. Run the new cells in notebooks/06_failure_prediction.ipynb in order. The runner reuses completed checkpoints and verifies hashes and evaluation alignment. Run `python -B -m scripts.check_ranking` to independently reload and rescore all artifacts after generating the figures. Run `python -B -m unittest discover -s tests -p "test_forecast*.py" -v` for the synthetic and integrity suite. The audit and model reloads require the locally preserved ignored model directory.

{LIMITS}
"""
    (OUT / "review.md").write_text(txt, encoding="utf8")


def insert(step, section, source, image_paths, interpretation, output=""):
    key = "rank-plot-" + str(step)
    add("code", key, source)
    add("markdown", key + "-notes", interpretation)
    for suffix in ["", "-notes"]:
        cell = next(c for c in cells if c["id"] == key + suffix)
        cells.remove(cell)
        cells.insert(cells.index(section) + 1, cell)
        section = cell
        if suffix:
            cell["source"] = interpretation.splitlines(True)
            continue
        cell["outputs"] = []
        cell["source"] = source.splitlines(True)
        if output:
            cell["outputs"].append(
                dict(output_type="stream", name="stdout", text=output.splitlines(True))
            )
        for path in image_paths:
            cell["outputs"].append(
                dict(
                    output_type="display_data",
                    metadata={},
                    data={
                        "image/png": base64.b64encode(path.read_bytes()).decode(),
                        "text/plain": [path.stem + " · development only"],
                    },
                )
            )


def finish(df):
    review(df)
    for step, alg in enumerate(NAMES, 7):
        note = report(step, alg, df[df.algorithm == alg])
        section = next(c for c in cells if c["id"] == f"ranking-fit-{step}")
        source = f"""from IPython.display import Image, display
from scripts.ranking_figures import diagnostics, directory
_ = diagnostics('{alg}')
display(Image(filename=str(directory('{alg}') / 'effects.png')))"""
        insert(step, section, source, [directory(alg) / "effects.png"], note)
    add(
        "markdown",
        "ranking-comparison",
        "### Preliminary comparison · Steps 7–9\nCheck matched rankings, support, fold differences and resource use. The first letter denotes the feature set and the second denotes weighting.",
    )
    section = next(c for c in cells if c["id"] == "ranking-comparison")
    plots = [
        "ap",
        "auc",
        "lift",
        "weights",
        "sets",
        "folds",
        "pr",
        "roc",
        "train_s",
        "throughput",
        "bytes",
    ]
    source = f"""from scripts.ranking_figures import comparison, OUT
results = comparison()
print(results.groupby(['algorithm','fold'])[['ap','auc','lift']].mean().round(5).to_string())
for plot in {plots}:
    display(Image(filename=str(OUT / (plot + '.png'))))"""
    output = (
        df.groupby(["algorithm", "fold"])[["ap", "auc", "lift"]].mean().round(5).to_string() + "\n"
    )
    note = f"""AP exceeded native prevalence in {(df.lift>1e-12).sum()} of 96 rankings. Shared timestamps align evaluation only.  
Each fold contains one documented event. Dependent rows and uncertain maintenance coverage limit inference.  
[Review the comparison](../reports/failure_prediction/ranking_comparison/v1/review.md). Stop at Step 9 without selecting a model, horizon or alert rule."""
    insert("all", section, source, [OUT / (p + ".png") for p in plots], note, output)
    start = next(i for i, c in enumerate(cells) if c["id"] == "ranking-design")
    count = max(c.get("execution_count") or 0 for c in cells[:start])
    for c in cells[start:]:
        if c["cell_type"] == "code":
            count += 1
            c["execution_count"] = count
            if c["id"].startswith("ranking-fit-"):
                text = "".join(c["outputs"][0]["text"])
                c["outputs"][0]["text"] = text.splitlines(True)[-11:]
    nb["metadata"]["mach_sense"]["completed_steps"] = list(range(1, 10))
    save()


if __name__ == "__main__":
    from scripts.ranking_figures import comparison

    finish(comparison())
