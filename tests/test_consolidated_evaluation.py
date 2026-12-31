"""Synthetic evidence and denominator contracts, no pipeline imports."""

import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import nbformat
import pandas as pd

from scripts import evaluation_evidence as e
from scripts.validate_notebooks import validate
from src import consolidated_evaluation as c


class EvidenceTests(unittest.TestCase):
    def test_missing(self):
        with TemporaryDirectory() as d, self.assertRaises(FileNotFoundError):
            e.verified(Path(d) / "absent", "0" * 64)

    def test_digest_and_manifest(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "metric.csv"
            p.write_bytes(b"id,ap\na,0.1\n")
            manifest = {p.name: e.digest(p)}
            self.assertEqual(e.verified(p, manifest[p.name]), manifest[p.name])
            p.write_bytes(b"id,ap\na,1\n")
            with self.assertRaises(ValueError):
                e.verified(p, manifest[p.name])

    def test_paths(self):
        for path in [
            "data/train.csv",
            "models/x.npy",
            "reports/heldout_evaluation/episode_details.csv",
            "reports/heldout_evaluation/../private.csv",
            "../reports/model_comparison/point_level_comparison.csv",
        ]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                e.allowed(path)

    def test_guard(self):
        for path in [
            "data/raw.csv",
            "reports/heldout_evaluation/global_signed_z.csv",
            "models/evaluation.npz",
        ]:
            with self.assertRaises(PermissionError):
                e.guard("open", (str(e.ROOT / path),))
        e.guard("open", (str(e.ROOT / e.H / "aligned_validation_test_comparison.csv"),))

    def test_unique(self):
        with self.assertRaises(ValueError):
            c.unique(["a", "b", "a"], ["a", "b"], "duplicate")

    def test_anomaly_set(self):
        names = ["Global", "State"] + [
            family + "-" + suffix for family in ("IF", "PCA") for suffix in "ABC"
        ]
        c.unique(names, c.MODELS, "detectors")
        with self.assertRaises(ValueError):
            c.unique(names[:-1] + ["LOF"], c.MODELS, "detectors")

    def test_grid(self):
        data = pd.DataFrame(
            [(key, *values) for key, values in c.GRID.items()],
            columns="id algorithm weight fold hours configuration event".split(),
        )
        self.assertEqual(len(data), 96)
        c.verify_grid(data)
        with self.assertRaises(ValueError):
            c.verify_grid(data.iloc[1:])
        data.loc[0, "event"] = "F1"
        with self.assertRaises(ValueError):
            c.verify_grid(data)

    def test_scopes(self):
        d = pd.DataFrame([dict(evidence_id="a", scope="historical_aggregate", id="Global")])
        c.registry(d)
        for col, v in [("scope", "test"), ("id", "IF-A")]:
            with self.assertRaises(ValueError):
                c.registry(d.assign(**{col: v}))
        with self.assertRaises(ValueError):
            c.registry(pd.concat([d, d]))

    def test_threshold_mismatch(self):
        a = pd.DataFrame(dict(id=["a", "b"], threshold=[2.0, 4.0]))
        c.reconcile(a, a.iloc[::-1], ["id"])
        with self.assertRaises(ValueError):
            c.reconcile(a, a.assign(threshold=[2.0, 3.0]), ["id"])

    def test_alignment(self):
        a = dict(
            scope="forecast_development",
            support="common",
            hours=1,
            fold=2,
            population="intersection",
        )
        c.comparable(a, a)
        for key, v in dict(
            scope="historical_aggregate", support="native", hours=6, fold=1, population="A"
        ).items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                c.comparable(a, {**a, key: v})
        with self.assertRaises(ValueError):
            c.distinct_populations(pd.DataFrame([a, a]))

    def test_format(self):
        v = nbformat.v4
        doc = v.new_notebook(
            cells=[
                v.new_markdown_cell("# Goal\n\nInspect counts."),
                v.new_code_cell("assert 3 > 2"),
                v.new_markdown_cell("# Final Conclusion\n\nCounts verified."),
            ]
        )
        validate(doc)
        doc.cells.insert(1, v.new_markdown_cell("Notes"))
        with self.assertRaises(ValueError):
            validate(doc)


class MetricsTests(unittest.TestCase):
    def test_population(self):
        self.assertEqual(c.population(10, 8, 2), (0.25, 0.8))
        for counts in [(5, 6, 1), (10, 8, 9), (10, 8, -1)]:
            with self.assertRaises(ValueError):
                c.population(*counts)

    def test_constant(self):
        b = c.baseline(1, 10, 2, 6, 0.5)
        self.assertEqual(
            [
                b[k]
                for k in ["train_constant", "constant_auc", "baseline_ap", "ap_lift", "ap_ratio"]
            ],
            [0.1, 0.5, 0.25, 0.25, 2],
        )

    def test_negative(self):
        b = c.baseline(2, 12, 1, 99, 0.001)
        self.assertEqual(
            (
                b["always_accuracy"],
                b["always_recall"],
                b["always_balanced_accuracy"],
                b["always_fn"],
            ),
            (0.99, 0, 0.5, 1),
        )
        self.assertTrue(math.isnan(b["always_precision"]))
        self.assertLess(b["ap_lift"], 0)

    def test_undefined_ratio(self):
        self.assertTrue(math.isnan(c.baseline(2, 10, 0, 5, 0)["ap_ratio"]))
        self.assertTrue(math.isnan(c.ratio(1, 0)))

    def test_confusion(self):
        m = c.point(3, 2, 6, 1, 4, 8, 12)
        self.assertEqual(
            (m["precision"], m["recall"], m["specificity"], m["balanced_accuracy"]),
            (0.6, 0.75, 0.75, 0.75),
        )
        self.assertAlmostEqual(m["f1"], 2 / 3)
        self.assertEqual((m["accuracy"], m["fpr"], m["fnr"]), (0.75, 0.25, 0.25))

    def test_counts(self):
        for counts in [(3, 2, 6, 1, 5, 7, 12), (3, 2, 6, 1, 4, 8, 11), (-1, 2, 3, 2, 1, 5, 6)]:
            with self.assertRaises(ValueError):
                c.point(*counts)

    def test_missing(self):
        m = c.point(0, 0, 6, 0, 0, 6, 6)
        self.assertTrue(
            all(math.isnan(m[k]) for k in ["precision", "recall", "balanced_accuracy", "fnr", "f1"])
        )

    def test_event_credit(self):
        self.assertEqual(c.events(3, 2, 1, 1, 1, 7, 3, 2, 2), (0.5, 0.6))
        with self.assertRaises(ValueError):
            c.events(1, 1, 0, 2, 0, 2, 2, 0, 0)

    def test_zero_coverage(self):
        self.assertTrue(all(math.isnan(v) for v in c.events(1, 0, 1, 0, 0, 2, 0, 0, 2)))
        with self.assertRaises(ValueError):
            c.events(1, 0, 1, 0, 1, 0, 0, 0, 0)

    def test_timing(self):
        self.assertEqual(c.timing(1, 1800, 1, 900, 0, 0), (0.5, 15, 0.25))
        self.assertTrue(math.isnan(c.timing(1, 1200, 0, math.nan, 0, 0)[1]))

    def test_bounds(self):
        for args in [
            (1, 3601, 1, 1, 0, 0),
            (1, 5, 1, 3601, 0, 0),
            (1, 5, 0, 0, 0, 0),
            (1, 5, 1, 3, 5, 4),
            (1, 3, 1, 2, 3, 4),
            (1, 3, 1, 0, 0, 0),
        ]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                c.timing(*args)

    def test_determinism(self):
        def report():
            return json.dumps(
                [c.point(t, 1, 5, 4 - t, 4, 6, 10) for t in range(1, 4)],
                sort_keys=True,
                allow_nan=False,
            )

        self.assertEqual(report(), report())
