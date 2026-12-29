# MachSense AI — Step 15 interview preparation

Answers use the frozen primary available population unless labeled otherwise. [Technical report](CODEX_STEP_15_COMPLETE_REPORT.md) · [Numerical results](reports/heldout_evaluation/diagnostic_threshold_comparison.csv) · [Warning evidence](reports/heldout_evaluation/warning_reliability_comparison.csv)

## 1. What exactly did the owner approve?

The owner authorized Global, IF-C and PCA-C against one SHA-256 identified protocol. The gate checked the raw and deterministic JSON bytes, Markdown fields, model artifacts, schemas and environment before access. The separate authorization record leaves the frozen protocol unchanged.

## 2. Was F4 historically unseen?

No. Notebooks 01 and 02 explored the complete dataset. The later observations were held out from recorded model fitting, threshold calibration and formal selection. Prior exposure could still influence project decisions, so I would describe the experiment as a frozen chronological evaluation with historical exploratory exposure.

## 3. How could future information enter a sensor model?

A centered rolling statistic can use readings after the prediction timestamp. A scaler fitted on future data also transfers information backward. We used the frozen transformations and existing causal feature provenance. Rebuilding the upstream pipeline would require separate verification.

## 4. Why keep labels out of scoring?

Even accidental label inclusion can inflate results. The harness projected the frozen sensor columns, computed all three score digests, then read labels separately and checked timestamp and segment equality. No detector received the evaluation target.

## 5. What is the difference between raw data availability and scoring coverage?

The processed test partition contained 372,979 timestamps. The model-ready input had 364,956 rows after upstream preparation. Global scored every model-ready row. Reporting that as continuous calendar coverage would ignore upstream exclusions and recording gaps.

## 6. How was the frozen Global score computed?

Subtract the training mean from each sensor and divide by its training standard deviation. The largest absolute standardized distance gives the score. The dominant sensor’s signed value retains direction. At the earliest Global match peak, DV_pressure dominated.

## 7. What does the Global threshold mean?

A score must strictly exceed 3.1443386793426074. Thirty test scores equaled that value, so none of those rows counted as raw alarms. The threshold measures deviation from the reference distribution and carries no calibrated failure probability.

## 8. Why do short tree paths indicate anomalies?

A small number of random splits can isolate a separated point. In the theoretical score 2 raised to −E[h]/c(n), a shorter mean path produces a larger value. The actual IF-C run used the original scikit-learn estimator and its negative score_samples output.

## 9. How did you preserve preprocessing for IF-C?

The gate verified all 30 ordered feature names and their hash. The original implementation checked finite inputs and converted valid values to float32. It returned unavailable scores in their original locations. IF-C scored 362,179 rows.

## 10. Why retain only eleven components for PCA-C?

Eleven was the previously frozen count in the trusted bundle. We verified that value and used the fitted scaler, PCA center and retained axes. Choosing a different count after viewing F4 would turn the evaluation into model development.

## 11. How are SPE and MSE related?

SPE sums the squared residuals across 30 standardized inputs. Dividing by 30 gives the primary PCA score. The harness checked that multiplying the score by 30 reproduced SPE at relative tolerance 1e−12. The mean MSE was about 0.05723.

## 12. Can T² rescue a missed warning?

The approved policy uses T² only for diagnostics. It sums squared projection coordinates divided by retained eigenvalues. It can reveal a large in-subspace deviation even if reconstruction error stays small. Combining it with MSE would change the frozen detector.

## 13. What did PCA contribution analysis show?

At the earliest matched peak Motor_current_rolling_std_5min contributed the largest squared residual. Contributions are squared standardized residuals divided by SPE for shares. A variable that reconstructs poorly may reflect several correlated processes. It cannot identify a physical root cause on its own.

## 14. How did missing temporal inputs affect evaluation?

The common mask excluded 2,777 rows, including 31 positive labels. Missing positions interrupted exposure and persistence. Filling or dropping them before run detection could create a spurious continuous warning and alter the event count.

## 15. Why did Global’s unmatched count change on common rows?

Global had 33 unmatched episodes on all available inputs and 14 on the three-model intersection. Applying the shared mask changes where it can accumulate 30 continuous seconds. Its nine matches survived, while some unmatched activity was removed or interrupted.

## 16. What is the distinction between validation calibration and test transfer?

Validation supplied primary cutoffs and diagnostic cutoffs under an alarm budget. All six stored numbers transferred unchanged. IF-C’s normal primary exceedance rate fell from about 1.0003% to 0.8564%. The original percentile did not ensure the same future rate.

## 17. Did the diagnostic thresholds balance the test alarm counts?

No. On common inputs the normal exceedance counts were 1,875 for Global, 2,621 for IF-C and 2,808 for PCA-C. Those unequal outcomes describe transfer. Matching them again would require adapting the experiment to test labels.

## 18. Which diagnostic outcome is easiest to overlook?

PCA-C produced two fewer unmatched episodes on available inputs under its diagnostic cutoff. Its earliest lead also fell from 22,096 to 5,996 seconds. Reporting workload alone would hide a loss of 16,100 seconds of original lead.

## 19. How do you calculate point precision and recall for IF-C?

IF-C had 589 true positives, 3,049 false positives and 5,565 false negatives. Precision is 589/3,638 or 16.19%. Recall is 589/6,154 or 9.57%. Both quantities describe individual rows before persistence.

## 20. How does ROC area handle ties?

ROC area credits a correctly ordered positive-negative pair with one and a tied pair with one half. PCA-C reached 0.8963 on available rows. That number describes ranking over score levels and does not determine the recall of the frozen cutoff.

## 21. Why compare average precision with prevalence?

AP averages precision over increments in recall. A positive fraction near 1.70% gives a useful baseline for an imbalanced period. PCA-C’s AP was 11.31%. This improvement over prevalence does not establish a reliable number of independent failures detected.

## 22. How do you handle undefined metrics?

Zero predicted positives makes precision undefined. A missed event has no matched lead. We retain missing values and guard denominators, including the validation baseline for relative changes. Reporting a zero-second lead for a miss would suggest a real activation at onset.

## 23. Why use elapsed time for persistence?

Sampling intervals varied around a 10-second median. The first qualifying observation must occur at least 30 seconds after the uninterrupted run starts. A gap over 20 seconds, an unavailable score, segment change or score at or below cutoff restarts qualification.

## 24. How does an episode differ from an alarmed row?

IF-C generated 3,638 raw alarmed readings. Of these 882 qualified as active readings across 166 episodes. One continuous episode can include many readings. Counting every alarmed row as a separate dispatch would overstate operator burden.

## 25. How can a qualifying episode last zero seconds?

A run can spend 30 seconds qualifying and then have exactly one active reading before it ends. Its first and last active timestamps coincide. PCA-C’s earliest warning had this property. The pre-activation run cannot be credited as operator-visible duration.

## 26. How did you derive B and G?

G was conditionally assumed to be the final original processed timestamp, 1 September 2020 at 03:59:50. B was the next nanosecond. This uses the source timestamp resolution and does not assert that the maintenance register is complete.

## 27. Why is double censoring a problem?

The final model-ready timestamp was already about a day before the original processed endpoint. Subtracting another horizon from it would discard eligible observations. All 364,956 model-ready timestamps satisfied t + 24 h < B and t + 24 h ≤ G.

## 28. How was monitored time computed?

Each same-block interval contributes its connected duration clipped to the evaluation bounds. No interval crosses a recording break. Global contributed 3,626,155 seconds and the temporal models 3,598,726 seconds. Dividing by 86,400 produces the monitored-day denominators.

## 29. What does partial F4 coverage imply?

Global observed 17 hours 1 minute 46 seconds of the 24-hour warning window. The temporal detectors observed 16 hours 56 minutes 39 seconds. A matched activation is real under the evaluation rule. The data cannot reveal what would have happened throughout unmonitored periods.

## 30. Why do 56 matches count as one detection?

The evaluator assigns each eligible activation to the earliest qualifying future event. All 56 IF-C matches belonged to F4. Distinct event recall was 1/1, while episode precision was 56/166 or 33.73%. These are different denominators.

## 31. Which model warned earliest and which stayed active longest?

IF-C warned 46,633 seconds ahead, but its first match lasted just 29 seconds after activation. Global warned 4,043 seconds ahead and its longest match lasted 297 seconds. The first and longest matched episodes need not coincide.

## 32. When could maintenance have confirmed one minute of Global activity?

The first Global activation was at 13:22:37. The first qualifying observation after one minute occurred at 13:23:46, leaving 3,974 seconds. Subtracting exactly 60 seconds from original lead would overstate the actual remaining time by nine seconds.

## 33. What happened under a two-minute descriptive filter?

Four Global matches and two PCA-C matches had observed spans of at least 120 seconds. IF-C had none. Global’s earliest actual confirmation left 2,923 seconds and PCA-C’s left 1,764 seconds. The retrospective bands did not modify the alert policy.

## 34. Why normalize workload by monitored exposure?

IF-C’s unmatched count increased from 108 on validation to 110 on test, while its daily rate fell from 3.542 to 2.641. The longer monitored period explains how these directions can coexist. Calendar days would include unobservable intervals.

## 35. What explains the difference between unmatched episodes and false alarms?

An unmatched episode has no eligible documented event in its horizon. It could coincide with an operating change, sensor problem or undocumented intervention. Without maintenance review, the 33 unmatched Global episodes establish investigation workload, not 33 proven physical false alarms.

## 36. How did you handle the denominator mismatch in reporting?

The initial export used historical common point coverage measured within the intersection. We retained it and recorded the issue. The aligned file divides validation common rows by 262,665 and test common rows by 364,956. The six corrected coverage rows do not change any threshold or match.

## 37. How did ranking generalize?

All three available-row ROC areas rose from below 0.41 on F3 validation to above 0.84 on F4 test. Their AP values also exceeded test prevalence. There was only one eligible failure per period, so changes in event type, coverage and operating mix remain possible explanations.

## 38. How would you reproduce this evaluation safely?

Verify the original protocol, environment, ordered inputs, helper sources and registered artifact hashes. Run synthetic tests before using the explicit replay path with a documented reason. A new directory preserves the initial run. Compare chronological score and decision hashes instead of expecting benchmark timings to match.

## 39. Do these results justify deployment?

No. All three matched the same partially observed event, with different workloads and warning spans. Batch measurements exclude streaming feature construction, alert delivery and maintenance response. Independent evidence, verified logs, useful lead requirements, safety review and operator acceptance remain necessary.

## 40. What happens if the team redesigns a detector using F4?

Those decisions would exploit test information. Any such redesign starts an exploratory development cycle requiring new independent evaluation evidence. The current three candidates, thresholds and negative diagnostic findings must remain in the original confirmatory record.
