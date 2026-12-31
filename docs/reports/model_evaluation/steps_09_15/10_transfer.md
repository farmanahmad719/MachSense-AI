# 10 · Transfer across chronological folds

Fold 1 uses F1 history through April 30, 2020 and evaluates F2 from May 1 to June 1. Fold 2 includes F1 and F2 through May 31 and evaluates F3 from June 1 to July 11. Right endpoints are exclusive. The F2 token in RF-U-F2-1h-B denotes training fold 2. Its evaluation event is F3.

Within each support, pair on algorithm, horizon, feature set, weighting and corresponding population definition. Actual dates and observations change. Each difference equals fold 2 minus fold 1. Local prevalence π = scored positives / scored rows. Lift = AP − π and ratio = AP/π when π > 0. Missing either detection makes a lead difference undefined. All lead differences are missing.

| Common horizon (h) | Mean F2 lift | Mean F3 lift | F3 hits / 12 |
|---:|---:|---:|---:|
| 1 | −0.000121 | 0.020254 | 7 |
| 6 | −0.000605 | 0.000013 | 8 |
| 12 | −0.001335 | −0.004616 | 6 |
| 24 | −0.013569 | −0.005008 | 10 |

F2 had zero hits. On common support mean workload rose by 18.093 episodes/day across matched pairs. Native prevalence ranged from 0.173% to 3.675% for F2 and 0.135% to 3.323% for F3. RF-U-F2-1h-B had 1.00% training-normal exceedance versus 9.59% evaluation-normal exceedance. The [earlier timing analysis](../steps_01_08/08_warnings.md) attributes 93.56% of RF-U-F2-1h-A AP to the final 60 positive rows.

Extra training history, warm-up losses, changed prevalence and a different event co-occur. Concentration near onset is compatible with a localized signature. Operating regime, recovery contamination and causal drift remain unverified. The [48 pairs](../../../../reports/model_evaluation/steps_09_15/v1/transfer_stability.csv) reuse just two evaluation events. [Detailed differences](../../../../reports/model_evaluation/steps_09_15/v1/generalization_comparison.csv) include ranking, point, event, exposure and timing fields. The [transfer panels](../../../../reports/model_evaluation/steps_09_15/v1/plots/10_transfer.png) show the short-horizon gain and closely overlapping workload changes.
