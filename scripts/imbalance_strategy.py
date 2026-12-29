"""Step 3 uses only checksum-verified aggregate reports."""
import hashlib
import json
from numbers import Integral, Real
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports/failure_prediction'
ONE = REPORTS / 'feasibility/v1'
TWO = REPORTS / 'target_verification/v1'
OUT = REPORTS / 'class_imbalance/v1'


def weights(negative, positive):
    if any(isinstance(n, bool) or not isinstance(n, Integral) or n <= 0
           for n in (negative, positive)):
        raise ValueError('Both classes need positive integer counts')
    total = negative + positive
    return total / (2 * negative), total / (2 * positive), negative / positive


def from_labels(labels):
    counts = [0, 0]
    for value in labels:
        if pd.isna(value):
            continue
        if not isinstance(value, Real) or value not in (0, 1):
            raise ValueError('Expected binary numeric targets or missing values')
        counts[int(value)] += 1
    return weights(*counts)


def event_weights(negative, counts):
    """Replace the balanced positive weight, preserving total positive mass."""
    if not counts:
        raise ValueError('No contributing events')
    for n in counts.values():
        weights(negative, n)
    total = negative + sum(counts.values())
    return {event: total / (2 * len(counts) * n) for event, n in counts.items()}


def verified(folder, name):
    manifest, key = (('artifact_integrity_manifest.json', 'outputs_except_self')
                     if folder == ONE else ('manifest.json', 'sha256'))
    hashes = json.loads((folder / manifest).read_bytes())[key]
    path = folder / (name + '.csv')
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.relative_to(ROOT).as_posix()]:
        raise ValueError('Changed evidence: ' + name)
    return pd.read_csv(path)


def comparison():
    folds = verified(ONE, 'proposed_temporal_folds')
    support = verified(ONE, 'event_support_summary').query("split == 'train'")
    events = support.pivot(index='Expected_hours', columns='Event', values='positive')
    first = verified(ONE, 'horizon_feasibility').query("split == 'train'").set_index('hours')
    second = verified(TWO, 'target_eligibility_summary').query("split == 'train'").set_index('hours')
    columns = ['eligible', 'negative', 'positive']
    pd.testing.assert_frame_equal(first[columns], second[columns])
    keys = {(h, e) for h in (1, 6, 12, 24) for e in ('F1', 'F1/F2')}
    if len(folds) != len(keys) or set(zip(folds.hours, folds.fit_events)) != keys:
        raise ValueError('Unexpected fold inventory')
    result = []
    for row in folds.itertuples():
        n, p = row.fit_neg, row.fit_pos
        h = row.hours
        if not row.separate or row.eval_event in row.fit_events.split('/'):
            raise ValueError('Event overlap')
        if row.fit_events == 'F1/F2':
            if [n+p, n, p] != second.loc[h, columns].tolist():
                raise ValueError('Full training counts differ')
        elif (n + row.purged_nonmissing + row.eval_neg != second.loc[h, 'negative']
              or p + row.eval_pos != second.loc[h, 'positive']):
            raise ValueError('May split does not reconcile with training')
        counts = {e: events.loc[h, e] for e in row.fit_events.split('/')}
        if sum(counts.values()) != p:
            raise ValueError('Event totals differ from training positives')
        w0, w1, ratio = weights(n, p)
        per_event = event_weights(n, counts)
        result.append(dict(fit_events=row.fit_events, hours=h, negative=n, positive=p,
                           w0=w0, w1=w1, scale_pos_weight=ratio,
                           F1_rows=counts['F1'], F2_rows=counts.get('F2', 0),
                           F1_event_weight=per_event['F1'], F2_event_weight=per_event.get('F2'),
                           train_start=row.train_start, exclusive_cut=row.exclusive_maturity_cut))
    return pd.DataFrame(result)


def plot_shares(table):
    import matplotlib.pyplot as plt
    full = table[table.fit_events == 'F1/F2']
    fig, ax = plt.subplots(figsize=(8, 3.2), layout='constrained')
    left = 100 * full.F1_rows / full.positive
    y = range(len(full))
    for values, start, color, label in [(left, 0, '#155474', 'F1'), (100-left, left, '#a74322', 'F2')]:
        bars = ax.barh(y, values, left=start, color=color, label=label, height=.72)
        ax.bar_label(bars, labels=[f'{label}   {x:.2f}%' for x in values],
                     label_type='center', color='white', weight='bold')
    ax.axvline(50, ls='--', color='black', lw=1.5)
    ax.set(yticks=list(y), yticklabels=[f'{h} h' for h in full.hours], xlim=(0,100),
           xlabel='Share of positive weight (%)    /    dashed line = equal event shares')
    ax.invert_yaxis()
    ax.set_title('Class weighting keeps F2’s larger share of positive weight', loc='left', weight='bold')
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig
