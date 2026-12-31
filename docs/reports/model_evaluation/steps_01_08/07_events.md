# Step 7 · Documented events and episodes

Use [event detection](../../../../reports/failure_prediction/operational_evaluation/v1/event_detection.csv) and [event-level summaries](../../../../reports/model_evaluation/steps_01_08/v1/event_level_metrics.csv) to separate one failure from repeated alarms. The historical evaluator defines covered warning time through eligible intervals. Observed seconds divided by horizon seconds give coverage. A zero-coverage event stays separate from covered misses.

Event recall divides detected covered events by covered events. A second matching episode cannot add a second event. Episode precision divides matches by matches plus evaluable unmatched episodes. Unevaluable episodes are excluded. No evaluable episodes means undefined precision. Unmatched episodes per day use monitored seconds divided by 86,400. Maintenance records may omit real faults, so unmatched episodes are not confirmed physical false alarms.

## Transfer

The [matched matrix](../../../../reports/model_evaluation/steps_01_08/v1/event_detection_matrix.csv) aligns family, weight, features and horizon across folds. Native and common each have 48 configurations per event. F2 had 48 covered misses. F3 had 31 detections and 17 covered misses. No matched configuration detected both. There were no zero-coverage events in these development summaries. Twenty native configurations have undefined episode precision.

The [transfer panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/07_transfer.png) count runs on two unique events. On F3, LR detected 4 of 16, RF 13 of 16 and XGB 14 of 16. By horizon the counts were 7, 8, 6 and 10 of 12. For F2 the balanced temporal XGBoost runs had 1, 2 and 5 raw in-window exceedances at 1, 6 and 12 hours. None yielded a matched activation.

The [anomaly matrix](../../../../reports/model_evaluation/steps_01_08/v1/anomaly_event_matrix.csv) separately records Global, IF-C and PCA-C matching F3. Those targets and cutoffs differ from supervised forecasting. No ensemble or combined recall was evaluated. Event partitions and episode totals were checked against the saved evidence, including the distinction between misses and missing lead.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
