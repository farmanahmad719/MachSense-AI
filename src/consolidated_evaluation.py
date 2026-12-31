"""Pure checks and derived measures for published summaries only."""

from itertools import product
from math import nan, isfinite
import numpy as np
import pandas as pd

MODELS = ("Global", "State", "IF-A", "IF-B", "IF-C", "PCA-A", "PCA-B", "PCA-C")
SCENARIOS = ("primary_full", "primary_common", "budget_full", "budget_common")
GRID = {
    f"{a}-{w}-F{f}-{h}h-{c}": (a, w, f, h, c, "F" + str(f + 1))
    for a, w, f, h, c in product(("LR", "RF", "XGB"), "UB", (1, 2), (1, 6, 12, 24), "AB")
}
SCOPES = (
    "anomaly_development",
    "forecast_development",
    "historical_aggregate",
    "independent_feasibility",
)


def check(ok, label):
    if not ok:
        raise ValueError(label)


def equal(x, y, name):
    if not np.allclose(x, y, rtol=1e-10, atol=1e-10, equal_nan=True):
        raise ValueError(f"{name} disagrees with source")


def unique(actual, expected, label):
    values = list(actual)
    check(len(values) == len(set(values)) and set(values) == set(expected), label)


def verify_grid(frame):
    unique(frame.id, GRID, "configuration grid")
    for r in frame.itertuples():
        check(
            GRID[r.id] == (r.algorithm, r.weight, r.fold, r.hours, r.configuration, r.event), r.id
        )


def registry(frame):
    check(frame.evidence_id.is_unique and frame.scope.isin(SCOPES).all(), "evidence identity")
    check(
        frame.loc[frame.scope == "historical_aggregate", "id"]
        .isin(["Global", "IF-C", "PCA-C"])
        .all(),
        "historical scope",
    )


def comparable(a, b):
    for k in ["scope", "support", "fold", "hours", "population"]:
        check(a[k] == b[k], "incompatible " + k)


def distinct_populations(frame):
    check(
        not frame.duplicated(["scope", "support", "fold", "hours", "population"]).any(),
        "overlapping population",
    )
    return frame


def ratio(a, b):
    return a / b if b > 0 else nan


def population(eligible, scored, positive):
    check(0 <= positive <= scored <= eligible, "population counts")
    return ratio(positive, scored), ratio(scored, eligible)


def baseline(train_pos, train_n, pos, neg, ap):
    check(0 <= train_pos <= train_n and min(pos, neg) >= 0, "baseline counts")
    prev = ratio(pos, pos + neg)
    ap0 = prev if pos and neg else nan
    return dict(
        train_constant=ratio(train_pos, train_n),
        constant_auc=0.5 if pos and neg else nan,
        baseline_ap=ap0,
        ap_lift=ap - ap0,
        ap_ratio=ratio(ap, ap0),
        always_accuracy=ratio(neg, pos + neg),
        always_tp=0,
        always_fp=0,
        always_fn=pos,
        always_tn=neg,
        always_precision=nan,
        always_specificity=ratio(neg, neg),
        always_recall=ratio(0, pos),
        always_f1=ratio(0, pos),
        always_balanced_accuracy=0.5 if pos and neg else nan,
    )


def point(tp, fp, tn, fn, pos, neg, scored):
    check(
        min(tp, fp, tn, fn) >= 0
        and all(int(n) == n for n in [tp, fp, tn, fn])
        and tp + fn == pos
        and tn + fp == neg
        and pos + neg == scored,
        "confusion counts",
    )
    recall, specificity = ratio(tp, pos), ratio(tn, neg)
    return dict(
        accuracy=ratio(tp + tn, scored),
        precision=ratio(tp, tp + fp),
        recall=recall,
        specificity=specificity,
        f1=ratio(2 * tp, 2 * tp + fp + fn),
        balanced_accuracy=(recall + specificity) / 2,
        fpr=ratio(fp, neg),
        fnr=ratio(fn, pos),
    )


def events(documented, covered, zero, detected, missed, episodes, matched, unmatched, unevaluable):
    check(
        min(covered, zero, detected, missed, matched, unmatched, unevaluable) >= 0
        and documented == covered + zero
        and detected + missed == covered
        and detected <= matched
        and bool(detected) == bool(matched)
        and episodes == matched + unmatched + unevaluable,
        "event counts",
    )
    return ratio(detected, covered), ratio(matched, matched + unmatched)


def timing(hours, observed, detected, lead, longest, total):
    limit = hours * 3600
    check(0 <= observed <= limit and limit > 0, "warning coverage")
    check(0 <= longest <= total <= observed + 1e-6, "duration")
    check(
        (detected and isfinite(lead) and 0 < lead <= limit) or (not detected and pd.isna(lead)),
        "lead",
    )
    return observed / limit, lead / 60, lead / 3600


def reconcile(left, right, keys):
    """Compare all shared fields after a one-to-one alignment."""
    a, b = [d.set_index(keys, verify_integrity=True).sort_index() for d in (left, right)]
    check(a.index.equals(b.index), "keys " + str(keys))
    for k in a.columns.intersection(b.columns):
        if pd.api.types.is_numeric_dtype(a[k]) and pd.api.types.is_numeric_dtype(b[k]):
            equal(a[k], b[k], k)
        else:
            check(a[k].fillna("").equals(b[k].fillna("")), k)
