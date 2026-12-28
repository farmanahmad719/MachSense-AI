"""Detector-independent evaluation of activation times and monitored exposure."""
import numpy as np
import pandas as pd


def full_horizon(times, boundary, ground_end, horizon):
    """The split boundary is exclusive and the ground-truth end inclusive."""
    end = times + horizon
    return (end < boundary) & (end <= ground_end)


def monitored_intervals(data, max_gap):
    """Return adjacent (a,b] intervals without crossing gaps or segment changes."""
    t = data.timestamp
    if not t.is_monotonic_increasing or not t.is_unique or data.segment_id.isna().any():
        raise ValueError("Expected ordered unique timestamps and valid segments")
    same = data.segment_id.eq(data.segment_id.shift())
    valid = same & t.diff().le(pd.Timedelta(seconds=max_gap))
    return pd.DataFrame({"a": t.shift(), "b": t}).loc[valid]


def exposure_seconds(intervals, lower, upper):
    """Sum interval intersections; isolated endpoints have zero duration."""
    delta = intervals.b.clip(upper=upper) - intervals.a.clip(lower=lower)
    return delta.dt.total_seconds().clip(lower=0).sum()


def warning_coverage(events, intervals, start, boundary, ground_end, horizon):
    """Retain all in-partition documented events, including unobservable ones."""
    mask = events.start.ge(start) & events.start.lt(boundary) & events.start.le(ground_end)
    selected = events.loc[mask, ["event_id", "start"]].sort_values(["start", "event_id"])
    if not selected.event_id.is_unique or selected.event_id.isna().any():
        raise ValueError("Each event needs a unique identifier")
    cutoff = min(boundary, ground_end) - horizon
    duration = horizon.total_seconds()
    records = []
    for event in selected.itertuples():
        lower = max(start, event.start - horizon)
        observed = exposure_seconds(intervals, lower, event.start)
        eligible = exposure_seconds(intervals, lower, min(event.start, cutoff))
        records.append((event.event_id, event.start, duration / 3600,
                        observed / 3600, eligible / 3600, (duration - eligible) / 60,
                        100 * eligible / duration,
                        "Zero" if not eligible else "Partial" if eligible < duration else "Full"))
    return pd.DataFrame(records, columns=[
        "Event", "Failure_start", "Expected_hours", "Monitored_hours", "Observed_hours",
        "Unobserved_minutes", "Coverage_pct", "Coverage"])


def classify_episodes(episodes, eligible, boundary, ground_end, horizon):
    """Match each evaluable activation once, in chronological event order."""
    result = episodes.copy()
    t = result.Alert_start
    result["Horizon_end"] = t + horizon
    valid = full_horizon(t, boundary, ground_end, horizon)
    result["Matched"] = False
    records = []
    for event in eligible.sort_values(["Failure_start", "Event"]).itertuples():
        hit = valid & ~result.Matched & t.ge(event.Failure_start - horizon) & t.lt(event.Failure_start)
        result.loc[hit, "Matched"] = True
        for row in result.loc[hit].itertuples():
            seconds = (event.Failure_start - row.Alert_start).total_seconds()
            records.append((event.Event, row.alert_episode_id, row.Alert_start,
                            event.Failure_start, seconds, seconds / 60, seconds / 3600))
    result["Status"] = np.select([result.Matched, valid], ["Matched", "Unmatched"],
                                 default="Unevaluable")
    matches = pd.DataFrame(records, columns=[
        "Event", "Episode_id", "Alert_start", "Failure_start", "Lead_time_seconds",
        "Lead_time_minutes", "Lead_time_hours"])
    return result, matches


def evaluate_alerts(data, episodes, events, *, start, boundary, ground_end, horizon, max_gap):
    """Evaluate one partition. Supply activations generated on the same monitored rows."""
    if horizon <= pd.Timedelta(0) or start >= boundary or ground_end < start:
        raise ValueError("Invalid horizon or partition")
    if not (data.timestamp.ge(start) & data.timestamp.lt(boundary)).all():
        raise ValueError("Monitoring rows outside partition")
    if not episodes.Alert_start.isin(data.timestamp).all() or not episodes.alert_episode_id.is_unique:
        raise ValueError("Expected unique episodes activated at monitored timestamps")
    intervals = monitored_intervals(data, max_gap)
    cutoff = min(boundary, ground_end) - horizon
    seconds = exposure_seconds(intervals, start, cutoff)
    coverage = warning_coverage(events, intervals, start, boundary, ground_end, horizon)
    eligible = coverage.loc[coverage.Coverage.ne("Zero")]
    classified, matches = classify_episodes(episodes, eligible, boundary, ground_end, horizon)
    detection = coverage.copy()
    detection["Matched_episodes"] = detection.Event.map(matches.Event.value_counts()).fillna(0).astype(int)
    detection["First_alert"] = pd.to_datetime(detection.Event.map(matches.groupby("Event").Alert_start.min()))
    detection["Lead_time_minutes"] = detection.Event.map(matches.groupby("Event").Lead_time_minutes.max())
    detection["Status"] = np.select(
        [detection.Coverage.eq("Zero"), detection.Matched_episodes.gt(0)],
        ["Zero coverage", "Detected"], default="Missed")
    detected = detection.Status.eq("Detected").sum()
    matched = len(matches)
    unmatched = classified.Status.eq("Unmatched").sum()
    days = seconds / 86400
    metrics = pd.Series({
        "Total_failure_events": len(coverage),
        "Eligible_failure_events": len(eligible),
        "Zero_coverage_events": len(coverage) - len(eligible),
        "Partial_coverage_events": coverage.Coverage.eq("Partial").sum(),
        "Detected_failure_events": detected,
        "Missed_failure_events": len(eligible) - detected,
        "Event_recall_pct": 100 * detected / len(eligible) if len(eligible) else np.nan,
        "Total_alert_episodes": len(classified),
        "Matched_episodes": matched,
        "Unmatched_episodes": unmatched,
        "Unevaluable_episodes": len(classified) - matched - unmatched,
        "Episode_precision_pct": 100 * matched / (matched + unmatched) if matched + unmatched else np.nan,
        "Mean_lead_time_minutes": matches.groupby("Event").Lead_time_minutes.max().mean(),
        "Evaluable_monitored_seconds": seconds,
        "Evaluable_monitored_days": days,
        "Unmatched_episodes_per_monitored_day": unmatched / days if days else np.nan
    }, name="Value")
    return dict(warning_coverage=coverage, episode_evaluation=classified,
                event_matches=matches, event_detection=detection, operational_metrics=metrics)
