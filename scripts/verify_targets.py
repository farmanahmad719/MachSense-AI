"""Notebook 06 Step 2. Read only development partitions, return aggregate evidence."""
from pathlib import Path
from scripts.notebook06_archive import historical_path
import json
import hashlib
import re
import pandas as pd
import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'reports/failure_prediction/feasibility/v1'
OUT = BASE.parents[1] / 'target_verification/v1'
HOURS = (1, 6, 12, 24)
PARTS = ('train', 'validation')
TIME = 'timestamp'
TARGET = 'failure_within_24h'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify_inputs():
    baseline = json.loads((BASE / 'before.json').read_bytes())
    baseline.update(json.loads((BASE / 'artifact_integrity_manifest.json').read_bytes())['outputs_except_self'])
    paths = [p for p in baseline if p.startswith(('notebooks/03_', 'notebooks/04_', 'notebooks/06_',
             'reports/failure_prediction/feasibility/v1/', 'reports/failure_events.csv',
             'configs/preprocessing_config.json', 'reports/split_summary.csv'))]
    for p in paths:
        if sha(historical_path(p, baseline[p])) != baseline[p]:
            raise ValueError('Historical input differs: ' + p)
    return {p: baseline[p] for p in paths}


def source(split, kind):
    if split not in PARTS or kind not in ('processed', 'model_ready'):
        raise PermissionError('Development partitions only')
    path = ROOT / 'data' / kind / (split + '.parquet')
    if path.resolve() != path:
        raise PermissionError('Unexpected path resolution')
    return path


def ordered(frame):
    t = frame[TIME]
    if t.hasnans or not t.is_unique or not t.is_monotonic_increasing:
        raise ValueError('Missing, duplicated or unordered timestamp')


def compare(left, right):
    for frame in (left, right):
        ordered(frame)
    a, b = left.set_index(TIME), right.set_index(TIME)
    common = a.index.intersection(b.index)
    result = dict(expected=len(a), actual=len(b), missing=len(a.index.difference(b.index)),
                  extra=len(b.index.difference(a.index)), exact_order=a.index.equals(b.index))
    for name in ('segment_id', 'dataset_split', 'failure_label', TARGET):
        x, y = a.loc[common, name], b.loc[common, name]
        result[name + '_errors'] = int((x.isna() | y.isna() | x.ne(y)).sum())
    return result


def reconstruct(times, events, hours, boundary, endpoint):
    """Return historical nullable targets via strictly right-sided lookup."""
    onsets = pd.DatetimeIndex(events.start).sort_values()
    indices = onsets.searchsorted(times, side='right')
    next_onset = onsets.append(pd.DatetimeIndex([pd.NaT])).take(indices)
    active = pd.Series(False, index=times.index)
    for e in events.itertuples():
        active |= times.between(e.start, e.end)
    end = times + pd.Timedelta(hours=hours)
    valid = ~active & (end < boundary) & (end <= endpoint)
    return (end >= next_onset).astype('Int8').where(valid), active


def lag(frame, sensor, periods):
    if periods <= 0:
        raise ValueError('A lag must use prior observations')
    return frame.groupby('segment_id', sort=False)[sensor].shift(periods).astype('float32')


def mismatch(a, b):
    return int((a.isna().ne(b.isna()) | (a.notna() & b.notna() & a.ne(b))).sum())


def verify(split):
    processed = source(split, 'processed')
    ready = source(split, 'model_ready')
    cfg = json.loads((ROOT / 'configs/preprocessing_config.json').read_bytes())
    events = pd.read_csv(ROOT / 'reports/failure_events.csv', parse_dates=['start', 'end'])
    edges = [pd.Timestamp(cfg['validation_start']), pd.Timestamp(cfg['test_start'])]
    boundary = edges[PARTS.index(split)]
    meta = pd.read_csv(ROOT / 'reports/split_summary.csv').set_index('dataset_split')
    endpoint = pd.Timestamp(meta.loc['test', 'End_time'])
    names = pq.ParquetFile(ready).schema_arrow.names
    lags = [c for c in names if re.fullmatch(r'.+_lag_[0-9]+', c)]
    sensors = sorted({c.split('_lag_')[0] for c in lags})
    shared = [TIME, 'segment_id', 'dataset_split', 'failure_label', TARGET]
    d = pd.read_parquet(processed, columns=shared + sensors + [f'failure_within_{h}h' for h in HOURS[:-1]])
    r = pd.read_parquet(ready, columns=shared + lags)
    ordered(d)
    t = d.timestamp
    if not (t.ge(pd.Timestamp(meta.loc[split, 'Start_time'])) & t.lt(boundary)
            & d.dataset_split.eq(split) & d.segment_id.notna()).all():
        raise ValueError('Invalid partition metadata')
    keep = d[TARGET].isin([0, 1]) & d.failure_label.eq(0)
    alignment = dict(split=split, **compare(d.loc[keep, shared], r))
    reference = pd.read_csv(BASE / 'horizon_feasibility.csv').set_index(['split', 'hours'])
    rows, checks = [], []
    available = pd.Series(True, index=d.index)
    if not lags:
        raise ValueError('No saved lag columns')
    for name in lags:
        sensor, n = name.rsplit('_lag_', 1)
        values = lag(d, sensor, int(n))
        available &= np.isfinite(values)
        projected = values.set_axis(pd.DatetimeIndex(t)).reindex(r.timestamp).reset_index(drop=True)
        checks.append(dict(split=split, feature=name, compared=len(r),
                           both_missing=int((projected.isna() & r[name].reset_index(drop=True).isna()).sum()), errors=mismatch(projected, r[name].reset_index(drop=True))))
    previous = None
    for h in HOURS:
        y = d[f'failure_within_{h}h']
        expected, active = reconstruct(t, events, h, boundary, endpoint)
        ok = y.notna()
        outside = ok & ~t.isin(r.timestamp)
        cut = boundary - pd.Timedelta(hours=h)
        old = reference.loc[split, h]
        rows.append(dict(split=split, hours=h, eligible=ok.sum(), positive=y.eq(1).sum(),
                         negative=y.eq(0).sum(), unavailable=y.isna().sum(), active=active.sum(),
                         boundary_excluded=(~active & t.ge(cut)).sum(), exclusive_cut=cut,
                         at_cut=t.eq(cut).sum(), active_errors=mismatch(d.failure_label, active.astype(int)),
                         target_errors=mismatch(y, expected),
                         inversions=0 if previous is None else int((previous > y).sum()),
                         step1_count_errors=sum(int(old[k] != value) for k, value in
                         [('eligible', ok.sum()), ('positive', y.eq(1).sum()), ('negative', y.eq(0).sum()),
                          ('unavailable', y.isna().sum())]),
                         outside_ready=outside.sum(), outside_positive=y[outside].eq(1).sum(),
                         outside_all_lags_finite=(outside & available).sum(),
                         first_outside=t[outside].min(), last_outside=t[outside].max()))
        previous = y
    return alignment, rows, checks


def run():
    inputs = verify_inputs()
    alignment, rows, checks = [], [], []
    for split in PARTS:
        a, b, c = verify(split)
        alignment.append(a)
        rows.extend(b)
        checks.extend(c)
    return inputs, pd.DataFrame(alignment), pd.DataFrame(rows), pd.DataFrame(checks)


if __name__ == '__main__':
    inputs, alignment, rows, checks = run()
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / 'input_hashes.json').write_text(json.dumps(inputs, indent=2))
    for name, frame in [('timestamp_alignment', alignment), ('target_eligibility_summary', rows),
                        ('lag_checks', checks)]:
        frame.to_csv(OUT / (name + '.csv'), index=False)
    print(alignment.to_string(index=False))
    print(rows.to_string(index=False))
    print(checks.groupby('split').errors.agg(['size', 'sum']))

