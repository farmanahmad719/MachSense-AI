"""Keep all prior test evidence intact and write fresh SQL Phase 2 counts."""

import os, sys, unittest, json
from scripts.backend_tests import guard
from pathlib import Path

out = Path("reports/database/v1")
if __name__ == "__main__":
    sys.addaudithook(guard)
    os.environ["MACHSENSE_RUN_SQL_TESTS"] = "1"
    os.environ["MACHSENSE_SQL_ENABLED"] = "false"
    results = {}
    with (out / "tests.txt").open("w", encoding="utf8") as log:
        for name in [
            "database",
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
            results[name] = dict(
                total=r.testsRun,
                passed=r.testsRun - len(r.failures) - len(r.errors) - len(r.skipped),
                failed=len(r.failures),
                errors=len(r.errors),
                skipped=len(r.skipped),
            )
            print(name, results[name], flush=True)
    (out / "tests.json").write_text(json.dumps(results, indent=2))
    if any(
        not v["total"] or v["errors"] or v["failed"] or v["skipped"]
        for v in results.values()
    ):
        sys.exit(1)
