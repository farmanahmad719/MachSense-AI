"""Resolve sealed evidence by original relative path and exact SHA-256."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "audit/notebook_cleanup/v1"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def evidence(name, expected):
    records = json.loads((AUDIT / "evidence.json").read_bytes())
    target = records.get(name, {}).get(expected, name)
    path = ROOT / target
    if (not path.resolve().is_relative_to(ROOT) or path.resolve().is_relative_to(ROOT / "data")
            or path.resolve() != path or digest(path) != expected):
        raise ValueError(f"Historical integrity failure for {name}")
    return path


def notebook(number, step=16):
    if number == 5:
        name = "notebooks/05_anomaly_detection.ipynb"
        checks = ROOT / "reports/anomaly_detection_final/final_checksums.json"
        expected = json.loads(checks.read_bytes())["files"][name]
    else:
        name = "notebooks/06_failure_prediction.ipynb"
        base = ROOT / "reports/failure_prediction"
        checks, group = {
            12: (base / "steps_10_12/v1/manifest.json", "shared"),
            15: (ROOT / "mentor_review_v1.json", "sha256"),
            16: (base / "frozen_inference/v1/artifact_integrity_manifest.json", "sha256"),
        }[step]
        expected = json.loads(checks.read_bytes())[group][name]
    return json.loads(evidence(name, expected).read_bytes())
