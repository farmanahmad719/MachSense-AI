# Step 3 · Analytical and anomaly references

Compare each result with a reference that has the same evaluation denominator. Inputs include the [analytical Step 6 results](../../../../reports/failure_prediction/steps_04_06/v1/naive_baseline_comparison.csv), [normal reference statistics](../../../../reports/statistical_baseline/baseline_parameters.csv) and [model registry](../../../../reports/model_comparison/model_registry.json).

## Forecast references

The constant score is training positives divided by the training population. With two evaluation classes every pair ties, so ROC area is 0.5 and AP equals scored evaluation prevalence. The [baseline table](../../../../reports/model_evaluation/steps_01_08/v1/baseline_comparison.csv) uses each actual training population and the appropriate support for AP. AP lift is model AP minus local prevalence. AP ratio divides by local prevalence only when positive.

Always negative yields TP = FP = 0, FN = positives and TN = negatives. With both classes, recall and F1 are zero, specificity is one and balanced accuracy is 0.5. Precision is undefined. Accuracy equals one minus prevalence. Zero episodes give zero detections and unmatched workload at positive exposure. Lead and episode precision are undefined.

The [reference panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/03_baselines.png) show the diagonal where ranking adds no lift. On native Fold 1, one hour, A, the constant is 0.04690%, AP is 0.17274% and always-negative accuracy is 99.82726% with zero event recall. Native and common references are separate. All 192 AP lifts and ratios were checked against stored values.

## Detector reference

Global uses zⱼ = (xⱼ − μⱼ)/σⱼ and the maximum absolute z across six sensors. The frozen normal reference contains 824,754 rows. The primary strict cutoff is 3.1443386793426074. Persistent activation requires 30 elapsed seconds with gaps at most 20 seconds. [Common comparison](../../../../reports/model_evaluation/steps_01_08/v1/plots/03_reference.png) shows Global AP and workload as separate horizontal guides. The common workload is 1.345 unmatched episodes per monitored day compared with 1.596 natively. The forecast constant does not define an anomaly alarm.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
