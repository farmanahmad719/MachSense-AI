import unittest, io, csv
from scripts.inference_package import OUT


class Report(unittest.TextTestResult):
    rows = []

    def addSuccess(self, test):
        self.rows.append((test.id(), "passed", ""))
        super().addSuccess(test)

    def addError(self, test, err):
        self.rows.append((test.id(), "error", str(err[1])))
        super().addError(test, err)

    def addFailure(self, test, err):
        self.rows.append((test.id(), "failed", str(err[1])))
        super().addFailure(test, err)

    def addSkip(self, test, reason):
        self.rows.append((test.id(), "skipped", reason))
        super().addSkip(test, reason)


patterns = [
    "failure_inference",
    "operational_review",
    "formal_review",
    "independent_review",
    "evaluation",
    "forecast_features",
    "forecast_folds",
    "forecast_baselines",
    "review_1[012]",
]
suite = unittest.TestSuite(
    unittest.defaultTestLoader.discover("tests", pattern="test_" + p + ".py") for p in patterns
)
buf = io.StringIO()
result = unittest.TextTestRunner(stream=buf, resultclass=Report, verbosity=2).run(suite)
(OUT / "automated_tests.txt").write_text(buf.getvalue(), encoding="utf8")
with (OUT / "robustness_test_results.csv").open("w", newline="", encoding="utf8") as f:
    writer = csv.writer(f)
    writer.writerow(["test", "status", "detail"])
    writer.writerows(result.rows)
print(buf.getvalue()[-1400:])
if not result.wasSuccessful():
    raise SystemExit(1)
