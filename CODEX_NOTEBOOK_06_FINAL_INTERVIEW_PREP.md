# MachSense AI · Notebook 06 · 46 interview questions

## Framing and temporal design

1. **What distinguishes predictive maintenance from ordinary classification?** A useful signal must arrive early enough, persist long enough and justify intervention. Correctly labeling many adjacent precursor rows may describe only one event.
2. **How much independent evidence did you have?** F1 and F2 entered training. F2 and F3 provided one evaluation outcome each. F2 appears in both roles. Millions of measurements do not create independent failures.
3. **What does RF-U-F2-1h-A mean?** Unweighted random forest, second chronological fold, one-hour forecast, six current inputs. That fold evaluates event F3. An event ID refers to a documented failure, whereas the fold token identifies a training history.
4. **What is a positive?** At t the nearest documented onset f must satisfy t < f ≤ t+H. The observation must be outside active failure with a mature, known outcome.
5. **Why insist on t+H < B?** B is an exclusive boundary. A training row whose horizon extends to the evaluation side could encode evaluation outcomes. For a midnight boundary, 23:00 is already too late for a one-hour forecast.
6. **What is G?** A historical endpoint based on sensor availability. The rule t+H ≤ G does not establish complete maintenance reporting. Real verification needs audited log coverage.
7. **Why avoid random splitting?** Adjacent rows share signals, sliding windows and the same onset. Random allocation would put near-duplicates and parts of one trajectory on both sides.
8. **Why avoid SMOTE?** Interpolating rows can create implausible sensor combinations disconnected from sequence and operating state. It cannot create an independent failure. We compared explicit weighting on unchanged histories.
9. **Why avoid reusing the 24-hour table?** Each horizon has its own maturity and exclusion pattern. Using the longest horizon would remove otherwise eligible short-horizon observations.
10. **Why compute histories before masking?** Removing rows first changes the meaning of six observations back. Compute against actual recorded history, then apply target and eligibility masks offline.

## Learning and ranking

11. **How were weights calculated?** On final training rows, LR and RF use N/(2N_c). XGBoost uses negatives/positives for the positive class. We applied one correction at a time.
12. **When does weighting help?** If the objective underemphasizes positive patterns, greater cost can redirect fitting. It may also amplify a single event, distort scores or increase workload. On F3 balanced raw one-hour RF missed while its unweighted counterpart activated.
13. **Why retain Logistic Regression?** It gives a relatively simple regularized reference. If complex models add limited transfer, the baseline makes that visible. Its coefficient signs were also unstable across histories.
14. **How is LR inference computed?** Use the training-only means and effective scales, then compute b + Σβⱼzⱼ via decision_function. Constant columns retain unit scale. No statistics are learned from incoming batches.
15. **What does cross-entropy penalize?** The loss −y log p−(1−y) log(1−p) penalizes confident errors. L2 adds a cost for large slopes. Neither guarantees calibrated future incidence.
16. **What does a forest split optimize?** Weighted Gini decrease. The parent impurity 1−Σp_c² is compared with the weighted sum of child impurities. Repeated values and correlated sensors affect split opportunities.
17. **Why can a forest saturate?** Large parts of a future regime can reach leaves containing no positive training examples. In the short-horizon F2 forests every positive scored zero. Most negatives tied there too.
18. **How does XGBoost differ?** It adds trees sequentially using gradients and Hessians of logistic loss. For unit weight these are p−y and p(1−p). The learning rate shrinks each update and regularization constrains leaf values.
19. **Why use the raw XGBoost margin?** It preserves score order without sigmoid saturation. Applying a sigmoid could create new ties and would change the score scale used by the frozen threshold.
20. **Why is a bounded score not calibrated?** Tree leaf shares depend on sample composition and weights. Calibration needs agreement between predicted frequencies and outcomes on independent future populations.
21. **Why defer optimization and calibration?** Two dependent evaluation events cannot sustain search, mapping and independent verification. A future design would separate inner chronological selection, calibration and untouched outer evaluation.
22. **How is AP measured with ties?** Sum precision multiplied by each recall increase, admitting entire tied groups. A constant score yields one step with precision equal to prevalence.
23. **What does ROC-AUC mean?** It estimates the chance a positive outranks a negative plus half the tie probability. It does not incorporate time order or the operating cost of a specific decision rule.
24. **How can high AP fail operationally?** Positive ranks may be scattered or concentrated very late. Twelve of 24 above-prevalence configurations missed their event under the frozen policy.
25. **Why distrust accuracy alone?** An always-negative baseline achieved roughly 96–99.9% accuracy while missing every covered event. Class imbalance makes correct negatives dominate the total.

## Thresholds, alerts and comparison

26. **Why training-only thresholds?** Using the outcomes under evaluation to set the cutoff would bias the assessment. Each frozen model has a different reference population and numerical scale.
27. **How is a 99th percentile interpolated?** Sort n scores. At r = 0.99(n−1), interpolate between floor(r) and ceil(r). For [0,1,2,3,4], the cutoff is 3.96 and one of five exceeds it.
28. **What happens to tied scores?** Equality is inactive. With 98 zeros and two ones the cutoff equals one, so no score exceeds it. Splitting the tie at random would change the policy.
29. **Why require elapsed persistence?** Thirty seconds can contain different numbers of rows. Observations at 0, 10, 30 seconds qualify at 30, while a 21-second interruption restarts the clock.
30. **Does persistence always reduce workload?** It removes short runs, but repeated interruptions can still produce many distinct episodes. The observed workload reached 40.10 unmatched episodes/day in one detecting configuration.
31. **What is monitored exposure?** Sum adjacent eligible same-block intervals up to the maturity cutoff and divide seconds by 86,400. Missing rows, segment changes and excessive gaps cannot be bridged.
32. **How are events matched?** A mature activation t qualifies for onset f if f−H ≤ t < f. Assign each activation once to its earliest eligible event. Count one hit per covered event even if several episodes match.
33. **What if coverage is zero?** Report the event separately. The primary recall denominator uses covered events. Partial observation remains visible so a miss is understood in context.
34. **How is episode precision different from point precision?** Episode precision counts matched episodes divided by all evaluable episodes. Point precision counts true-positive observations divided by positive decisions. Unmatched means no documented match.
35. **What is the difference between lead and duration?** Lead measures how early the first activation occurred. Duration requires adjacent active endpoints. The 1,306.75-minute RF lead on F3 coincided with a longest active span of just 49 seconds.
36. **What changed on common support?** Rebuilding continuity changed workload for 38 configurations. Detection and defined lead remained unchanged. Training populations were still different.
37. **Why avoid picking a winner from a Pareto frontier?** Nondominance expresses trade-offs for a particular population. A frontier can contain misses. No agreed costs, intervention duration or independent outcomes justified a final choice.

## Packaging and replay

38. **How did you serialize the models?** Existing LR and RF joblib files, fitted LR scalers and XGBoost UBJ files remain unchanged. A versioned registry points to their original paths and SHA-256 digests.
39. **Why verify before deserialization?** A pickle can execute code. Match trusted manifest, runtime and allowlisted path, then hash the actual bytes used for loading. A self-supplied hash cannot authenticate an untrusted artifact.
40. **What is the streaming feature state?** A bounded ordered history of seven TP2 and motor-current pairs plus stream timing and segment data. For samples 1 to 7, prior6 is 1, mean7 is 4 and delta6 is 6. The window is observation-based.
41. **What happens with missing signals?** Return unavailable score and null decisions, reset persistence and retain the missing position in history. Missing TP2 affects later windows. Missing H1 does not enter a temporal statistic.
42. **How do batch and online inference differ?** A batch can score all eligible feature rows at once. Streaming processes one arrival at a time. Both must update features and alerts in chronological order and preserve state across chunks. Independent streams need isolated sessions.
43. **How was parity verified?** For every frozen configuration, 36 synthetic observations ran as a whole, singly and in eight chunks. Discrete decisions and episode timing matched. The maximum single-versus-batch absolute score difference was 5.68×10⁻¹⁴.
44. **Is replay byte-identical?** Not universally. Of 288 warm batch repeats, 254 had identical scores. Parallel RF numerical variation reached 1.11×10⁻¹⁶. Threshold comparisons remained strict without rounding. Equality and near-cutoff tests matter separately.
45. **What could the archived traces reproduce?** All 96 native warning windows including 203 matched episodes. Full-fold continuity outside those windows and complete shared-support timelines are absent. We could not replay unmatched workload from score arrays alone.
46. **What would justify deployment?** Independently isolated periods or assets, complete maintenance records, owner-defined performance limits, shadow monitoring, delay and outage testing, signed review, incident response, rollback and safety assessment. No configuration warned on both development events. The evidence supports offline research only.
