"""Replay only stored native warning-window evidence. No estimator scoring."""

import json
import numpy as np
import pandas as pd
from scripts.inference_package import OP, OUT, ROOT, read, require, digest, T, REG
from src.failure_inference import History, advance, decision


def replay():
    require(digest(REG) == T, "thresholds")
    registry = read(REG)["rows"]
    saved = read(OP / "score_replay_verification.json")["traces"]
    ops = pd.read_csv(OP / "operational_metrics.csv").query("support=='native'").set_index("id")
    eps = pd.read_csv(
        OP / "episode_evaluation.csv", parse_dates=["Alert_start", "last_active"]
    ).query("support=='native' and Status=='Matched'")
    events = (
        pd.read_csv(OP / "event_detection.csv", parse_dates=["Failure_start"])
        .query("support=='native'")
        .set_index("id")
    )
    reports = []
    for filename, h in saved.items():
        p = ROOT / filename
        require(digest(p) == h, filename)
        key = p.stem
        item = registry[key]
        stats = ops.loc[key]
        onset = events.loc[key, "Failure_start"]
        with np.load(p, allow_pickle=False) as z:
            sec = z["minutes"] * 60
            np.testing.assert_allclose(sec, np.rint(sec), atol=1e-9, rtol=0)
            time = onset + pd.to_timedelta(np.rint(sec).astype(int), unit="s")
            s, seg, truth, active, activation = [
                z[k] for k in ["score", "segment", "raw", "active", "activation"]
            ]
        require(time.is_unique and time.is_monotonic_increasing and stats.carry_in == 0, key)
        # Window left edge has no saved pending state. Check the empty-state reconstruction explicitly.
        state = History()
        spans = []
        reconstructed = []
        prev = None
        for j, (ts, value) in enumerate(zip(time, s)):
            reset = prev is None or ts - prev > pd.Timedelta(seconds=20) or seg[j] != seg[j - 1]
            raw = decision(value, item["threshold"])
            _, on, _ = advance(state, ts, raw, reset)
            fire = bool(on and state.activation == ts)
            reconstructed.append((bool(raw), bool(on), fire))
            if fire:
                spans.append([ts, ts])
            if on:
                spans[-1][1] = ts
            prev = ts
        actual = np.array(reconstructed)
        equal = (actual == np.column_stack([truth, active, activation])).all(axis=0)
        matched = eps[eps.id == key].sort_values("Alert_start")
        durations = [(b - a).total_seconds() for a, b in spans]
        lead = (onset - spans[0][0]).total_seconds() / 60 if spans else None
        reports.append(
            dict(
                id=key,
                rows=len(time),
                unavailable=int((~np.isfinite(s)).sum()),
                raw_exact=bool(equal[0]),
                active_exact=bool(equal[1]),
                activation_exact=bool(equal[2]),
                matched=len(spans),
                span_exact=spans
                == [
                    list(pair)
                    for pair in matched[["Alert_start", "last_active"]].itertuples(
                        index=False, name=None
                    )
                ],
                counts_exact=bool(
                    actual[:, 0].sum() == stats.window_raw
                    and actual[:, 1].sum() == stats.window_active
                    and len(spans) == stats.matched
                ),
                duration_exact=bool(
                    sum(durations) == stats.active_before_s
                    and max(durations, default=0) == stats.longest_s
                ),
                lead_exact=bool(
                    pd.isna(stats.lead_min) if lead is None else abs(lead - stats.lead_min) < 1e-10
                ),
                left_edge_exceedance=bool(truth[0]),
            )
        )
    d = pd.DataFrame(reports)
    d.to_csv(OUT / "window_replay.csv", index=False)
    print(
        d.filter(like="_exact").sum(),
        d[["rows", "unavailable", "matched", "left_edge_exceedance"]].sum(),
    )
    require(len(d) == 96 and d.filter(like="_exact").all().all(), "window mismatch")


if __name__ == "__main__":
    replay()
