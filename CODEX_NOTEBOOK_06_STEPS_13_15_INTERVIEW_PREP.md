# MachSense AI · Notebook 06 · Steps 13–15 interview preparation

## Worked examples

The following toy examples illustrate the rules. Measured results appear separately in the questions.

**Interpolation.** Let the sorted documented-normal training scores be −2, 0, 1, 1, 5. At q = 0.99 the zero-based position is 3.96. The cutoff is 1 + 0.96(5−1) = 4.84. One of five scores exceeds it, a 20% point rate. For 98 zeros and two ones, positions 98 and 99 are both one. Strict exceedance gives zero points. Linear interpolation does not split a tie.

**Persistence.** At seconds 0, 10, 30 and 40 all scores exceed the cutoff. The 20-second gap is allowed, so the first activation is at 30. If the next row is unavailable, the last active timestamp is 40. Observed active duration is ten seconds. With onset at 80 and H = 60, activation falls in [20,80). Lead is 50 seconds. The 50 seconds do not imply uninterrupted warning.

**Exposure.** Timestamps 0, 10, 20, 55, 65 share a segment. The 35-second gap breaks continuity. With maturity cutoff 60, exposure is 10 + 10 + 5 = 25 seconds when clipping these given intervals. If the row at 20 were unavailable, remove its incident intervals before clipping. Never join remaining rows across an omitted observation.

**Event accounting.** Two covered failures and one zero-coverage failure have three evaluable episodes. Two episodes match the same covered event. Recall is 1/2, episode precision is 2/3 and the second covered event is missed. One episode in four monitored days remains unmatched, giving 0.25 per monitored day. The zero-coverage event is listed separately.

**Pareto comparison.** In one identical population, A and B both detect and have the same AP lift. A has 90 sustained seconds at two unmatched episodes/day. B has 60 seconds at three/day. A dominates B on the primary objectives. A third candidate at 100 seconds and four/day trades duration for workload. No scalar preference follows.

## 38 interview questions and answers

### Design and leakage

1. **Why freeze thresholds before examining evaluation scores operationally?** Otherwise workload and detection outcomes could influence the chosen rule. Existing development knowledge still limits independence even after a new freeze.
2. **Which scores enter the reference?** Only finite scores of eligible training rows with the horizon-specific documented target zero. A reference row can be negative at one hour and positive at 24 hours.
3. **Why use a separate reference for each configuration?** The fitted function, training history, valid population, score scale and class weights can differ. A shared numeric threshold would have inconsistent meaning.
4. **How is the percentile computed?** For r = q(n−1), i = floor(r), j = ceil(r), use T = sᵢ + (r−i)(sⱼ−sᵢ) on sorted scores. Record q, interpolation, full precision and strict direction.
5. **Why does a 99th percentile fail to guarantee 1%?** The empirical distribution is discrete. With strict exceedance, possible rates jump by entire score groups. The observed training range was 0.2181–1.0001%.
6. **What happens at equality?** The raw state is inactive. Equality also terminates an existing exceedance run.
7. **How does finite zero differ from missing?** Zero participates in ordering and comparison. Missing is unavailable and resets continuity. A negative cutoff can make zero an exceedance.
8. **Why abstain on an empty reference?** No order statistic exists. Borrowing a cutoff would silently change the experiment.
9. **Why use original training scores despite optimism?** This is the declared research policy. In-sample tree predictions can be optimistic and the realized training rate cannot predict the evaluation workload.
10. **Why compute features before masks?** Removing excluded records first changes temporal offsets and can manufacture continuity. Build by fold side with segment and gap resets, then mask.

### Ranking and classification

11. **What do the three supervised scores represent?** LR uses a signed linear decision after frozen training scaling, RF averages positive leaf shares and XGBoost returns the raw boosted margin.
12. **Why is an anomaly score not a failure probability?** It measures deviation from a reference distribution. There is no inherent mapping to documented failure incidence over a specified horizon.
13. **Do weighted RF values in [0,1] represent calibrated risk?** No. Costs alter splitting and leaf composition. A probability claim requires independent reliability evidence.
14. **How does AP handle ties?** AP = Σₖ (Rₖ−Rₖ₋₁)Pₖ over distinct score groups. All members of each tie enter together.
15. **What does ROC area summarize?** P(S₊ > S₋) + 0.5P(S₊ = S₋) for a random positive-negative pair. It omits time order, persistence and staffing.
16. **Why is prevalence the constant-score AP?** All rows enter one group. Recall rises from zero to one at precision equal to the positive share. Constant-score ROC area is 0.5 with both classes.
17. **How do point metrics differ?** Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN). They count observations before persistence.
18. **Why is accuracy insufficient?** Accuracy = (TP+TN)/N. In RF-U-F2-1h-A, 96.97% accuracy coincided with only 1.07% point precision. An always-negative classifier can have high accuracy and miss every event.
19. **How is balanced accuracy computed?** Average sensitivity and specificity with equal weight. Undefined class denominators remain unavailable.
20. **How can ranking and warnings disagree?** High AP can come from isolated late positives. Frequent exceedances may also hit a long window by coincidence. Twelve above-prevalence runs missed and 19 below-prevalence runs detected.

### Time and episodes

21. **Why elapsed time instead of row count?** Cadence varies. Four rows do not necessarily imply 30 seconds. Check adjacent gaps and elapsed time separately.
22. **Why no activation backdating?** The persistence condition becomes knowable only at the first qualifying observed timestamp. Crediting the run start exaggerates lead.
23. **What breaks a stream?** Non-exceedance, unavailable score, segment change, gap above 20 seconds or fold boundary. The current valid exceedance can start a new run after a break.
24. **Can a valid episode last zero seconds?** Yes. A single active observation confirms activation without a second active endpoint. Seven native detections had no measured sustained interval.
25. **What is horizon censoring?** For a row at t require t+H < B and t+H ≤ G. B is the exclusive boundary and G is the inclusive coverage limit. Here G is only a sensor-derived proxy.
26. **How is exposure computed?** Sum max(0,min(b,B−H,G−H)−a) for valid adjacent intervals (a,b]. Divide summed seconds by 86,400. Avoid wall-clock denominators across outages.
27. **What is warning coverage?** Eligible monitored seconds intersecting [f−H,f) divided by H in seconds. Report partial and zero coverage separately.
28. **How do overlapping windows work?** Each mature activation can match only the earliest eligible onset with t < f ≤ t+H. An event can have several matched episodes but contributes one recall hit.
29. **What is episode precision?** Matched / (matched + unmatched evaluable episodes). Zero evaluable episodes means undefined. An unmatched episode may reflect incomplete logs or intervention.
30. **How does lead differ from sustained duration?** Lead = onset minus earliest qualifying activation. Duration sums valid consecutive active endpoints clipped to the window. Longest span describes the largest uninterrupted overlap.
31. **Did the strong F3 one-hour forests warn?** Both unweighted variants did. Raw A led by 9.18 minutes and temporal B by 16.62 minutes. Longest active spans were 129 and 89 seconds. Neither warned on F2.
32. **Why rebuild common-support episodes?** Removing one row can break a run or delay activation. Filtering completed episodes cannot reconstruct those changes. Shared support changed 38 workloads.

### Comparison and release

33. **What makes a paired comparison fair?** Hold all other grid coordinates fixed. Align evaluation rows within the same fold and horizon. Shared rows cannot equalize training histories or class weights.
34. **What is Pareto dominance?** After orienting all objectives consistently, A must be at least as good everywhere and better somewhere. A miss has undefined lead, so conditional lead comparisons require detections.
35. **Why are these folds dependent?** F2 is first an outcome and later training history. The second fold also changes the evaluation event, confounding training growth with event differences.
36. **Can thousands of positives support a precise reliability interval?** Adjacent rows often describe the same precursor. Event outcomes or higher-level asset clusters are the relevant replication units. Independent trials and adequate clusters are prerequisites.
37. **Why leave the chronological holdout locked?** Earlier EDA and anomaly work exposed information about the broader record. Their permission does not transfer. Independent evidence needs separate access and an isolated future cohort.
38. **What would justify industrial deployment?** Owner-approved response times, workload and cost limits, verified logs, robust streaming and outage handling, independent prospective evidence, operator trials, rollback and safety approval. The current ceiling is reproducible offline research.
