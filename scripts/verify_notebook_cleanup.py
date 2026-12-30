"""Offline byte and cell checks. Never import experimental modules."""
import ast
import csv
import json
import subprocess

from scripts.notebook06_archive import historical_path, migration, verify
from scripts.notebook_history import AUDIT, ROOT, digest, evidence, notebook
from scripts.validate_notebooks import main as validate, record

REPORTS = ROOT / "reports"
FAILURE = REPORTS / "failure_prediction"
NB5 = "notebooks/05_anomaly_detection.ipynb"


def read(path):
    return json.loads(path.read_bytes())


def require(condition, label):
    if not condition:
        raise ValueError(label)


def check(records):
    for name, expected in records.items():
        if migration()["snapshots"].get(name, {}).get("sha256") == expected:
            path = historical_path(name, expected)
        else:
            path = evidence(name, expected)
        require(digest(path) == expected, name)


versions = read(AUDIT / "evidence.json")


def verify_cells():
    for name, item in read(AUDIT / "original.json").items():
        archive = ROOT / item["archive"]
        require(digest(archive) == item["sha256"], name)
        require(archive.with_suffix(".ipynb.sha256").read_text().split() ==
                [item["sha256"], archive.name], "sidecar")
        old = read(archive)["cells"]
        new = read(ROOT / name)["cells"][1:-1]
        codes = [(i, c) for i, c in enumerate(old) if c["cell_type"] == "code"]
        require([record(i, c) for i, c in codes] == item["code"], "original records")
        with (AUDIT / (archive.stem + ".csv")).open(newline="") as stream:
            mapping = list(csv.DictReader(stream))
        require(len(mapping) == len(old), "mapping length")
        for j, (index, source) in enumerate(codes, 1):
            row = mapping[index]
            require(list(row.values()) == [str(index), source.get("id", ""), str(j), new[j - 1]["id"]],
                    "cell mapping")
        for (i, before), after in zip(codes, new, strict=True):
            if name == NB5 and i == 6:
                require("id" not in before, "missing ID history")
                before["id"] = after["id"]
            if name == NB5 and i in (226, 258, 292):
                src = "".join(after["source"])
                if i != 226:
                    require(item["archive"] in src and item["sha256"] in src, "helper snapshot")
                    start = src.index("    import hashlib\n    snapshot =")
                    end = src.index("    book =" if i == 258 else "    cells =", start)
                    src = (src[:start] + src[end:]).replace("json.loads(snapshot)",
                        'json.loads((PROJECT_ROOT/"notebooks/05_anomaly_detection.ipynb").read_bytes())')
                require(ast.dump(ast.parse(src)) == ast.dump(ast.parse("".join(before["source"]))),
                        f"Implementation changed at {i}")
                before["source"] = after["source"]
            require(before == after, f"Cell mismatch at {name} {i}")
    for key, entries in versions.items():
        for expected in entries:
            evidence(key, expected)


def historical_checks():
    import hashlib
    print("Consolidation checks", sum(verify().values()))
    for key, expected in read(FAILURE / "consolidation/v2/verification.json")["migration_files_sha256"].items():
        evidence(key, expected)
    for path in FAILURE.glob("*/v1/*manifest.json"):
        doc = read(path)
        if "shared" in doc:
            for key in ["10", "11", "12", "shared"]:
                check(doc[key])
            prefix = json.dumps(notebook(6, 12)["cells"][:-9], sort_keys=True).encode()
            require(hashlib.sha256(prefix).hexdigest() == doc["through_step_9_cells_sha256"], "Step 9")
        elif "files" in doc:
            check({(path.parent / k).relative_to(ROOT).as_posix(): v for k, v in doc["files"].items()})
        else:
            check(doc.get("sha256") or doc["outputs_except_self"])
    check(read(ROOT / "mentor_review_v1.json")["sha256"])
    check(read(FAILURE / "steps_10_12/v1/artifact_hashes.json"))
    check(read(FAILURE / "ranking_comparison/v1/audit.json")["sha256"])
    for prior, later in [(12, 15), (15, 16)]:
        cells = notebook(6, prior)["cells"]
        require(cells == notebook(6, later)["cells"][:len(cells)], "Failure prefix")
    for folder in ["isolation_forest", "pca", "model_comparison"]:
        check(read(REPORTS / folder / "artifact_integrity_manifest.json"))
    check(read(REPORTS / "model_comparison/historical_integrity_manifest.json"))
    protocol = read(REPORTS / "model_comparison/heldout_test_protocol.json")
    check(protocol["sources"])
    cells = notebook(5)["cells"]
    for revision in ["deb9065677d88db754e62f438fe1d59484034e72",
                     "0ba27987d794e47427336f61821c5281b8e09357"]:
        prefix = json.loads(subprocess.check_output(
            ["git", "show", revision + ":" + NB5], cwd=ROOT))["cells"]
        require(prefix == cells[:len(prefix)], revision)
    for index, expected in protocol["helper_hashes"].items():
        src = "".join(cells[int(index)]["source"])
        require(hashlib.sha256(src.encode()).hexdigest() == expected, index)
    for folder in ["heldout_evaluation", "anomaly_detection_final"]:
        base = REPORTS / folder
        for path in base.glob("*manifest.json"):
            check({(base / k).relative_to(ROOT).as_posix(): v for k, v in read(path).items()})
        doc = read(base / "final_checksums.json")
        require(digest(base / "artifact_integrity_manifest.json") == doc["manifest"], folder)
        if "documents" in doc:
            require(digest(base / "phase_checkpoints.csv") == doc["checkpoints"], "checkpoints")
            expected = doc["documents"].pop(NB5)
            blob = subprocess.check_output(["git", "show",
                "ea12006dc813bc1a4554bc967d95cedbb214b440:" + NB5], cwd=ROOT)
            require(hashlib.sha256(blob).hexdigest() == expected, "Step 15 digest")
            require(json.loads(blob)["cells"] == cells[:407], "Step 15 prefix")
            check(doc["documents"])
        else:
            check(doc["files"])


if __name__ == "__main__":
    validate()
    verify_cells()
    historical_checks()
    print("Historical checks and protected cell comparisons passed")
