"""Check the published Notebook 07 bundle without replaying a notebook."""
import json
import re
import sys
from pathlib import Path

from scripts import evaluation_evidence as gate
from scripts.validate_notebooks import validate
from src.consolidated_evaluation import registry
import pandas as pd

ROOT = gate.ROOT
OUT = ROOT / gate.OUT
DOCS = ROOT / "docs/reports/model_evaluation/steps_01_08"
BOOK = ROOT / "notebooks/07_model_evaluation.ipynb"
MANIFEST = OUT / "artifact_integrity_manifest.json"


def inventory():
    files = [p for p in OUT.rglob("*") if p.is_file() and p != MANIFEST]
    files += list(DOCS.glob("*.md")) + [BOOK]
    files += [ROOT / p for p in (
        "src/consolidated_evaluation.py", "scripts/evaluation_evidence.py",
        "scripts/evaluation_review.py", "scripts/evaluation_plots.py",
        "scripts/verify_evaluation.py", "tests/test_consolidated_evaluation.py")]
    return {p.relative_to(ROOT).as_posix(): gate.digest(p) for p in sorted(files)}


def inspect():
    historical = gate.audit()
    gate.require(historical == json.loads((OUT / "artifact_verification.json").read_bytes()),
                 "Historical inventory mismatch")
    records = pd.read_csv(OUT / "evidence_registry.csv")
    registry(records)
    gate.require(len(records) == 237, "registry length")
    for r in records.itertuples():
        path = gate.allowed(r.source)
        gate.require(historical["verified"][path.as_posix()] == r.sha256, r.evidence_id)
    for name, expected in json.loads((OUT / "table_digests.json").read_bytes()).items():
        gate.require(Path(name).name == name and name.endswith(".csv"), name)
        gate.verified(OUT / name, expected)
    doc = json.loads(BOOK.read_bytes())
    validate(doc)
    code = doc["cells"][1:-1]
    gate.require([c["execution_count"] for c in code] == list(range(1,11)), "execution counts")
    gate.require(all(c["outputs"] and all(o["output_type"] != "error" for o in c["outputs"])
                     for c in code), "execution")
    links = 0
    for path in DOCS.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf8")):
            p = (path.parent / target).resolve()
            gate.require(p.is_relative_to(ROOT) and p.exists(), target)
            links += 1
    gate.require(len(list(DOCS.glob("*.md"))) == 9 and links > 0, "documentation")
    print(len(records), "evidence records,", links, "local links")


if __name__ == "__main__":
    sys.addaudithook(gate.guard)
    inspect()
    hashes = inventory()
    if sys.argv[1:] == ["--seal"]:
        with MANIFEST.open("x", encoding="utf8") as f:
            json.dump(dict(algorithm="sha256", sha256=hashes), f, indent=2)
    gate.require(json.loads(MANIFEST.read_bytes())["sha256"] == hashes, "Output digest mismatch")
    print(len(hashes), "sealed paths verified")
