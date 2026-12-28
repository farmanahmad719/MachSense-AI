"""Synthetic seconds relative to a fixed epoch. No project data required."""
import unittest

import pandas as pd

from src.evaluate import evaluate_alerts, full_horizon


def t(s):
    return pd.Timestamp("2020-01-01") + pd.Timedelta(seconds=s)


def run_case(times, alerts=(), failures=(), segments=None, boundary=101, ground=100):
    data = pd.DataFrame(dict(timestamp=[t(s) for s in times], segment_id=segments or 1))
    episodes = pd.DataFrame(dict(alert_episode_id=range(len(alerts)),
                                 Alert_start=pd.DatetimeIndex(map(t, alerts))))
    events = pd.DataFrame(dict(event_id=range(len(failures)),
                               start=pd.DatetimeIndex(map(t, failures))))
    return evaluate_alerts(data, episodes, events, start=t(0), boundary=t(boundary),
                           ground_end=t(ground), horizon=pd.Timedelta(seconds=10), max_gap=20)


class EvaluationTests(unittest.TestCase):
    def test_crossing(self):
        self.assertFalse(full_horizon(t(92), t(101), t(110), t(10)-t(0)))

    def test_exclusive_boundary(self):
        self.assertFalse(full_horizon(t(91), t(101), t(110), t(10)-t(0)))

    def test_ground_truth(self):
        r = run_case([78, 79, 80], [78, 79], ground=88)
        self.assertEqual(list(r["episode_evaluation"].Status), ["Unmatched", "Unevaluable"])

    def test_gap(self):
        r = run_case([0, 20, 41, 45])
        self.assertEqual(r["operational_metrics"].Evaluable_monitored_seconds, 24)

    def test_segment(self):
        r = run_case([0, 5, 10], segments=[1, 2, 2])
        self.assertEqual(r["operational_metrics"].Evaluable_monitored_seconds, 5)

    def test_partition(self):
        r = run_case([0, 10], failures=[-1, 10, 101, 102], ground=110)
        self.assertEqual(list(r["warning_coverage"].Event), [1])

    def test_overlap(self):
        r = run_case([0, 5, 10, 12], [5], [12, 10])
        self.assertEqual(list(r["event_matches"].Event), [1])
        self.assertEqual(r["operational_metrics"].Missed_failure_events, 1)

    def test_zero(self):
        r = run_case([0, 25], failures=[15])
        m = r["operational_metrics"]
        self.assertEqual((m.Zero_coverage_events, m.Missed_failure_events), (1, 0))
        self.assertTrue(pd.isna(m.Event_recall_pct))

    def test_partial(self):
        r = run_case([5, 10], failures=[10])
        self.assertEqual(r["warning_coverage"].Coverage_pct.iloc[0], 50)
        self.assertEqual(r["operational_metrics"].Partial_coverage_events, 1)

    def test_statuses(self):
        r = run_case([0, 10, 95], [0, 10, 95], [10])
        self.assertEqual(list(r["episode_evaluation"].Status),
                         ["Matched", "Unmatched", "Unevaluable"])

    def test_no_double_censoring(self):
        r = run_case([80, 90], [90])
        self.assertEqual(r["operational_metrics"].Evaluable_monitored_seconds, 10)
        self.assertEqual(r["operational_metrics"].Unmatched_episodes, 1)

    def test_clipped_exposure(self):
        r = run_case([75, 85, 95, 100], ground=98)
        self.assertEqual(r["operational_metrics"].Evaluable_monitored_seconds, 13)
        r = run_case([75, 85, 95], boundary=98, ground=100)
        self.assertEqual(r["operational_metrics"].Evaluable_monitored_seconds, 13)
