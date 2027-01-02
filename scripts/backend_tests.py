"""Run synthetic API and frozen regression tests without rebuilding old evidence."""

import json, sys, unittest
from pathlib import Path

OUT = Path("reports/backend/v1")
ROOT = Path.cwd()


def guard(event, args):
    if event == "open" and isinstance(args[0], (str, Path)):
        p = Path(args[0]).absolute()
        if p.is_relative_to(ROOT / "data"):
            raise PermissionError("Dataset access prohibited")


if __name__ == "__main__":
    sys.addaudithook(guard)
    counts = {}
    with (OUT / "tests.txt").open("w", encoding="utf8") as log:
        for name in [
            "backend",
            "integrated_inference",
            "anomaly_inference",
            "failure_inference",
            "explainability",
        ]:
            suite = unittest.defaultTestLoader.discover(
                "tests", pattern=f"test_{name}.py"
            )
            r = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
            counts[name] = dict(
                total=r.testsRun,
                passed=r.testsRun - len(r.failures) - len(r.errors) - len(r.skipped),
                failed=len(r.failures),
                errors=len(r.errors),
                skipped=len(r.skipped),
            )
            print(name, counts[name], flush=True)
    (OUT / "tests.json").write_text(json.dumps(counts, indent=2))
    if any(not d["total"] or d["failed"] or d["errors"] for d in counts.values()):
        sys.exit(1)
