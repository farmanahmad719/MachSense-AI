# Step 5 · Supervised ranking and contrasts

Verify every supervised configuration against the [frozen registry](../../../../reports/failure_prediction/frozen_inference/v1/model_registry.json), [ranking evidence](../../../../reports/failure_prediction/ranking_comparison/v1/comparison.csv), [threshold registry](../../../../reports/failure_prediction/operational_evaluation/v1/threshold_registry.json) and formal matrices.

Logistic regression uses b + Σ βⱼzⱼ. Random Forest uses the stored positive-class score. XGBoost uses the raw boosted margin. Larger ranks first. Magnitudes are family-specific and scores are uncalibrated. Feature A uses raw sensors and B includes temporal history. Weight U means unweighted and B means balanced. F1 and F2 in identifiers mean fold numbers, evaluating events F2 and F3 respectively.

## Matched comparisons

[Native](../../../../reports/model_evaluation/steps_01_08/v1/supervised_native_metrics.csv) and [common](../../../../reports/model_evaluation/steps_01_08/v1/supervised_common_metrics.csv) contain 96 unique IDs each. Saved thresholds use the approved training-normal 99th percentile. All repeated ranking, point, episode and formal comparison fields were checked on their own keys. Exactly 24 of 96 AP values exceeded prevalence in each support. Every 24-hour native ranking was below prevalence. The least negative lift there was −0.002554.

The [768 historical comparisons](../../../../reports/model_evaluation/steps_01_08/v1/paired_comparisons.csv) preserve right minus left. Relative change divides by a positive left reference only. For AP, multiplying the absolute difference by 100 gives percentage points. Multiplying relative change by 100 gives percent. The historical weight contrast runs U minus B. The added reverse AP column reads balanced minus unweighted.

There are 64 comparisons per family pair, 96 weight, 96 feature, 96 fold and 288 horizon contrasts. Only 336 share evaluation rows. The remaining 432 are contextual, including all cross-fold and cross-horizon contrasts. No horizon intersection, causal interpretation or significance test is implied.

[Native heatmaps](../../../../reports/model_evaluation/steps_01_08/v1/plots/05_ranking_native.png) and [common heatmaps](../../../../reports/model_evaluation/steps_01_08/v1/plots/05_ranking_common.png) average four configurations per family, event and horizon. [Contrasts](../../../../reports/model_evaluation/steps_01_08/v1/plots/05_contrasts.png) show the workload alongside ranking and feature availability. Native availability was 100% for A and at least 99.845% for B. Averaging runs gives no additional independent events.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
