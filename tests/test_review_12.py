"""Synthetic examples only. No historical inputs or estimator interfaces."""

import unittest
import numpy as np
import pandas as pd
from scripts.development_diagnostics import OUT, read
from src.evaluate import monitored_intervals, warning_coverage, classify_episodes

POLICY = read(OUT / "threshold_policy.json")


def synthetic_reference(values, split="train"):
    if split != "train":
        raise PermissionError(split)
    a = np.asarray(values, float)
    a = a[np.isfinite(a)]
    return np.quantile(a, POLICY["q"], method=POLICY["quantile_method"]) if a.size else None


def timeline(rows, cut=1.0):
    prior = segment = start = None
    active = False
    episodes = 0
    states = []
    for t, seg, value in rows:
        if prior is not None and t <= prior:
            raise ValueError("Unordered")
        if seg != segment or prior is None or t - prior > POLICY["max_gap_seconds"]:
            start = None
            active = False
        available = (
            value is not None and np.isfinite(value) and cut is not None and np.isfinite(cut)
        )
        raw = bool(value > cut) if available else None
        if not raw:
            start = None
        elif start is None:
            start = t
        now = start is not None and t - start >= POLICY["persistence_seconds"]
        episodes += int(now and not active)
        states.append((raw, now if available else None, episodes if now else None))
        active = now
        prior, segment = t, seg
    return states


class ThresholdTests(unittest.TestCase):
    def test_gate(self):
        self.assertEqual(POLICY["status"], "PENDING_HUMAN_APPROVAL")
        self.assertEqual(POLICY["authorized_real_actions"], [])
        self.assertEqual(
            (
                POLICY["q"],
                POLICY["strict_operator"],
                POLICY["persistence_seconds"],
                POLICY["max_gap_seconds"],
            ),
            (0.99, ">", 30, 20),
        )
        with self.assertRaises(PermissionError):
            synthetic_reference([1], "evaluation")

    def test_equal_constant(self):
        cut = synthetic_reference([1] * 1000)
        self.assertEqual(timeline([(0, 1, 1)], cut)[0], (False, False, None))

    def test_ties_and_attainability(self):
        for count, hits in [(5, 5), (20, 0)]:
            x = np.r_[np.zeros(1000 - count), np.ones(count)]
            self.assertEqual((x > synthetic_reference(x)).sum(), hits)
        x = np.arange(10)
        self.assertEqual((x > synthetic_reference(x)).mean(), 0.1)

    def test_missing_reference(self):
        for values in [[], [np.nan, np.inf, -np.inf]]:
            cut = synthetic_reference(values)
            self.assertIsNone(cut)
            self.assertEqual(timeline([(0, 1, 2)], cut)[0], (None, None, None))
        self.assertEqual(synthetic_reference([3, np.nan, np.inf]), 3)

    def test_activation_no_backdate(self):
        states = timeline([(t, 1, 2) for t in [0, 20, 29, 30, 40]])
        self.assertEqual([s[2] for s in states], [None, None, None, 1, 1])

    def test_resets(self):
        for row in [
            (20, 1, None),
            (20, 1, np.nan),
            (20, 1, np.inf),
            (20, 1, 1),
            (20, 1, 0),
            (20, 2, 2),
        ]:
            states = timeline([(0, 1, 2), (10, 1, 2), row, (30, 1, 2)])
            self.assertFalse(states[-1][1])
        self.assertFalse(timeline([(0, 1, 2), (21, 1, 2), (31, 1, 2)])[-1][1])

    def test_episode_restart(self):
        rows = [(10 * i, 1, x) for i, x in enumerate([2, 2, 2, 2, None, 2, 2, 2, 2])]
        self.assertEqual([s[2] for s in timeline(rows) if s[1]], [1, 2])
        with self.assertRaises(ValueError):
            timeline([(0, 1, 2), (0, 1, 2)])

    def test_coverage_and_matching(self):
        t = pd.Timestamp("2001-01-01")
        h = pd.Timedelta(hours=1)
        data = pd.DataFrame(dict(timestamp=[t, t + pd.Timedelta(seconds=20)], segment_id=[1, 1]))
        events = pd.DataFrame(dict(event_id=["a", "b"], start=[t + h, t + 3 * h]))
        c = warning_coverage(events, monitored_intervals(data, 20), t, t + 5 * h, t + 5 * h, h)
        self.assertEqual(c.Coverage.tolist(), ["Partial", "Zero"])
        episodes = pd.DataFrame(dict(Alert_start=[t, t + h, t + 4 * h], alert_episode_id=[1, 2, 3]))
        classified, _ = classify_episodes(episodes, c.iloc[:1], t + 5 * h, t + 5 * h, h)
        self.assertEqual(classified.Status.tolist(), ["Matched", "Unmatched", "Unevaluable"])
