# Step 8 · Early-warning effectiveness

Check whether the time of the first match describes the duration of subsequent activity. Inputs are the [frozen alert rule](../../../../reports/failure_prediction/frozen_inference/v1/alert_policy.json), development episode records, [lead table](../../../../reports/model_evaluation/steps_01_08/v1/warning_lead_summary.csv) and [duration table](../../../../reports/model_evaluation/steps_01_08/v1/warning_duration_summary.csv).

## Timing contract

The raw run starts at the first strict exceedance. Qualification requires at least 30 continuous elapsed seconds. Activation occurs at the first observed qualifying timestamp. It is never backdated. A non-exceedance, missing score, segment change, gap over 20 seconds or fold reset breaks continuity. Last active time marks the final observed activation of a run. The first matched run may follow other raw exceedances. No row-level timeline was reconstructed.

For onset f and earliest matched activation a, lead is f − a in seconds, divided by 60 for minutes or 3,600 for hours. It must be positive and no longer than the horizon. Misses have missing lead. For each saved continuous episode, clip its activation-to-last-active span to the warning window. Sum those spans for total active time and take their maximum for longest duration. A single active reading contributes zero measured seconds. Observation counts are separate. All matched leads, bounds and supervised duration summaries reconciled.

## Cases

- Global matched F3 at 551 seconds of lead with 545 seconds of activity. IF-C led by 46,338 seconds with six matches, 595 active seconds in total and a longest stretch of 258 seconds. PCA-C led by 31,933 seconds with 89 active seconds and two zero-span matches.
- Every F2 forecast missed. For F3, RF-U-F2-1h-A began its first matched run at 09:50:19 on June 5. Activation at 09:50:49 preceded the 10:00 onset by 551 seconds. Five matches gave 318 total seconds and a longest stretch of 129 seconds. There were 278 unmatched episodes. The [last 60 positive rows](../../../../reports/failure_prediction/steps_10_12/v1/forest_blocks.csv) supplied 93.56% of AP. That concentration describes ranking, not a measured action window.
- RF-U-F2-24h-A led by 1,306.75 minutes with 25 matches, 287 total active seconds, a 49-second longest stretch and 40.10 unmatched episodes per monitored day. These are observations, not a diagnosis of machine behavior.

[Timing panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/08_timing.png) compare matched cases within each task. [Reliability panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/08_reliability.png) show how long lead coexists with short activity and high burden. The pooled display includes different horizons and supports no cross-horizon performance claim. There is no F2 lead to plot.

Persistence qualification is not maintenance action time. Earliest warning does not guarantee useful response time. Maintenance response requirements, inspection budgets, missed-failure costs, unnecessary-inspection costs and independent maintenance-log completeness remain unverified. No duration cutoff or industrial acceptance rule was added.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
