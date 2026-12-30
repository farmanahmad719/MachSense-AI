# MachSense AI — Step 10.15 evaluation policy correction

**Conditional on documented-event coverage.** The saved detector generated the same 50 episodes. Correcting the evaluation added 74,516 seconds of monitored exposure and made one more episode evaluable. No detector settings changed.

## Changes and replay instructions

- [Notebook 05](../../../notebooks/05_anomaly_detection.ipynb) uses previously empty code cell 226 for an isolated validation replay. Indices are zero-based. From the project root or notebooks directory, run only 1 (imports), 3 (paths), 135 (scoring), 165 (persistence), 178 (episode IDs), then 226. The historical pipeline still contains training and report writers. Do not run all cells for a frozen replay.
- [src/evaluate.py](../../../src/evaluate.py) now contains detector-independent evaluation functions. [tests/test_evaluation.py](../../../tests/test_evaluation.py) supplies synthetic regression tests.
- [Versioned results](../../../reports/statistical_baseline_v2/) contain [comparison.csv](../../../reports/statistical_baseline_v2/comparison.csv), [operational_metrics.csv](../../../reports/statistical_baseline_v2/operational_metrics.csv), [episode_evaluation.csv](../../../reports/statistical_baseline_v2/episode_evaluation.csv), [event_matches.csv](../../../reports/statistical_baseline_v2/event_matches.csv), [warning_coverage.csv](../../../reports/statistical_baseline_v2/warning_coverage.csv), [event_detection.csv](../../../reports/statistical_baseline_v2/event_detection.csv) and [evaluation_configuration.json](../../../reports/statistical_baseline_v2/evaluation_configuration.json). The last file records the conditional interpretation, existing detector settings and separate replay environment. The historical directory was read only.

## Ground truth and time boundaries

The [UCI MetroPT-3 dataset documentation, Failure Information](https://archive.ics.uci.edu/dataset/791/metropt+3+dataset) describes unlabeled measurements and lists four company-reported failures. It does not certify complete maintenance-log coverage through a specified validation endpoint. The local event table and preprocessing configuration identify the events and splits but provide no independent completeness guarantee. A later documented failure cannot establish that every earlier failure was recorded.

Validation begins June 1, 2020 at midnight. The exclusive next split B is July 11 at midnight. G denotes the last reliable ground-truth timestamp. Because no verified endpoint was available, this run explicitly assumes coverage of documented events through July 10 at 23:59:56, the processed validation endpoint. This is a conditional scenario. Sensor availability alone cannot validate G. Unmatched means no qualifying documented event. It does not prove an alert was physically false.

For warning horizon H = 24 hours, a prediction or activation at t requires both **t + H < B** and **t + H ≤ G**. Equality at B crosses the partition. Equality at G remains evaluable. Apply this test before matching so even a positive match cannot bypass the full-horizon policy.

For adjacent timestamps (a,b] in one segment separated by at most 20 seconds, count

$$
\max(0,\min(b,B-H,G-H)-a).
$$

This is the length remaining after clipping the right endpoint. A single endpoint has zero duration, so the strict pointwise boundary does not require subtracting a sampling interval. Sum seconds before dividing by 86,400. G-H is July 9 at 23:59:56. The last eligible model-ready prediction is July 9 at 23:59:50. The historical calculation subtracted another day from that already filtered time. The correction restores only actual monitored intervals, excluding recording gaps, segment breaks and unavailable periods.

## Reusable evaluation functions

| Function | Contract |
|---|---|
| full_horizon | Applies the two pointwise endpoint tests to timestamps. |
| monitored_intervals | Validates ordered unique observations and builds adjacent intervals without bridging segments or long gaps. |
| exposure_seconds | Sums nonnegative intersections with a supplied time range. |
| warning_coverage | Builds one registry of event starts in the partition through G. Intersects each full warning window with monitored intervals and the eligible cutoff. |
| classify_episodes | Assigns one status per activation and at most one event per episode. |
| evaluate_alerts | Accepts monitored rows, generated episodes, event metadata and time policy. Returns coverage, classifications, matches, detection and metrics for either statistical detector. |

The registry retains zero-coverage events for auditing. Only events with positive eligible time participate in matching and the recall denominator. Coverage divides eligible observed duration by the full H, even for windows clipped by the partition start. Monitored_hours is before horizon clipping and Observed_hours is after clipping. Zero duration is reported separately. Positive duration below H is partial and still eligible. An eligible event without a match is missed.

For onset f, match activations in [f-H, f). Process events by increasing onset, breaking equal-time ties by event ID. An already assigned episode cannot match a later event. Multiple distinct episodes may warn of one event. The earliest activation gives the greatest lead time and contributes once to mean event lead time. Precision excludes unevaluable episodes. Undefined ratios are left missing.

## Frozen replay and actual results

The replay loaded only timestamp, segment ID and six model-ready validation sensors, plus the processed validation timestamp column for assumed G. The 262,665 rows were scored with round-trip CSV parameters in order TP2, H1, DV_pressure, Reservoirs, Oil_temperature, Motor_current. The detector uses maximum absolute Z-score, strict exceedance of 3.1443386793426074, 30 seconds of persistence, 20 seconds maximum gap and a 24-hour warning horizon. No fitting, recalibration, training read, test observations or feature regeneration occurred.

The generated episode summaries were compared with all historical pre-classification columns, including times, segment and continuity IDs, counts, dominant sensors, scores and durations. All 50 agreed within the numeric comparison tolerances of 1e-12 relative and absolute. Historical statuses and expected metric values were not inputs to the new evaluator.

| Metric | Historical | Corrected |
|---|---:|---:|
| Documented events | 1 | 1 |
| Eligible / zero coverage / partial coverage | Not separately reported | 1 / 0 / 1 |
| Detected / missed | 1 / 0 | 1 / 0 |
| Event recall | 100% | 100% |
| Total episodes | 50 | 50 |
| Matched / unmatched / unevaluable | 1 / 48 / 1 | 1 / 49 / 0 |
| Episode precision | 2.040816% | 2.000000% |
| Mean lead time | 551 s | 551 s |
| Evaluable exposure in seconds | 2,578,043 | 2,652,559 |
| Evaluable days | 29.838461 | 30.700914 |
| Unmatched episodes per monitored day | 1.608662 | 1.596044 |

Historical seconds are recovered from historical days. Blank historical or delta cells in the CSV indicate metrics absent from the old metrics file. The findings agree with the Step 10.14 investigation. Only episode 50 changed status. Its horizon ends July 10 at 23:20:01, before both bounds. It is now unmatched. Exposure rose proportionally more than the unmatched count, so the daily rate decreased. Precision fell because the same single match is divided by 50 evaluable episodes instead of 49.

F3 had 86,394 of 86,400 seconds covered (99.993056%, partial). Episode 33 activated June 5 at 09:50:49, 9 minutes 11 seconds before onset. One validation event is insufficient for general reliability claims. Independent maintenance records could change G, eligibility and interpretation. No policy for a minimum positive coverage fraction beyond zero was introduced.

## Tests and environment

The installed Anaconda interpreter reported Python 3.13.5, pandas 2.2.3, NumPy 2.1.3 and Bottleneck 1.4.2 with pandas compute.use_bottleneck enabled. No dependency changes were made.

```powershell
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_evaluation.py -v
```

All 12 tests passed in 0.143 seconds on the final run.

| Synthetic test | Verified behavior |
|---|---|
| crossing | Horizon beyond B rejected |
| exclusive_boundary | Horizon equal to B rejected |
| ground_truth | Equality at G accepted and later horizon rejected |
| gap | 20 seconds accepted, 21 excluded |
| segment | Interval across a segment change excluded |
| partition | Events before start, at B or after B excluded |
| overlap | Earlier qualifying onset wins even with reversed input order |
| zero | Zero coverage counted separately with undefined recall |
| partial | Half-window coverage reported as 50% |
| statuses | Matched, unmatched and unevaluable activations distinguished |
| no_double_censoring | Last eligible activation and all ten monitored seconds retained |
| clipped_exposure | Either endpoint can limit exposure to 13 seconds |

Parsed all Python cells and validated notebook structure on a copy. The pre-existing missing-ID warning for cell 6 remains. Executed the six listed cells in a Python harness with display redirected to print. No full notebook execution or saved output refresh was performed.

## Git scope

Branch `feature/state-aware-anomaly-detection`. Step 10.15 adds 85 lines and removes one in Notebook 05 relative to Step 10.14, adds 117 lines in src/evaluate.py, and creates the tests, seven v2 files and this report. The cumulative tracked diff against HEAD includes previous work (notebook +201/-116, historical JSON +29/-1 from Step 10.14, evaluator +117). Earlier untracked audit, Step 10.14 report and parameter CSV were retained. Git diff --check passed with Windows line-ending advisories. No staging, commits, pushes or Step 11 changes.
