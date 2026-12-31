"""Verify the historical seal through the immutable pre-extension copy."""

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from scripts.evaluation_final import e, OUT, OLD, build
from scripts import verify_evaluation as original
from scripts.validate_notebooks import validate

BOOK = original.BOOK
SNAP = OUT / "07_before.snapshot"
DOC = e.ROOT / "docs/reports/model_evaluation/steps_09_15"
SEAL = OUT / "artifact_integrity_manifest.json"


def tests():
    suite = unittest.TestSuite()
    for name in [
        "test_consolidated_evaluation",
        "test_evaluation",
        "test_evaluation_final",
        "test_notebook_format",
    ]:
        suite.addTests(unittest.defaultTestLoader.discover("tests", pattern=name + ".py"))
    buf = io.StringIO()
    result = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
    log = (
        f'"{sys.executable}" -B -m scripts.verify_evaluation_final --tests\n'
        + buf.getvalue()
        + f"failures={len(result.failures)} errors={len(result.errors)} skips={len(result.skipped)}"
    )
    print(log)
    e.require(result.wasSuccessful(), "tests")
    return log


def history():
    from scripts import evaluation_review as r

    original.BOOK = SNAP
    try:
        original.inspect()
    finally:
        original.BOOK = BOOK
    inventory = original.inventory()
    inventory[BOOK.relative_to(e.ROOT).as_posix()] = e.digest(SNAP)
    e.require(inventory == json.loads(original.MANIFEST.read_bytes())["sha256"], "original seal")
    for p, sha in json.loads((OUT / "environment_information.json").read_bytes())["books"].items():
        e.verified(Path(p), sha)
    hashes = json.loads((OLD / "artifact_verification.json").read_bytes())["verified"]

    def get(p):
        return e.load(p, hashes)

    models, ids, _ = r.setup(get, hashes)
    a, s, *_ = r.prepare(get, models, ids, hashes)
    r.references(get, a, s, models)
    print(len(hashes), "historical paths", len(inventory), "original seals")


def replay():
    with tempfile.TemporaryDirectory() as d:
        build(Path(d))
        files = sorted(Path(d).iterdir())
        for path in files:
            e.verified(OUT / path.name, e.digest(path))
        print(len(files), "identical aggregate files")
        return [p.name for p in files]


def notebook():
    doc = json.loads(BOOK.read_bytes())
    validate(doc)
    cells = doc["cells"]
    e.require(cells[:11] == json.loads(SNAP.read_bytes())["cells"][:-1], "prefix")
    e.require(len(cells) == 19, "length")
    for i, c in enumerate(cells[1:-1], 1):
        e.require(
            c["execution_count"] == i
            and c["outputs"]
            and all(o["output_type"] != "error" for o in c["outputs"]),
            i,
        )
        if i > 10:
            e.require("".join(c["source"]).startswith(f"# Step {i-2}:"), i)
    print(
        len(cells),
        "cells",
        sum("image/png" in o.get("data", {}) for c in cells for o in c.get("outputs", [])),
        "embedded figures",
    )
    images = list((OUT / "plots").glob("*.png"))
    e.require(len(images) == 10, "plots")
    for path in images:
        with Image.open(path) as im:
            e.require(im.width >= 1400, "resolution")
            im.verify()


def inventory():
    paths = [p for p in OUT.rglob("*") if p.is_file() and p != SEAL]
    paths += list(DOC.glob("*.md")) + [BOOK, original.MANIFEST]
    paths.append(e.ROOT / "docs/audits/model_evaluation/07_steps_09_15_v1.md")
    paths += [
        e.ROOT / p
        for p in (
            "scripts/evaluation_final.py",
            "scripts/evaluation_panels.py",
            "scripts/verify_evaluation_final.py",
            "tests/test_evaluation_final.py",
        )
    ]
    return {p.relative_to(e.ROOT).as_posix(): e.digest(p) for p in sorted(paths)}


if __name__ == "__main__":
    sys.addaudithook(e.guard)
    if "--tests" in sys.argv:
        tests()
    else:
        history()
        replay()
        notebook()
        hashes = inventory()
        if "--seal" in sys.argv:
            with SEAL.open("x") as stream:
                json.dump(dict(algorithm="sha256", sha256=hashes), stream, indent=2)
        e.require(hashes == json.loads(SEAL.read_bytes())["sha256"], "final seal")
        print(len(hashes), "sealed paths")
