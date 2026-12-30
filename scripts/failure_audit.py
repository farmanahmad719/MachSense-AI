"""Assembly and archive-aware verification of Step 16, without historical execution."""

import sys, json, hashlib, base64, subprocess
import pandas as pd
import nbformat
from scripts.inference_package import (
    OUT,
    ROOT,
    ARCH,
    BOOK,
    STATUS,
    historical,
    read,
    write,
    gate,
    rel,
    digest,
    OP,
    IND,
    PRIOR,
)
from scripts.independent_review import verify_protocol
from src.failure_inference import registry
from scripts.review_sections import verify_seal
from scripts.operational_freeze import FORM
from scripts.operational_freeze import require

STEPS = [
    (
        "Feasibility",
        "Audit recorded events and leakage",
        "feasibility",
        "Three development events",
        "Log completeness unknown",
    ),
    (
        "Target verification",
        "Check horizon maturity and active exclusions",
        "target_verification",
        "Strict boundary censoring",
        "Sensor endpoint proxy",
    ),
    (
        "Class imbalance",
        "Specify cost comparisons",
        "class_imbalance",
        "Compare one weighting correction with unweighted fitting",
        "Positive rows cluster",
    ),
    (
        "Temporal validation",
        "Define expanding histories",
        "steps_04_06",
        "May F2 and June to July F3",
        "F2 reused",
    ),
    (
        "Feature eligibility",
        "Specify ordered causal inputs",
        "steps_04_06",
        "6 raw or 12 including histories",
        "Seven observations for B",
    ),
    (
        "Analytical baselines",
        "Establish reference denominators",
        "steps_04_06",
        "Constant AP equals local prevalence",
        "Silence misses covered events",
    ),
    (
        "Logistic Regression",
        "Fit historical linear references",
        "logistic_regression",
        "32 converged models with training scalers",
        "52 of 144 sign flips",
    ),
    (
        "Random Forest",
        "Assess nonlinear rankings",
        "random_forest",
        "32 models, 12 near-constant F2 outputs",
        "Late F3 concentration",
    ),
    (
        "XGBoost",
        "Assess boosted margins",
        "xgboost",
        "32 models, 150 rounds each",
        "Uncalibrated margins",
    ),
    (
        "Optimization feasibility",
        "Review stability without search",
        "steps_10_12",
        "All 24-hour AP below prevalence",
        "No independent nested validation",
    ),
    (
        "Calibration feasibility",
        "Define score meaning",
        "steps_10_12",
        "Calibration deferred",
        "Insufficient event diversity",
    ),
    (
        "Threshold policy",
        "Declare training-only rule",
        "steps_10_12",
        "Linear 99th percentile, strict exceedance",
        "No industrial workload limit",
    ),
    (
        "Operational evaluation",
        "Evaluate frozen development decisions",
        "operational_evaluation",
        "F2 0/48 and F3 31/48 detected",
        "Seven isolated-only detections",
    ),
    (
        "Formal comparison",
        "Compare matched cases and frontiers",
        "formal_comparison",
        "12 AP gains without detection",
        "No production selection",
    ),
    (
        "Independent feasibility",
        "Specify independent evidence needs",
        "independent_evaluation",
        "No isolated validation available",
        "Separate authorization and data required",
    ),
    (
        "Inference audit",
        "Verify loading, synthetic parity and saved windows",
        "frozen_inference",
        "96 verified configurations, 203 matched episodes reproduced",
        "Full-fold continuity unavailable",
    ),
]
DOCS = [
    "CODEX_NOTEBOOK_06_STEP_16_REPORT.md",
    "CODEX_NOTEBOOK_06_COMPLETE_REPORT.md",
    "CODEX_NOTEBOOK_06_FINAL_INTERVIEW_PREP.md",
]


def assemble():
    evidence = [
        "artifact_integrity_manifest.json",
        "manifest.json",
        "manifest.json",
        "fold_specification.json",
        "feature_specification.json",
        "naive_baseline_comparison.csv",
        "results.csv",
        "results.csv",
        "results.csv",
        "scores.csv",
        "output_contract.json",
        "threshold_policy.json",
        "operational_metrics.csv",
        "decision_matrix.csv",
        "prospective_evaluation_protocol.json",
        "deterministic_replay.json",
    ]
    rows = []
    for j, (purpose, action, folder, result, limit) in enumerate(STEPS, 1):
        name = (
            f"CODEX_NOTEBOOK_06_STEP_{j:02}_REPORT"
            + ("_CLARIFIED" if j in [13, 14] else "")
            + ".md"
        )
        path = OUT.parents[1] / folder / "v1" / evidence[j - 1]
        rows.append(
            dict(
                step=j,
                purpose=purpose,
                implementation=action,
                status="complete",
                deliverable=name,
                verification=rel(path),
                sha256=digest(path),
                finding=result,
                limitation=limit,
            )
        )
    write(
        OUT / "final_audit.json",
        dict(
            steps=rows,
            readiness=STATUS,
            selection=None,
            operational_status=["NOT_INDEPENDENTLY_VALIDATED", "NOT_APPROVED_FOR_PRODUCTION"],
            engineering_status="FAILURE_PREDICTION_RESEARCH_PHASE_COMPLETE",
            scope="Offline verification with partial historical replay only",
        ),
    )


def verify():
    copies = historical()
    require(copies == read(OUT / "preflight.json")["reading_copies"], "copies")
    _, records = gate()
    for folder in [OP, FORM, IND]:
        verify_seal(folder)
    verify_protocol()
    rows = registry()
    require(set(rows) == set(records), "registry")
    require(digest(ARCH) == read(OUT / "preflight.json")["snapshot_sha256"], "archive")
    for name, h in read(OP / "score_replay_verification.json")["traces"].items():
        require(digest(ROOT / name) == h, name)
    from scripts.notebook_history import notebook
    doc = notebook(6)
    old = read(ARCH)["cells"]
    require(doc["cells"][: len(old)] == old, "prior cells")
    require(len(set(c["id"] for c in doc["cells"])) == len(doc["cells"]), "IDs")
    nbformat.validate(nbformat.from_dict(doc))
    require(doc["metadata"]["mach_sense"]["completed_steps"] == list(range(1, 17)), "completion")
    new = [c for c in doc["cells"][len(old) :] if c["cell_type"] == "code"]
    require(len(new) == 16, "sections")
    images = {digest(p) for p in (OUT / "plots").glob("*.png")}
    for c in new:
        compile("".join(c["source"]), c["id"], "exec")
        require(c["outputs"] and c["execution_count"], "outputs")
        for o in c["outputs"]:
            require(o["output_type"] != "error", "execution")
            if "image/png" in o.get("data", {}):
                require(
                    hashlib.sha256(base64.b64decode(o["data"]["image/png"])).hexdigest() in images,
                    "plot",
                )
    for item in read(OUT / "final_audit.json")["steps"]:
        require(
            digest(ROOT / item["verification"]) == item["sha256"]
            and (ROOT / item["deliverable"]).is_file(),
            "step report",
        )
    for filename in [
        "synthetic_score_parity",
        "serialization_verification",
        "streaming_parity",
        "computational_metrics",
        "window_replay",
    ]:
        d = pd.read_csv(OUT / (filename + ".csv"))
        require(len(d) == 96 and set(d.id) == set(rows), filename)
    test = pd.read_csv(OUT / "robustness_test_results.csv")
    require(len(test) == 109 and test.status.eq("passed").all(), "tests")
    require(len(images) == 8, "figure count")
    serial = pd.read_csv(OUT / "serialization_verification.csv")
    require(
        serial.verified.all() and serial.loaded.all() and serial.scaler.sum() == 32, "serialization"
    )
    state = pd.read_csv(OUT / "streaming_parity.csv")
    require(state.filter(regex="(_equal|_exact)$").all().all(), "parity flags")
    meta = read(OUT / "synthetic_replay.json")
    require(set(meta) == set(rows), "synthetic replay")
    require(
        read(OUT / "preflight.json")["thresholds_sha256"]
        == rows[next(iter(rows))]["threshold_registry_sha256"],
        "registry digest",
    )
    import re

    for report in [ROOT / name for name in DOCS] + [OUT / "review.md"]:
        for link in re.findall(r"\]\(([^)]+)\)", report.read_text(encoding="utf8")):
            if (
                link
                == "reports/failure_prediction/frozen_inference/v1/artifact_integrity_manifest.json"
                and not (OUT / "artifact_integrity_manifest.json").exists()
            ):
                continue
            require((report.parent / link).is_file(), link)
    require(
        all(
            set(r) == set(read(OUT / "output_schema.json")["required"])
            for r in read(OUT / "output_examples.json")
        ),
        "schema",
    )
    require(
        pd.read_csv(OUT / "window_replay.csv").filter(like="_exact").all().all(), "saved windows"
    )
    require(
        read(OUT / "deterministic_replay.json")["synthetic"]["decisions_mismatched"] == 0, "parity"
    )
    subprocess.run(["git", "diff", "--check"], check=True, cwd=ROOT)
    if (OUT / "artifact_integrity_manifest.json").exists():
        verify_seal(OUT)
    print(
        "Verified",
        len(old),
        "preserved cells,",
        len(new),
        "new executions,",
        len(images),
        "figures,",
        len(rows),
        "models",
    )


def seal():
    verify()
    paths = (
        [p for p in OUT.rglob("*") if p.is_file()]
        + [ROOT / name for name in DOCS]
        + [BOOK, ARCH, ROOT / "src/failure_inference.py", ROOT / "tests/test_failure_inference.py"]
    )
    paths += list((ROOT / "scripts").glob("inference_*.py")) + [
        ROOT / "scripts/failure_audit.py",
        ROOT / "scripts/step16_sections.py",
    ]
    write(
        OUT / "artifact_integrity_manifest.json",
        dict(
            step=16,
            sha256={rel(p): digest(p) for p in sorted(paths)},
            git_before_seal=subprocess.check_output(
                ["git", "--no-optional-locks", "status", "-sb"], cwd=ROOT, text=True
            ).splitlines(),
        ),
    )
    verify_seal(OUT)


if __name__ == "__main__":
    {"assemble": assemble, "verify": verify, "seal": seal}[sys.argv[1]]()
