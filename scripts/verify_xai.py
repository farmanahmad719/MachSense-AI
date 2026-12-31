"""Read-only default. Reproduction in a separate clean workspace only."""

import base64
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from PIL import Image
from scripts.validate_notebooks import validate
from scripts.xai_review import checkpoint, inputs, now
from scripts.xai_samples import (
    LOCAL,
    OUT,
    SOURCES,
    books,
    declare,
    digest,
    guard,
    prepare,
    save,
)
from pathlib import Path
from src.explainability import ROOT, registry


BOOK = ROOT / "notebooks/08_explainable_ai.ipynb"
DOC = ROOT / "docs/reports/explainable_ai"
AUDIT = ROOT / "docs/audits/explainable_ai/08_v1.md"
SEAL = OUT / "artifact_integrity_manifest.json"


def prior():
    subprocess.run(
        [sys.executable, "-B", "-m", "scripts.verify_evaluation_final"], check=True, cwd=ROOT
    )


def verify_cases():
    assert books() == json.loads((OUT / "environment_information.json").read_bytes())["books"]
    data = json.loads((OUT / "access_register.json").read_bytes())["inputs"]
    for source in SOURCES:
        with source.open("rb") as stream:
            assert (
                hashlib.file_digest(stream, "sha256").hexdigest()
                == data[str(source.relative_to(ROOT))]
            )
    for k, r in registry().items():
        x, meta, bg = inputs(k)
        assert list(x) == r["features"] and len(meta) <= 21
        assert meta.timestamp.is_unique and meta.input_hash.notna().all()
    for phase in json.loads((OUT / "phase_checkpoints.json").read_bytes()).values():
        for path, h in phase["files"].items():
            assert digest(ROOT / path) == h, path


def images():
    doc = json.loads(BOOK.read_bytes())
    validate(doc)
    count = 0
    for i, c in enumerate(doc["cells"][1:-1], 1):
        source = "".join(c["source"])
        assert source.startswith(f"# Step {i}:") and c["execution_count"] == i
        names = re.findall(r'panel\("([^"]+)"\)', source)
        png = [
            base64.b64decode(o["data"]["image/png"])
            for o in c["outputs"]
            if "image/png" in o.get("data", {})
        ]
        assert len(names) == len(png)
        for n, raw in zip(names, png):
            assert raw == (OUT / "plots" / (n + ".png")).read_bytes(), n
            count += 1
    for p in (OUT / "plots").glob("*.png"):
        with Image.open(p) as img:
            assert img.width >= 1500
            img.verify()
    assert len(doc["cells"]) == 17 and count == 16
    print(count, "embedded images verified")


def replay():
    # Rebuild event tables from case records without scoring observations.
    from scripts import xai_evidence as review

    with tempfile.TemporaryDirectory() as temp:
        original = review.save
        try:
            review.save = lambda n, x, *args: save(n, x, Path(temp))
            review.events()
        finally:
            review.save = original
        for f in Path(temp).iterdir():
            assert digest(f) == digest((LOCAL if f.stem == "precursor_detail" else OUT) / f.name), f
        print(len(list(Path(temp).iterdir())), "event artifacts reproduced")


def inventory():
    paths = [p for p in OUT.rglob("*") if p.is_file() and p != SEAL]
    paths += [
        ROOT / p
        for p in ["src/explainability.py", "tests/test_explainability.py", "scripts/verify_xai.py"]
    ]
    paths += list((ROOT / "scripts").glob("xai_*.py")) + [BOOK, AUDIT] + list(DOC.glob("*.md"))
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def build():
    if OUT.exists() or LOCAL.exists():
        raise FileExistsError("Use a fresh workspace with no v1 outputs")
    from scripts.xai_review import run
    from scripts.xai_analysis import comparisons
    from scripts.xai_evidence import events
    from scripts.xai_plots import draw, extra

    declare()
    prepare()
    for key in registry():
        inputs(key)
    for phase in [1, 2, 3]:
        run(phase)
    comparisons()
    events()
    draw()
    extra()


def final_tests():
    suite = unittest.defaultTestLoader.discover(
        str(ROOT / "tests"), pattern="test_explainability.py"
    )
    buf = io.StringIO()
    result = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
    text = (
        f'"{sys.executable}" -B -m scripts.verify_xai --checkpoint\n'
        + buf.getvalue()
        + f"failures={len(result.failures)} errors={len(result.errors)} skips={len(result.skipped)}\n"
    )
    print(text)
    assert result.wasSuccessful()
    (OUT / "automated_tests.txt").write_text(text, encoding="utf8")
    return result.testsRun


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    prior()
    sys.addaudithook(guard)
    if sys.argv[1:] == ["--build"]:
        build()
    else:
        tick = now()
        verify_cases()
        images()
        replay()
        if sys.argv[1:] == ["--checkpoint"]:
            if SEAL.exists():
                raise FileExistsError(SEAL)
            total = final_tests()
            checkpoint(
                5,
                "14-15",
                tick,
                [
                    f"{total} tests passed",
                    "artifact and input checks",
                    "event table replay",
                    "notebook and 16 embedded PNGs",
                ],
                [p for p in OUT.rglob("*") if p.is_file() and p.name != "phase_checkpoints.json"]
                + [BOOK],
                "Verification runtime only. Precursor review uses local records. No new scoring.",
            )
        else:
            if sys.argv[1:] == ["--seal"]:
                with SEAL.open("x") as file:
                    json.dump(dict(algorithm="sha256", sha256=inventory()), file, indent=2)
            assert json.loads(SEAL.read_bytes())["sha256"] == inventory()
            print(len(inventory()), "sealed assets verified")
