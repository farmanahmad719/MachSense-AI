"""Validate recorded research evidence. --seal explicitly records the current build."""

import json, sys
from pathlib import Path
from scripts.integration_preflight import digest, snapshot
from scripts.integration_plots import P, read
from scripts.validate_notebooks import validate
from src.integrated_inference import registry, background


def verify():
    if not __debug__:
        raise RuntimeError("Assertions required")
    historical = snapshot()
    assert historical == read("preflight")["historical"]
    rows = registry()
    assert rows == read("registry")["models"] and len(rows) == 104
    for k in ["IF-A", "IF-B", "IF-C"]:
        background(rows[k]["features"])
    coverage = read("coverage")
    assert len(coverage) == 104 and {r["model"] for r in coverage} == set(rows)
    assert all(
        r["rows"] == 2 and 0 <= r["error"] <= rows[r["model"]]["tolerance"]
        for r in coverage
    )
    parity = read("parity")
    assert len(parity) == 700 and all(
        0 <= r["error"] <= rows[r["model"]]["tolerance"] for r in parity
    )
    assert (
        len(read("rejections")) == 2
        and len(read("sequential")) == 128
        and read("recovery")["equal"] == 40
    )
    suites = read("tests")
    assert len(suites) == 4 and all(
        s["total"] == s["passed"] > 0 and not (s["failed"] + s["errors"] + s["skipped"])
        for s in suites.values()
    )
    assert len(read("performance")) == 6
    book = Path("notebooks/09_integrated_inference.ipynb")
    doc = json.loads(book.read_bytes())
    validate(doc)
    cells = doc["cells"][1:-1]
    assert [c["execution_count"] for c in cells] == list(range(1, 16))
    assert all(
        c["outputs"] and all(o["output_type"] != "error" for o in c["outputs"])
        for c in cells
    )
    assert (
        sum("image/png" in o.get("data", {}) for c in cells for o in c["outputs"]) == 13
    )
    files = [
        book,
        Path("README.md"),
        Path("src/integrated_inference.py"),
        Path("tests/test_integrated_inference.py"),
        *Path("scripts").glob("integration_*.py"),
        *Path("docs/reports/integrated_inference").glob("*.md"),
        *Path("docs/audits/integrated_inference").glob("*.md"),
        *P.glob("*"),
    ]
    result = dict(
        version=1,
        status="RESEARCH_INTEGRATION_VERIFIED",
        historical_count=len(historical),
        test_count=sum(s["passed"] for s in suites.values()),
        sha256={
            p.as_posix(): digest(p)
            for p in sorted(files)
            if p.is_file() and p.name != "manifest.json" and p.suffix != ".log"
        },
    )
    if sys.argv[1:] == ["--seal"]:
        (P / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
    assert result == read("manifest")
    print(
        result["status"],
        len(result["sha256"]),
        "files",
        len(historical),
        "historical checks",
    )


if __name__ == "__main__":
    verify()
