"""Offline evidence gate. Only named published aggregates can be parsed."""

from pathlib import Path
import hashlib
import json
import sys
import subprocess

import pandas as pd

from scripts.notebook_history import ROOT, digest, evidence
from scripts.notebook06_archive import migration, historical_path
from scripts.verify_notebook_cleanup import verify_cells
from scripts.validate_notebooks import main as validate

R = Path("reports")
A = R / "model_comparison"
H = R / "heldout_evaluation"
F = R / "failure_prediction"
S, K, O, D, I, V, T = [
    F / name / "v1"
    for name in (
        "steps_04_06",
        "ranking_comparison",
        "operational_evaluation",
        "formal_comparison",
        "frozen_inference",
        "independent_evaluation",
        "steps_10_12",
    )
]
OUT = R / "model_evaluation/steps_01_08/v1"
PUBLIC = {
    "aligned_validation_test_comparison.csv",
    "common_population_summary.csv",
    "authorization_record.json",
    "final_checksums.json",
    "artifact_integrity_manifest.json",
    "phase5_manifest.json",
}
FILES = {
    A: "model_registry.json model_selection_decision.json population_comparison.csv "
    "point_level_comparison.csv operational_comparison.csv persistence_comparison.csv episode_reliability.csv",
    S: "fold_specification.json fold_summary.csv feature_availability.csv naive_baseline_comparison.csv",
    K: "comparison.csv",
    D: "decision_matrix.csv common_matrix.csv paired_comparisons.csv",
    O: "approval.json threshold_registry.json threshold_summary.csv point_metrics.csv operational_metrics.csv "
    "common_support_metrics.csv event_detection.csv warning_coverage.csv exposure_summary.csv "
    "sustained_warning.csv episode_evaluation.csv",
    I: "model_registry.json feature_contract.json alert_policy.json output_schema.json",
    H: "authorization_record.json aligned_validation_test_comparison.csv common_population_summary.csv",
    T: "output_contract.json threshold_policy.json",
    V: "readiness_assessment.json",
}
ALLOWED = {d / f for d, names in FILES.items() for f in names.split()}


def require(ok, reason):
    if not ok:
        raise ValueError(str(reason))


def allowed(path):
    p = Path(path)
    require(p in ALLOWED and (ROOT / p).resolve() == ROOT / p, f"Unauthorized evidence {p}")
    return p


def guard(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes, Path)):
        return
    import os

    p = Path(os.path.abspath(os.fsdecode(args[0])))
    if not p.is_relative_to(ROOT):
        return
    k = p.relative_to(ROOT)
    if (
        k.is_relative_to("data")
        or (k.is_relative_to(H) and k not in {H / f for f in PUBLIC})
        or k.suffix in {".npz", ".npy", ".parquet"}
    ):
        raise PermissionError(k)


def verified(path, expected):
    require(digest(path) == expected, f"Digest mismatch {path}")
    return expected


def load(path, hashes):
    p = allowed(path)
    verified(ROOT / p, hashes[p.as_posix()])
    if p.suffix == ".json":
        return json.loads((ROOT / p).read_bytes())
    return pd.read_csv(ROOT / p, float_precision="round_trip")


def audit():
    validate()
    verify_cells()
    hashes, excluded, records = {}, [], {}
    old = migration()["snapshots"]

    def read(p):
        records[p.as_posix()] = digest(ROOT / p)
        return json.loads((ROOT / p).read_bytes())

    def check(items):
        for name, expected in items.items():
            p = Path(name)
            if (
                (p.is_relative_to(H) and p not in {H / f for f in PUBLIC})
                or p.suffix in (".parquet", ".npz", ".npy")
                or p.is_relative_to("data")
            ):
                excluded.append(name)
                continue
            if old.get(name, {}).get("sha256") == expected:
                path = historical_path(name, expected)
            else:
                path = evidence(name, expected)
            hashes[path.relative_to(ROOT).as_posix()] = verified(path, expected)

    check(migration()["prior_records"])
    check({k: v["sha256"] for k, v in old.items()})
    for name in migration()["prior_records"]:
        if name.endswith(".json"):
            doc = read(Path(name))
            check(
                doc.get(
                    "source_and_manifest_sha256",
                    doc.get("outputs_except_self", doc.get("sha256", doc)),
                )
            )
    for folder in [A, R / "isolation_forest", R / "pca", S, O, D, I, V]:
        doc = read(folder / "artifact_integrity_manifest.json")
        check(doc.get("sha256", doc))
    check(read(A / "historical_integrity_manifest.json"))
    check(read(K / "audit.json")["sha256"])
    check(read(Path("mentor_review_v1.json"))["sha256"])
    check(read(T / "artifact_hashes.json"))
    review = read(T / "manifest.json")
    for key in ["10", "11", "12", "shared"]:
        check(review[key])
    from scripts.notebook_history import notebook

    prefix = json.dumps(notebook(6, 12)["cells"][:-9], sort_keys=True).encode()
    require(
        hashlib.sha256(prefix).hexdigest() == review["through_step_9_cells_sha256"],
        "ranking prefix",
    )
    for step in (12, 15):
        cells = notebook(6, step)["cells"]
        require(cells == notebook(6)["cells"][: len(cells)], step)
    for folder in [H, R / "anomaly_detection_final"]:
        seals = read(folder / "final_checksums.json")
        verified(ROOT / folder / "artifact_integrity_manifest.json", seals["manifest"])
        for p in (ROOT / folder).glob("*manifest.json"):
            check({(folder / k).as_posix(): v for k, v in read(p.relative_to(ROOT)).items()})
        if folder == H:
            docs = seals["documents"]
            book = "notebooks/05_anomaly_detection.ipynb"
            blob = subprocess.check_output(
                ["git", "show", "ea12006dc813bc1a4554bc967d95cedbb214b440:" + book], cwd=ROOT
            )
            require(
                hashlib.sha256(blob).hexdigest() == docs.pop(book)
                and json.loads(blob)["cells"] == notebook(5)["cells"][:407],
                "Step 15",
            )
            check(docs)
        else:
            check(seals["files"])
    protocol = read(A / "heldout_test_protocol.json")
    check(protocol["sources"])
    for i, h in protocol["helper_hashes"].items():
        src = "".join(notebook(5)["cells"][int(i)]["source"])
        require(hashlib.sha256(src.encode()).hexdigest() == h, i)
    for f in ALLOWED:
        require(f.as_posix() in hashes, f"Missing prior digest {f}")
    return dict(
        verified=hashes,
        manifests=records,
        excluded=sorted(set(excluded)),
        scope="File-byte checks only. No array, dataset or held-out trace reads.",
        helper_count=len(protocol["helper_hashes"]),
    )


if __name__ == "__main__":
    sys.addaudithook(guard)
    result = audit()
    print(len(result["verified"]), len(result["excluded"]))
