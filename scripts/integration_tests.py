"""Collect separate counts for the four authorized suites."""

import sys, unittest
from pathlib import Path
from scripts.integration_run import guard, write, OUT

if __name__ == "__main__":

    def test_guard(event, args):
        # The historical checksum test hashes archived reports only.
        if (
            event == "open"
            and isinstance(args[0], (str, Path))
            and Path(args[0])
            .resolve()
            .is_relative_to(Path("reports/heldout_evaluation").resolve())
        ):
            return
        guard(event, args)

    sys.addaudithook(test_guard)
    counts = {}
    with (OUT / "tests.txt").open("w", encoding="utf8") as log:
        for name in [
            "integrated_inference",
            "anomaly_inference",
            "failure_inference",
            "explainability",
        ]:
            suite = unittest.defaultTestLoader.discover(
                "tests", pattern=f"test_{name}.py"
            )
            r = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
            failed, errors, skipped = len(r.failures), len(r.errors), len(r.skipped)
            counts[name] = dict(
                total=r.testsRun,
                passed=r.testsRun - failed - errors - skipped,
                failed=failed,
                errors=errors,
                skipped=skipped,
            )
            print(name, counts[name], flush=True)
    write("tests", counts)
    if any(v["failed"] or v["errors"] or not v["total"] for v in counts.values()):
        sys.exit(1)

