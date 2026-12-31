# 9 · Alert workload and observed warning

The 224 development rows keep four anomaly scenarios and both forecast supports separate. Published F4 summaries remain historical context in the original bundle. The count identity is total = matched + unmatched + unevaluable. Only the first two enter precision. Each covered onset contributes at most one detection. An unmatched alert lacks a documented match. Incomplete logs prevent adjudicating it as a physical false alarm.

For eligible seconds S, exposure D = S/86,400. With M matched and U unmatched episodes, precision = M/(M+U) and workload W = U/D. Event recall divides detected by covered onsets. Undefined ratios stay blank. Exposure excludes gaps and unusable intervals. Warning duration sums observed spans after qualification, clipped to the warning window. Longest duration takes the maximum uninterrupted span. A singleton can detect an event with zero measured span.

| Native F3 case | Matched | Unmatched/day | Lead min | Longest s |
|---|---:|---:|---:|---:|
| Global | 1 | 1.596 | 9.18 | 545 |
| State | 0 | 0.065 | — | 0 |
| IF-C | 6 | 3.542 | 772.30 | 258 |
| PCA-C | 3 | 1.509 | 532.22 | 89 |
| RF-U-F2-24h-A | 25 | 40.097 | 1,306.75 | 49 |

The forecast row serves a different objective. Its 1,231 unmatched episodes in 30.701 days imply 40.10, 200.48 or 400.97 review minutes/day at 1, 5 or 10 minutes each. These scenarios omit matched reviews and response travel. None represents observed cost or a capacity limit. RF-B-F1-1h-A had zero unmatched workload and missed F2.

[Workload panels](../../../../reports/model_evaluation/steps_09_15/v1/plots/09_workload.png) show how repeated episodes accumulate against one onset. [Counts and exposure](../../../../reports/model_evaluation/steps_09_15/v1/operational_workload.csv) reconcile against [review scenarios](../../../../reports/model_evaluation/steps_09_15/v1/maintenance_burden_scenarios.csv).
