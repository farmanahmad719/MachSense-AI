# Historical notes from 05_anomaly_detection

# MachSense AI — Anomaly Detection

## Objective

Develop an anomaly detection system using engineered
industrial sensor features to identify abnormal machine
behaviour while minimizing false alarms.

## Methodology

- Temporal data validation
- Statistical anomaly detection
- Operating-state-aware analysis
- Isolation Forest
- Anomaly threshold calibration
- Event-level validation
- Model persistence and auditing

## 9. Industrial Alert Persistence and Episode Detection

Convert observation-level anomaly scores into persistent
alert episodes while respecting temporal segment boundaries.

## 9.8 Industrial Alert Episode Grouping

Group consecutive persistent alerts into operational
episodes while respecting continuity boundaries.

This reduces repeated notifications and enables
episode-level maintenance evaluation.

## 11.1 - State-aware statistical anomaly detection

**Step 11 replay.** Run only cells 1, 3, 135, 165 and 178 (zero-based) before this section. Those cells import libraries, resolve paths and define the frozen scoring and alert functions. Keep historical writers off. All operational estimates assume documented-event coverage.

We compare $A_t=\max_j |z_{tj}|$ across the same six sensors $j$ at timestamp $t$. A running compressor can draw more current than an idle one. Changing the reference by mode might explain harmless variation, or hide degradation. Freeze support, timing and quantile before looking at outcomes. Read v2 settings and reject drift. This controlled comparison keeps detection rules fixed, although float64 state fitting differs from historical float32. Interview concept: a fixed percentile controls nominal point exceedance, not episode frequency.

**Recorded validation finding.** Benchmark v2 covers 262,665 validation rows. One event limits generalization. Run the code below before relying on these recorded validation notes for a new data version.

## 11.2 - Chronological projections

Read two Parquet projections, each with $6+6+4=16$ columns. Check unique increasing timestamps, nondecreasing segments, gaps, labels and memory. Sum deep column bytes to estimate resident table size, excluding scratch arrays. Compare counts to the existing manifest. A backwards clock or a gap inside a segment compromises persistence. Split ordering prevents future rows entering training but cannot prove sensor quality. Interview concept: column projection saves decoding and RAM.

**Recorded validation finding.** Observed 838,521 training and 262,665 validation rows. One within-segment training gap ends just after F2. The gap rule remains essential after filtering active failures.

## 11.3 - Digital quality before casting

For bit $b$, accept only $b\in\{0,1\}$. A row is invalid if any bit fails. Separate missing, infinite and other invalid values before integer conversion, including fractional readings. A broken switch must not invent a valid machine mode. Keep these rows for fallback. Dtype differences are flags, not evidence of faults. These vectorized checks use no labels or future data. Interview concept: validate the domain before a lossy cast.

**Recorded validation finding.** All 12 split-by-sensor checks found zero missing, infinite or nonbinary readings. Invalid-bit handling still matters for live telemetry.

## 11.4 - Reconstruct the six-bit state

Compute $s=\sum_{k=0}^5 b_k2^{5-k}$ in Notebook 04 order. Map codes 0–63 to six-character categories so leading zeros survive. Verify evenly spaced valid rows against string concatenation. Plot counts on a log axis for rare modes and percentage-point changes $100(p_v-p_t)$ for drift, where $p$ is the fraction of all rows in a split. Missing states have no valid code. Changing mode mix does not establish degradation. Validation frequencies never decide support. Interview concept: a binary key is categorical, not an ordered risk score.

**Recorded validation finding.** The distribution chart shows 101101 falling by 6.12 percentage points and 011001 rising by 5.49. Three rows in 111000 are new to validation.

## 11.5 - Normal reference support

Select finite six-sensor rows with both labels zero, then require a valid digital key. For state $s$, $N_s$ counts these rows and $p_s=N_s/\sum N_s$. Require $N_s\ge1000$ before using its local model. Compare with the earlier saved training counts. A log bar crossing the dashed line indicates support. Count distinct segments to reveal concentrated regimes. Adjacent readings are correlated, so a thousand samples need not mean a thousand independent cycles. Label filtering is retrospective and never used in production scoring. Interview concept: effective sample size.

**Recorded validation finding.** Five bars meet support. All 824,754 global reference rows have valid keys. All count differences against Notebook 04 are zero. State 000000 spans just five segments.

## 11.6 - Fit frozen reference statistics

Compute $\mu_{sj}=\sum x_{ij}/N_s$ and $\sigma_{sj}=\sqrt{\sum(x_{ij}-\mu_{sj})^2/N_s}$ over eligible rows $i$ of mode $s$ and analog channel $j$. Float64 grouped moments avoid much float32 accumulation error. Empty groups have undefined parameters. Small groups are descriptive only. Compare supported means and variability by column, with annotations in source units. Pressure and current may change together with valve or motor activity. The earlier median and sample standard deviation answer a different question. Do not pool validation into these estimates. Interview concept: population versus sample variance and numerical stability.

**Recorded validation finding.** The heatmaps show TP2 near zero in 101101 but about 8.72 bar in 010001. DV_pressure spread differs by over 30 times between these states. This changes the size of a standardized deviation.

## 11.7 - Global fallback

Load ordered global parameters from CSV with round-trip parsing. A local channel is usable only with support, finite center and finite $\sigma>10^{-6}$. Compile a read-only 65-row lookup including an invalid-bit row. For each rejected channel select its original global pair. Missing or rare modes therefore retain monitoring, though a global reference may misrepresent that regime. Invalid analog rows cannot be scored. No new global fitting or arbitrary scale floor is allowed. Inspect rejected counts before scoring. Interview concept: deterministic backoff under sparse data.

**Recorded validation finding.** All 30 supported pairs pass the scale check. The other 354 entries include absent states. Their descriptive values cannot be used as local references.

## 11.8 - Label-free inference

Gather the stored center and scale for each state, then compute $z_{tj}=(x_{tj}-\mu_{sj})/\sigma_{sj}$. Return $A_t=\max_j|z_{tj}|$, the first maximizing channel and its signed deviation. Sign distinguishes high from low pressure. Ties follow sensor order. A large value may reflect small conditional spread rather than a fault. Score splits independently with no labels, retaining six float64 columns. Histograms show the tail and boxplots show mode differences. Summaries count fallback channels even for rare states. Interview concept: frozen transformations versus online adaptation.

**Recorded validation finding.** The histogram shows a longer validation upper tail at the 99th percentile (11.58 versus 3.10). Boxplots show 000000 centered at 11.58 despite a full validation median of 1.31. All 1,513 validation fallback rows use six global channels.

## 11.9 - Correctness and temporal causality

For frozen parameters require $S(X_{1:k})=S(X_{1:n})_{1:k}$ for any prefix ending at $k\le n$. Synthetic rows isolate encoding, estimator arithmetic, bad readings and fallback. Run both suites before calibration and compare a real prefix. A failing test blocks later cells. These checks detect future dependence during scoring but cannot prove completeness of historical labels. Small synthetic inputs give independent expectations without large allocations. Interview concept: invariance testing.

**Recorded validation finding.** 26 detector tests and 12 evaluation tests passed. The first 4,096 validation rows matched the full-run prefix. The model was fixed before either call.

## 11.10 - Empirical calibration

Use only finite normal validation scores with both labels zero. For percentile $q$, sort scores and linearly interpolate at $(n-1)q$ for $n$ observations. Count ties separately because $A>Q_q$ excludes equality. Freeze $q=0.99$ before inspecting pre-failure results. The curve shows tail sensitivity. The histogram shows where the primary cutoff falls. Validation is reused for development, so the observed exceedance is not an independent future estimate. Interview concept: empirical quantiles under ties.

**Recorded validation finding.** The curve reaches the same score at the 99th and 99.5th percentiles. All 3,711 normal ties are TP2 in state 000000. The strict comparison leaves only 478 normal rows above threshold.

## 11.11 - Point-level early warning

Compare each finite score to its threshold before persistence. The target is a documented onset within 24 hours, excluding active failures. For true/false positives and negatives, precision $P=TP/(TP+FP)$, recall $R=TP/(TP+FN)$, specificity $S=TN/(TN+FP)$, balanced accuracy $(R+S)/2$ and $F_1=2TP/(2TP+FP+FN)$. Undefined ratios remain missing. Rank metrics need both classes. ROC plots recall against false positive rate. Precision-recall uses prevalence as a random ranking reference. Average precision weights precision by recall increments. One failure generates many correlated positives. Diagnostic thresholds do not select a winner. Interview concept: class imbalance versus alarm burden.

**Recorded validation finding.** The ROC area is 0.454 and average precision 0.0281 falls below prevalence 0.0332. The class histograms overlap. Only 21 of 8,716 positive rows exceed the primary cutoff. Diagnostic sensitivity does not justify changing it after seeing F3.

## 11.12 - From exceedances to persistent episodes

A raw exceedance becomes active when $t-t_0\ge30$ seconds within an uninterrupted run beginning at $t_0$. A segment change, gap over 20 seconds or unscorable row breaks continuity. A normal switch transition does not. Apply the existing functions to all rows, keeping invalid rows until block creation. Summarize active intervals, state composition and fallback. A single active sample has zero elapsed duration. The chart contrasts raw and active counts and plots episode peaks against elapsed active duration. Interview concept: persistence trades transient suppression against activation delay.

**Recorded validation finding.** The persistence plot shows 499 raw rows reduced to 43 active rows in two episodes lasting 49 and 357 seconds. Both episodes use global fallback exclusively.

## 11.13 - Documented-event evaluation

Use the corrected evaluator with the saved exclusive split boundary $B$, assumed ground-truth endpoint $G$ and horizon $H$. Eligibility requires $t+H<B$ and $t+H\le G$. Each continuous interval contributes $\max(0,\min(b,B-H,G-H)-a)$ seconds. Use block IDs as segments after removing unscorable rows to avoid bridging gaps. Match activation in $[f-H,f)$ to the earliest qualifying onset $f$. Zero eligible coverage is separate from a miss. Partial windows still count. Compare unmatched burden per monitored day, not per calendar day. A warning timeline relates deviations to switch changes. Only documented outcomes are available. Interview concept: censoring and exposure denominators.

**Recorded validation finding.** The timeline shows isolated earlier spikes but no sustained warning. In the last 30 minutes, 18 state changes and repeated DV_pressure dominance produced no state-aware exceedances. The six missing warning seconds leave partial coverage of 99.993%.

## 11.14 - Compare against the corrected global benchmark

Read v2 operational metrics and replay only the global point scores on identical observations. For a metric $m$, report $\Delta=m_s-m_g$ and $100\Delta/m_g$ when the denominator is meaningful. Undefined lead time is not zero. A common finite mask avoids selection bias, and exposure coverage uses v2 monitored seconds as denominator. Measure elapsed scoring costs separately, including state diagnostics. Compare modes, ties, switching and dominant channels around F3 without retuning. A lower burden need not indicate better discrimination. Interview concept: conditional normalization can remove signal as well as nuisance variation.

**Recorded validation finding.** The comparison chart shows fewer unmatched episodes (49 to 2) alongside a missed event and undefined state-aware lead time. The global alert fired 551 seconds early. At its activation local normalization reduced the DV_pressure score from 5.47 to 1.85. Mixed performance with deterioration in the primary warning objective. No model selection follows.

## 11.15 - Serialization and replay audit

Save immutable sensor order, training evidence, fallback values, selected threshold and v2 policy. Round-trip decimal text at 17 significant digits. For each validation score compare $e_t=|A_t-\hat A_t|$ to $10^{-12}(1+|A_t|)$ with identical missingness. Compare decisions, state flags and dominant sensors exactly because a tiny rounding change at a tie could change an alarm. Load the artifact without fitting, future rows or labels. A full replay tests portability on this runtime, not reliability under new operating conditions. Interview concept: prediction parity versus parameter equality.

**Recorded validation finding.** Across 262,665 validation rows the largest absolute score and signed Z differences were both zero. All support, fallback, dominant-sensor and threshold decisions matched. This validates replay only for the tested data and environment.

## 12.1 - Isolation Forest — multivariate early warning

**Step 12.** Run cells 1, 3, 135, 165 and 178 (zero-based) for imports, canonical paths, frozen Z scoring and alert definitions. Then run this section only. The helper below imports two prior function definitions without executing their experiments.

For each observation $x$, random trees select a varying feature and split between its observed extremes. A sparse pressure–current combination can reach a small leaf quickly even when neither reading is extreme alone. Unlike maximum standardized distance, a partition tests combinations through successive splits. The forest requires no failure target to construct these partitions. Reference filtering and calibration do use historical labels.

The original score is $s(x,\psi)=2^{-E[h(x)]/c(\psi)}$. Here $\psi$ is the number sampled per tree, $h$ is the path depth plus a residual leaf adjustment, and $E$ averages over trees. The unsuccessful binary-search-tree search length is $c(n)=2H_{n-1}-2(n-1)/n$ for $n>2$, with $H_k=\sum_{i=1}^k1/i$, $c(1)=0$ and $c(2)=1$. Short paths give high scores. A path equal to the normalizer gives 0.5. Scikit-learn approximates the harmonic term for larger leaves. Its score_samples is lower for unusual inputs. decision_function subtracts offset_ and predict emits +1 or −1. We use $A=-\mathrm{score\_samples}$ and a separate empirical cutoff. A rare compressor mode need not precede failure. Interview topic: ranking versus calibrated probability.

**Observed validation results.** All three forests ranked warning rows below random ordering on average (ROC areas 0.340–0.383 on their available populations). Short isolation paths did not reliably separate impending failures.

## 12.2 - Freeze the controlled designs

A tests six raw analog readings. B adds six current binary switches as separate axes, avoiding an artificial ordinal distance. C adds short causal histories. Check registry membership, actual schemas and prior temporal audit before reading values. Choose six-observation changes and lags for recent shifts, one-minute means for level, five-minute spread and median residual for volatility and robust displacement, and span-30 EMA residuals for drift. These are available at the current sample. A lag of six samples is not always 60 seconds. Notebook 04 computes changes relative to past values, segment-local trailing windows and recursive EWM. Require at least 95% finite normal training rows, nonconstant values and $|r|<0.95$ with previously retained inputs on a deterministic training sample. Greedy ordering favors raw sensors first. This limits redundant split opportunities, but linear correlation cannot detect all interactions. Validation outcomes never participate. Interview topic: controlling the feature representation.

**Observed validation results.** The final dimensions are 6, 12 and 30. Only C requires history. Its wider representation can shift split opportunities toward repeatedly represented channels.

## 12.3 - Projected data and training-only feature audit

Read the training projection and construct the audit before validation. For candidate $j$, availability is finite training count divided by eligible six-channel training count. Compute pairwise Pearson correlation on up to 20,000 eligible rows with seed 42. Missing evidence is not a zero reading. Retain only verified features and save ordered schemas. The split audit checks timestamps, segment monotonicity, domain and memory. A filtered failure interval may cause an intra-segment gap. Preserve that boundary. Validation summaries are descriptive only. Interview topic: projection pushdown and leakage-safe selection.

**Observed validation results.** The registry and schema supplied 31 reviewed temporal candidates. Training correlation removed seven. No digital input was invalid. One within-segment training gap still required the independent gap rule.

## 12.4 - Normal populations and input representation

The reference indicator is $I_i=1$ only if both historical labels equal zero and every selected input is valid. B additionally requires exact binary switch values. A and C do not require switch availability. Fit only on the ordered float32 feature matrix. Metadata is retained outside that matrix. Report $\sum I_i/N$ and distinct segment counts. Median replacement values for later diagnostics are frozen here. Positive affine rescaling preserves ideal uniform split geometry. Nonlinear transformations, near-constant float32 values and duplicated features can change it. Avoid unnecessary scaling. Label-informed selection can still include undocumented faults. Interview topic: novelty detection versus unsupervised estimator training.

**Observed validation results.** A and B used 824,754 eligible rows across 189 segments. C used 818,991 across 164. Its missing-history rule changes the reference population as well as the features.

## 12.5 - Resource preflight

For $N$ eligible rows and $d$ columns, float32 payload is $4Nd$ bytes. Estimate split visits as $NT\lceil\log_2\psi\rceil$ for $T$ trees, an upper bound on traversal depth excluding overhead. Each tree samples 1,024 rows from the entire eligible population without replacement. Never pre-truncate the reference. Sequential model calls limit temporary copies. A coarse memory guard leaves space for inputs, scoring buffers and workers. Available memory fluctuates. Interview topic: per-tree versus population sampling.

**Observed validation results.** The largest dense fit payload was 98,278,920 bytes. The available headroom allowed the full planned reference and two jobs.

## 12.6 - Fit independently and freeze

Use 200 trees to average split randomness at a linear compute cost. With $\psi=1024$, the depth cap is $\lceil\log_2\psi\rceil=10$. A leaf holding $m$ rows adds $c(m)$ to the depth. max_features=1.0 makes every column available per tree, while nodes try a random feature and split. Duplicated or irrelevant variables can divert splits. bootstrap=False avoids duplicate sampled rows within a tree. contamination='auto' sets the library offset, not a measured failure rate. Seed 42 controls randomness. Two jobs limit parallel fitting pressure. Fit separate estimators on training matrices only. The displayed top of tree zero in A illustrates partitions and row counts, not ensemble explanations. Interview topic: isolation depth versus supervised impurity.

**Observed validation results.** Each forest contains 200 trees with a 1,024-row subsample. The diagram shows only the top splits of one tree. Inspect the sample counts below each split to see how quickly a branch becomes sparse.

## 12.7 - Independent frozen inference

Use $A(x)=-\text{score_samples}(x)$ on valid ordered inputs and scatter results back onto the original timestamps. Missing scores retain a status. Labels are attached only later. Compare training and validation histograms, empirical CDF $F(a)=\#(A\le a)/n$, boxplots and digital mode summaries. Long tails may represent operating mix rather than fault onset. Report each distribution separately because scores across forests are not a common probability scale. Explicitly count unavailable rows. Interview topic: numerical score orientation and distribution shift.

**Observed validation results.** All validation rows received scores in A and B. C retained 260,842. Median validation scores rose relative to training in every forest. The ECDF shows that a shift of the center need not imply the same change at P99. State boxes include sparse groups and omit outlier markers.

## 12.8 - Correctness and causality gates

Require frozen output $S(X_{1:k})=S(X)_{1:k}$ on a real prefix of length $k=4096$. Test synthetic isolated populations by comparing medians, not demanding perfect separation. Exercise schema order, invalid inputs, label isolation, strict decisions, deterministic trees, joblib round trips and tie handling. Run previous regression suites before calibration. Small independent examples cannot certify all sensor histories. Interview topic: invariants versus example-based tests.

**Observed validation results.** All 65 synthetic and regression tests passed. The first 4,096 real scores matched each full run exactly. These checks do not establish performance outside this dataset.

## 12.9 - Calibrate without optimizing on a failure

For each detector take finite validation scores with both labels zero. Sort $n$ scores and interpolate linearly at position $(n-1)q$ using zero-based indices. Use $A>Q_{.99}$ even when equality is frequent. Empirical exceedance $\#(A>Q_q)/n$ differs from $1-q$ under ties and finite samples. Display quantile, histogram, exceedance and tie counts. This estimates a development operating point, not a false-alarm guarantee. Only the fixed percentile feeds primary alerting. Interview topic: discrete scores and empirical CDFs.

**Observed validation results.** Cutoffs were 0.618385, 0.670118 and 0.584913. B had 3,711 normal ties, all in state 000000. Its 0.9006% normal exceedance was below the nominal 1%.

## 12.10 - Separate equal-budget diagnostic

Replay the two saved statistical references without fitting. On the finite intersection across all five candidates, count $K$ normal rows strictly above the original global threshold. For each sorted unique score $u$ compute $n-\#(A\le u)$. Take the smallest observed $u$ with count at most $K$. This maximizes attainable strict exceedance without splitting ties. Keep the global cutoff unchanged. Common-row rates isolate different missingness patterns. Run timing separately because clustered exceedances produce a different episode burden than scattered ones. Interview topic: monotone constrained search with integer counts.

**Observed validation results.** On 252,126 common normal rows the global budget was 2,184 alarms. A and C matched it. B reached 1,966 and the state-aware detector 467. A stricter budget can leave substantial unused capacity when scores tie.

## 12.11 - Point-level outcomes and ranking

The target is a documented onset within 24 hours. TP and FP are positive decisions on positive and negative rows respectively. FN and TN are their negative-decision counterparts. Precision $TP/(TP+FP)$ measures yield. Recall $TP/(TP+FN)$ measures sensitivity. Specificity $TN/(TN+FP)$ measures normal rejection. $F_1=2TP/(2TP+FP+FN)$ and balanced accuracy $(recall+specificity)/2$ avoid the majority-class shortcut. Undefined ratios stay missing. ROC area compares positive-negative rankings with half-credit for ties. Average precision weights precision by recall increments. Compare the PR curve to prevalence. Use full coverage and common rows separately. Correlated points are not independent failures. Interview topic: class imbalance and calibration reuse.

**Observed validation results.** All common-row average precisions were below the 3.34% prevalence line. C's 142 positive decisions exceeded A's 57 and B's 10 at P99. The confusion matrices show that most warning observations were missed. Overlap is substantial and the sensitivity curves are diagnostic only.

## 12.12 - Persistence without bridging missing rows

Within continuous runs with scores strictly above threshold, let $t_0$ denote the first exceedance. Activate at the first observation with $t-t_0\ge30$ seconds. Segment changes, missing scores and gaps over 20 seconds restart timing. State changes do not. Reuse the original persistence and grouping functions on all rows. Only after creating continuity blocks may unavailable rows be removed for exposure. Aggregate activation time, active duration, scores, counts and mode composition. Do not assign a dominant forest sensor. Equal counts need not mean equal run lengths. Interview topic: elapsed time versus sample counts.

**Observed validation results.** Persistence retained 1,084, 950 and 941 active rows respectively, yet C generated 114 episodes versus 26 and 22. C's activity was more fragmented. Duration and calendar-day plots use elapsed active time and unadjusted daily counts.

## 12.13 - Conditional failure matching and monitored exposure

Use the existing v2 boundary $B$, assumed documented-event endpoint $G$ and warning horizon $H$. Require $t+H<B$ and $t+H\le G$. Each valid interval $(a,b]$ adds $\max(0,\min(b,B-H,G-H)-a)$ seconds. Do not subtract the horizon again. Assign each eligible activation to the earliest onset $f$ in $(t,t+H]$ with positive warning coverage. Separate zero coverage from a missed event. Lead time is $f-t_{first}$ or undefined. Compare unmatched episodes per monitored day, not confirmed false alarms. Inspect F3 at three time scales with pressure and switches. One partial warning window cannot establish reliability. Interview topic: censoring versus missing monitoring time.

**Observed validation results.** Only C matched F3, first at 21:07:42 on June 4. In the final 30 minutes A/B/C had 4/0/37 raw exceedances and 0/0/27 persistent rows. In the final ten minutes C had 36 raw exceedances. Pressure and mode traces are contemporaneous context, not proof of mechanism.

## 12.14 - Bounded local sensitivity

For a selected row $x$, replace channel $j$ by its frozen normal training median, then calculate $\Delta_j=A(x)-A(x_{j\leftarrow median})$. Positive values indicate a lower score after replacement. Negative values indicate a higher score. Batch the perturbations for a deterministic sample of high scores, activations, F3 points and normal controls. For C also replace whole sensor families. Correlation and interactions prevent summing effects. Synthetic switch states and independently replaced temporal features may be physically inconsistent, even for a group of marginal medians. No dominant sensor, causal attribution or new calibration follows. Interview topic: counterfactual sensitivity versus attribution.

**Observed validation results.** The plotted A and B examples are their highest F3-window scores; neither persisted. DV_pressure replacement reduced them by 0.1084 and 0.0693. At C's first activation the DV_pressure family reduced the score by 0.0404 but the motor family increased it by 0.0405.

## 12.15 - Five-way comparison without selecting a winner

Separate primary P99 and matched-budget operating points. Each uses full and common-row views. Mask unavailable rows before rebuilding episodes to avoid artificial continuity. Rate $U/D$ divides unmatched episodes by monitored days. Compare discrimination, lead time, coverage and cost. Undefined lead time means no detection. Compute joblib size in memory and verify actual files during serialization. Training time for historical baselines is unavailable. Forest cost scales roughly as $O(T\log\psi)$ per scored observation versus six channel checks for global scoring. This ignores feature preparation. Interview topic: Pareto trade-offs and selection bias.

**Observed validation results.** At matched budget C retained its first warning but produced 86 unmatched episodes versus 41 globally on the shared rows. C has a mixed result. A and B have lower burdens but deteriorated warning performance. Inference costs are single-run timings without upstream feature generation.

## 12.16 - Trusted model bundles

Write each fixed estimator separately with the ordered schema, $SHA256$ digests, training medians, timing policy and threshold provenance. A digest detects byte changes against a trusted reference. It does not establish trust in an untrusted file. Load joblib only from trusted sources because deserialization can execute code. Keep binaries under ignored models/. C also requires the matching trailing-window, lag, EWM and median preprocessing with segment history. This is offline detector persistence, not streaming feature serving. Interview topic: estimator versus inference contract.

**Observed validation results.** All three binary sizes were checked against in-memory serialization. The temporal artifact is smaller than A despite more features because tree structure drives storage. Keep the feature schema, preparation code and configuration together.

## 12.17 - Full replay and audit

For each trusted reload compare $|s'-s|\le10^{-12}+10^{-12}|s|$ on scored rows. Check missing positions, indices, status and decisions separately. Threshold ties make even small differences operationally important. Confirm every candidate and budget decision, rerun all tests and verify required table schemas. A new estimator object in the same runtime tests serialization, not cross-version compatibility. Keep only aggregate results and a bounded diagnostic sample. Interview topic: parity testing and immutable evaluation evidence.

**Observed validation results.** All 262,665 aligned validation positions per estimator matched. Maximum absolute and relative errors were zero, with no changed scoring statuses, budget decisions or percentile decisions. The final 65-test run passed. This parity is verified only in the recorded environment.

## 13.1 - PCA reconstruction — what does the machine normally do?

**Step 13 replay.** Run zero-based cells 1, 3, 135, 165, 178 and then only this section. The experiment reads earlier helper definitions without running their writers. Every operational conclusion assumes documented-event coverage.

For $X$ with $n$ normal rows and $d$ channels, compute $\mu_j=\sum_i x_{ij}/n$, $\sigma_j^2=\sum_i(x_{ij}-\mu_j)^2/n$ and $z_{ij}=(x_{ij}-\mu_j)/\sigma_j$. StandardScaler uses population moments. PCA subtracts the fitted standardized center $m$. Calling this centered matrix $Z$, covariance $C=Z^TZ/(n-1)$ has orthogonal eigenvectors $Cv_j=\lambda_jv_j$. In $Z=U\Sigma V^T$, columns of $V$ give those directions, and squared singular values divided by $n-1$ give variances. Cumulative explained variance sums eigenvalues in decreasing order divided by their total.

For retained columns $V_k$, project $t=V_k^T(z-m)$, reconstruct $\hat z=m+V_kt$ and compute $r=z-\hat z$. SPE is $r^Tr$ and MSE is SPE divided by $d$. Full dimension reproduces all finite inputs up to rounding. Along the diagonal in two dimensions, (3,1) projects to (2,2), leaving (1,-1), SPE 2 and MSE 1. Even (100,100) reconstructs perfectly. Hotelling $T^2=\sum t_l^2/\lambda_l$ over numerically positive retained eigenvalues highlights that second case. It never affects alerts. Interview topic: off-plane inconsistency versus in-plane extremes. Neither is a failure probability.

**Measured result.** The in-plane synthetic case gave near-zero error on (100,100) despite T² above 9,000. The real validation results below show why both geometry and timing matter.

## 13.2 - Lock the three controlled feature sets

A uses six current analog channels. B adds six binary switches as separate axes, never an ordinal state code. C preserves the 30 IF-C columns, including correlated historical inputs. The same physical channels can carry more weight through repeated representations. Check the schema digest, exact order, source registry and recorded causality status before loading any values. Freeze $q=.99$ and the primary variance target .95 without consulting F3. The historical temporal audit is evidence, not a new pipeline execution. Interview topic: control representation before comparing algorithms.

**Measured result.** The saved orders matched across all three schema files, configurations and the manifest. No new feature screening was performed. Six current, twelve mixed and thirty temporal inputs therefore isolate three specific representations.

## 13.3 - Projected data and chronology

Read the union of the three schemas and four metadata columns. Require strictly increasing timestamps and nondecreasing segments, count gaps over 20 s, and audit missingness, infinite readings, domains and constant channels separately. Let $N_v/N$ denote valid row coverage. Incomplete history cannot be interpreted as zero physical variation. Use column byte counts to budget memory. No statistics from validation change a column. Interview topic: preserving alignment when scoring eligibility varies.

**Measured result.** All 838,521 training and 262,665 validation timestamps were aligned. The temporal projection contains 27,023 missing validation cells affecting 1,823 rows. All six digital domains passed.

## 13.4 - Normal reference selection

For each schema retain training rows where both failure flags equal zero and every selected value is valid. Binary switches must equal exactly zero or one for B. Compare row counts and segment breadth with the matched forest. The eligible fraction is $n/N_{train}$. Keep exclusion categories separate because they overlap. Discard metadata before fitting. This is label-informed novelty detection even though PCA itself is unsupervised. A documented normal row may contain unknown degradation. Interview topic: leakage versus retrospective selection.

**Measured result.** A and B share 824,754 eligible rows from 189 distinct recording segments. C uses 818,991 from 164. This changes historical representation as well as dimension.

## 13.5 - Training-only scaling

PCA minimizes squared distances. Unlike a random split, a large-unit variable could dominate a raw covariance matrix. Standardize separately on each training reference, preserving float64 calculations and checking for degenerate scales. A Bernoulli feature has mean $p$, variance $p(1-p)$ and standardized one $\sqrt{(1-p)/p}$. A rare switch can dominate reconstruction. Keep that policy fixed. Use bounded training samples for distributions, full training moments and correlations for summaries. The original measurements have channel-specific units. Interview topic: population scaling versus sample covariance.

**Measured result.** Motor current and TP2 share a strong first direction in A. In B, LPS prevalence 0.1992% gives a standardized one of 22.38. C repeats sensor information across transformations. Its dense correlation pattern motivates the rank check. Compare scale charts in source units and standardized boxes in SD units.

## 13.6 - Fit one complete SVD per reference

A float64 matrix needs $8nd$ bytes before workspace. Check available memory and fit sequentially with limited BLAS threads. Use a full, unwhitened training decomposition. Select the smallest $k$ meeting .95 cumulative variance subject to $1\le k\le d-1$. Flag unmet targets. Also tabulate .80, .90 and .99 without refitting. Numerical rank counts singular values above $\epsilon\max(n,d)s_1$. At or above rank, ordinary training error can fall to numerical noise. Signs of singular vectors are arbitrary. Plot coefficients and covariance loadings $v_j\sqrt{\lambda_j}$ and a fixed sample of training scores to examine dominant relationships. Interview topic: selecting dimension without using validation performance.

**Measured result.** The three scree curves reach 95% with 4/6, 7/12 and 11/30 components. A reaches the 90% and 95% targets at the same dimension. B's first direction contrasts COMP and MPG with DV_eletric. C has a tiny final eigenvalue despite full SVD rank. The two-axis samples omit remaining variation.

## 13.7 - Frozen standardized reconstruction

For each scorable row apply the training scaler and project with the fitted PCA center. MSE equals $\sum_j r_j^2/d$. The channel count changes the denominator, so do not compare raw magnitudes across families. Use 16,384-row blocks, storing validation residuals for diagnostics. Compute $T^2$ only along numerically valid retained directions. Compare with the library transform and inverse transform after zeroing discarded coordinates. Keep invalid timestamps. Boxplots use a bounded sample. Convert reconstructed TP2 back to bar for interpretation only. Interview topic: high leverage versus high residual.

**Measured result.** Median MSE fell slightly from training to validation in A and B but rose from 0.0256 to 0.0378 in C. The highest T² in B occurred at MSE 0.0653, below cutoff. Error charts show how TP2 reconstruction and the standardized residual distribution can differ across modes. State boxes are bounded descriptive samples.

## 13.8 - Exact error decomposition

Every squared residual $c_j=r_j^2$ contributes $c_j/d$ to MSE, and $100c_j/SPE$ percent when SPE is positive. Zero error has undefined percentages. Group by sensor and report the family sum and mean to expose group-size effects. A large discrepancy can be shared across correlated channels and is not a physical root cause. Select peaks, F3 points and seed-42 controls now. Reserve room for activations after persistence is evaluated. At most 160 distinct rows per model. These examples do not feed calibration. Interview topic: exact score decomposition versus causal attribution.

**Measured result.** At the F3-window peaks, A's largest term was Motor_current (61.21%), B's was TP2 (34.70%) and C's was H1_median_deviation_5min (21.06%). In C the TP2 family still contributed the largest total. Percentages describe model mismatch only.

## 13.9 - Automated correctness and temporal checks

For fixed parameters require $S(X_{1:k})=S(X)_{1:k}$. Test a known horizontal axis and an extreme point on a diagonal. The latter has essentially zero orthogonal error despite high leverage. Exercise current and previous suites before calibration and verify real prefixes. These small cases isolate arithmetic and scoring causality. They cannot revalidate historical feature generation or event logs. Interview topic: model invariance versus data leakage.

**Measured result.** 45 PCA and 65 earlier tests passed. Prefix scoring matched exactly for all three models. These results test the scorer, not whether every recorded failure was documented.

## 13.10 - Sensitivity to component count

For each distinct training-selected $k$, reuse the existing SVD and evaluate $Q_{.99}$ on finite normal validation scores. Increasing $k$ cannot increase orthogonal distance on a fixed row, but may remove useful warnings. Group equivalent variance targets and compute distributions and discrimination once per unique count. Neither validation labels nor F3 can move the primary 95% setting. Interview topic: explained variance measures compression, not fault separation.

**Measured result.** Eleven unique target configurations remained after collapsing A's repeated k=4. Mean errors fell with increasing dimension but performance did not move monotonically. C's average precision at k=11 was 0.02551, below k=17's 0.02679. The retained dimension remained fixed.

## 13.11 - Primary MSE calibration

Fix the 99th percentile of each model's finite validation scores with both labels zero. Sort $n$ values and interpolate at $(n-1)q$ from index zero. Calculate actual strict exceedance $\#(A>Q_q)/n$ versus nominal $1-q$. Equality is never an alert. Repeated measurements can produce a discontinuous tail. Plot normal scores on a transformed axis for visibility without transforming decisions. Only validation normal rows enter calibration. Interview topic: quantiles with discrete mass.

**Measured result.** The tail curves show 0, 3,711 and 14,951 ties at primary thresholds. Strict exceedance yielded 1.0002%, 0.1973% and 0.8845% normal alerts respectively. C's 95th, 97.5th and 99th percentiles coincided.

## 13.12 - Equal-budget diagnostic on eight aligned streams

Replay saved historical estimators, never their fitting cells. Intersect finite rows, count common normal global exceedances $K$ and choose the smallest observed cutoff $u$ whose strict upper count $n-\#(A\le u)$ is at most $K$. This integer rule keeps ties together. Leave the original global threshold unchanged. Freeze the separate diagnostic values before looking at episodes. Larger populations may have different exceedance rates. Equal point counts can cluster into very different workloads. Interview topic: constrained decisions under missing coverage.

**Measured result.** Replaying global scoring on the 252,126 shared normal rows gave 2,184 exceedances. A and C matched the budget. B could reach only 500 without splitting ties. On larger available populations the same thresholds produce different counts.

## 13.13 - Point discrimination

Using the offline target failure_within_24h, let TP and FP count positive decisions on positives and negatives, FN and TN the negative decisions. Precision $TP/(TP+FP)$ measures yield, recall $TP/(TP+FN)$ sensitivity, specificity $TN/(TN+FP)$ normal rejection, F1 $2TP/(2TP+FP+FN)$ their precision-recall balance and balanced accuracy averages recall and specificity. Undefined ratios stay missing. ROC area is pairwise positive ranking probability with half credit for ties. Average precision weights precision by recall increments. Compare to positive prevalence, not majority accuracy. Reuse the same metrics on full and common rows without altering calibration. Interview topic: class imbalance and correlated warning samples.

**Measured result.** Common ROC area was 0.5046, 0.4771 and 0.3976 for A, B and C. All average precisions were below prevalence. The matrices show 43, 8 and 53 positive decisions on 8,716 warning rows. Class overlap remains substantial despite some high residuals.

## 13.14 - Persistent episodes and representative errors

Use the earlier validated episode helper on raw aligned streams. A strict run starts at $t_0$ and activates when $t-t_0\ge30$ seconds. A segment change, gap over 20 seconds, equality, subthreshold or unscorable row resets it. Ordinary state changes do not. Rebuild on each mask before dropping unusable intervals. Summarize active duration and the modal largest residual channel per episode. This is a descriptive feature, not a diagnosis. Calendar counts lack exposure adjustment. Interview topic: duty cycle versus alarm workload.

**Measured result.** A, B and C generated 27, 6 and 49 episodes. Median durations were 169, 14.5 and 89 seconds. B had fewer episodes partly because the tied mass excluded many raw points. Calendar frequency alone does not measure monitored exposure.

## 13.15 - Conditional event matching and exposure

Verify the saved exclusive boundary $B$, assumed ground-truth endpoint $G$ and horizon $H$. Eligibility requires $t+H<B$ and $t+H\le G$. Each valid interval contributes $\max(0,\min(b,B-H,G-H)-a)$ seconds. Dividing by 86,400 gives monitored days. Assignment is by activation within $[f-H,f)$ for earliest eligible onset $f$. Separate zero coverage from a missed event. Use earliest matched lead or undefined. Overlay switches, pressures, scores and active points at three resolutions. Complete the bounded explanations with representative activations. No warnings are used for model tuning. Interview topic: exposure bias and single censoring.

**Measured result.** Only C detected F3. Its earliest match at 01:07:47 was a single active reading after persistence. The TP2 family contributed 5.5683 SPE. The last activation was at 09:51:09, lasting 89 seconds across two modes. Neither A nor B exceeded its cutoff in the last 30 minutes.

## 13.16 - Eight-way comparison on matched evidence

For primary and budget thresholds, rebuild each stream on available and common observations before aggregation. Let $U/D$ denote unmatched episodes per eligible monitored day. Check historical parity against the saved primary benchmark and compare all methods on identical intervals. Decompose B's residual energy into analog and digital shares, examine state concentrations and compare $T^2$ to MSE at F3 without changing decisions. A low residual on a high-leverage row illustrates a blind spot, not a new alert policy. Report file sizes and wall time separately. Interview topic: operational trade-offs and denominator bias.

**Measured result.** Primary unmatched counts for global and C were 49 and 46. On the same budget and rows they were 41 and 45. This reversal matters when comparing apparent burden. The common-row chart shows stronger ROC ranking for each PCA than its matching forest, without consistent gains in warning performance. Cost plots exclude temporal feature generation.

## 13.17 - Trusted inference bundles

Save scaler, full orthogonal basis, $k$, numerical rank and threshold policy together. Export human-readable centers, eigenvalues and settings with each model. The ordered feature digest detects a permutation. SHA-256 checks file integrity against a trusted record but cannot authenticate a malicious file. Never load untrusted pickle or joblib files. C requires the exact segment-aware historical feature generator. These are offline artifacts, not streaming pipelines. Interview topic: versioned inference contracts.

**Measured result.** The complete trusted joblib bundles measured 6,043, 8,840 and 25,890 bytes. The earlier size chart measures detector objects before metadata packaging. Both values are recorded in the comparisons.

## 13.18 - Full validation parity and audit

Reload fresh estimators and compare every aligned row. Check standardized inputs, scores and intermediate arrays in blocks with $|a-b|\le10^{-12}+10^{-12}|b|$. Relative error is computed only for finite nonzero references. Verify exact status and decisions separately at all saved thresholds because tiny changes can move ties. Recheck previous suites and artifact shapes. A same-environment round trip does not guarantee compatibility with future libraries. Interview topic: tolerance versus decision parity.

**Measured result.** All 262,665 positions per detector matched, including 1,823 unavailable C rows. Absolute and relative error maxima were zero for every checked array. No decision or status changed. All 110 tests passed again. No candidate has been selected.

## 14.1 Formal model comparison and selection

Development estimated parameters. Selection spends validation evidence to choose research candidates. Reusing F3 favors lucky matches, so only a separately authorized held-out assessment can challenge that choice. Unusual sensor readings need not precede faults. Correct software alone cannot establish a safe operator workload. Record Git and runtime alongside the frozen v2 policy before any scoring.

**Replay interpretation**  One reused validation failure makes this a proposal only. why freeze Git state? It distinguishes a new code path from a data change.

## 14.2 Historical integrity

Compare each local bundle against the original SHA-256 manifest before loading. Hash the other reports and source as a change baseline. Equality checks bytes against trusted local references. A compromised reference could still authorize unsafe pickle code.

**Replay interpretation**  All 197 forest and 187 PCA manifest entries matched. The combined inventory covers 449 files. Why check again? An accidental historical export would invalidate paired comparisons.

## 14.3 Unified registry

Bind ordered features and parameter files to explicit IDs. Maximum absolute standardized distance, negative isolation score and mean squared standardized reconstruction residual all increase with unusualness. Their units differ. Raw values cannot rank models by fault probability.

**Replay interpretation**  Eight contracts cover six analog, twelve mixed or thirty temporal inputs. Why preserve order? Multiplying by the wrong loading can produce a finite but meaningless reconstruction.

## 14.4 Validation replay

Read the union of inputs once. Keep labels outside all scoring calls. Compare two deterministic passes at absolute and relative tolerance 1e-12 and require identical masks and strict decisions. Check historical aggregates and activations in 14.6. Separate loading from inference. An index shift can give a convincing yet false warning.

**Replay interpretation**  All 32 metric rows reconciled. Historical row vectors were never retained, so row equality is measured between fresh passes. Why retain decision digests? Equal counts can hide offsetting flips.

## 14.5 Population alignment

Available rows estimate actual coverage. The intersection of finite-score masks fixes a common timeline for paired comparison. Retain holes in the full sequence during alert generation to avoid joining separate runs. Exposure measures connected time, which can fall faster than row coverage.

**Replay interpretation**  260,842 rows remain, with 252,126 normals and 8,716 positives. Both temporal models lose 1,823 rows. Why inspect exposure? Isolated scores add no connected seconds.

## 14.6 Operating points and alarm caps

For sorted normal scores, historical P99 interpolates between adjacent zero-based ranks around h=(n-1)0.99. Strict A > cutoff excludes the entire tied mass. Replay the saved minimum observed cutoff with upper tail no larger than the global common normal count, preserving the original global cutoff. Check both rules on both populations against saved confusion counts and v2 outcomes. Only common normal rows define the cap.

**Replay interpretation**  State, IF-B and PCA-B achieve 467, 1,966 and 500 out of 2,184 respectively. Why preserve ties? Random selection would turn identical scores into different review decisions.

## 14.7 Telemetry and tied scores

Count exact normal-score masses, neighbors within 1e-12 absolute plus relative tolerance, and connected repeated runs. Compare unique sensor and full input tuples. Tree partitions can collapse different readings onto one score. Finite measurement resolution is plausible but unverified. Splitting ties by time would privilege particular regimes.

**Replay interpretation**  State and both B cutoffs share 3,711 copies of one mixed vector. PCA-C has 14,951 identical vectors plus 3,149 nearby scores. Why avoid tolerance-based decisions? Adjacent float values could switch sides.

## 14.8 Point discrimination

Compute precision TP/(TP+FP), recall TP/(TP+FN), specificity TN/(TN+FP), F1=2TP/(2TP+FP+FN), and balanced accuracy as mean recall and specificity. Undefined ratios stay NA. ROC area credits positive wins plus half ties. AP sums precision times recall increments. Compare it with prevalence instead of rewarding majority accuracy. Inverting scores after viewing labels would tune on one correlated window.

**Replay interpretation**  All eight primary AP values fall below prevalence. PCA-A reaches ROC area 0.5029 yet misses F3. Why? Ranking over every pair does not require a qualifying consecutive run.

## 14.9 Qualification and active duration

Recover raw runs from linked strict exceedances. Observed duration equals qualification plus post-activation time. Integrate excess by trapezoids within the run in detector-specific score seconds. A single active sample can follow substantial qualification. Peak feature describes local evidence only.

**Replay interpretation**  IF-C yields 114 episodes including 15 singletons. Why distinguish qualification and activation? Operators see only the remaining active portion after qualification.

## 14.10 Warning evidence

Subtract activation from onset for every match. Split single observations from short multiple observations and count nested 30, 60, 120 and 300 second bands. Record the longest lead among qualifying matches. Future duration is retrospective and cannot be known at activation. The bands never alter outcomes.

**Replay interpretation**  PCA-C first warns 31,933 seconds early but only its final match lasts 30 seconds after activation. Global remains active 545 seconds. Why avoid backdating? Remaining duration requires future readings.

## 14.11 Exposure and workload

For each linked interval (a,b] add max(0,min(b,B-H,G-H)-a) seconds once. Eligibility requires t+H<B and t+H<=G. Match activation to the earliest eligible onset within 24 h. Divide unmatched by seconds/86400, detected by eligible events and matched by evaluable episodes. Differences use the same-scenario Global denominator. Unverified log completeness limits interpretation.

**Replay interpretation**  Global has 49 unmatched episodes on available rows versus 41 on common rows. Why normalize? 30.701 and 30.491 monitored days represent different opportunities to alert.

## 14.12 Robustness across regimes

Group scored and missing positions by existing six-bit state, training support, linked transitions, segment and date. Assign connected seconds to the ending row and alerts to activation. Suppress rates and quantiles below 100 valid rows as a descriptive display rule. Shift uses saved training proportions. Slices share one failure and cannot validate generalization.

**Replay interpretation**  All six PCA-B activations begin in rare states. Only three validation observations are unseen. Why avoid a conclusion on unseen inputs? One transition can dominate such a small count.

## 14.13 Local efficiency

Use one warm-up and three measured passes on the same first 32,768 common observations. Throughput equals scored rows divided by inference seconds. Median and interquartile range separate typical cost from variability. Projection is timed separately, transformations and mandatory outputs stay in inference. No upstream feature generation. Streaming latency remains unknown.

**Replay interpretation**  Global scores millions of cached rows per second while IF-C has 30 inputs and tree traversal. Why report the peak as process-wide? Python and numerical libraries reuse memory across models.

## 14.14 Acceptance criteria

Separate reproducibility gates, research eligibility and field safety. A plausible warning may justify more research while missed-failure tolerance, staff capacity and action time still need owner sign-off. No numeric operating limits have been authorized.

**Replay interpretation**  All industrial criteria remain open. Who can price a missed alarm? Operations and safety owners must define intervention consequences.

## 14.15 Pareto comparisons

Multiply minimization objectives by -1. One detector dominates another when every oriented coordinate is at least as high and one is higher. Use common observations within each comparison and omit undefined lead from all-model objectives. Exposure on available rows is a separate diagnostic. A frontier depends on priorities and timing noise.

**Replay interpretation**  Global and State survive common detection versus workload. Adding lead among detectors retains Global, IF-C and PCA-C. Why can this change? Additional objectives remove dominance relations.

## 14.16 Cost sensitivity

Period cost is miss cost times missed events plus review cost times unmatched episodes plus compute. With compute omitted, divide by review cost to obtain rM+U. Equate two lines at (U2-U1)/(M1-M2). Sweep 25 logarithmic ratios from 0.01 through 10,000. These hypothetical units assume equal investigation effort. Quiet detectors can become expensive as miss cost rises. One event cannot predict financial risk.

**Replay interpretation**  State and Global cross at 40 review equivalents on common rows. Why omit compute? Batch time lacks an approved operating price and resource schedule.

## 14.17 Research decision

Require technical gates first, retain Global as a reference and consider other detectors with observed warnings as challengers. Compare lead, active duration, exposure, compute and workload across scenarios. Neither an extra hour nor an extra investigation has an approved exchange rate. Leave the winner unset when evidence cannot order candidates.

**Replay interpretation**  Retain the three observed warners. IF-C has six matches and high burden. PCA-C has two brief early alerts. Why keep Global? It has the longest sustained matched activity and simpler attribution.

## 14.18 Proposed held-out protocol

Freeze the selected contracts and future analysis before any held-out access. Sorted UTF-8 JSON fixes the content digest. Approval must pin this digest externally. Validation-derived cutoffs remain fixed even if future alarm rates drift. Any post-outcome replacement would invalidate confirmation.

**Replay interpretation**  The proposal remains pending. Why fix the common population definition? Adding exploratory baselines could otherwise change the confirmatory denominator.

## 14.19 Independent contract checks

Discover the original four suites plus synthetic comparison tests. Include schema reorder, timestamp drift, marker gaps, undefined ratios and degenerate decision cases. Test counts come from execution. Fixtures test software behavior only. Review the projected reader and audit log separately for input isolation.

**Replay interpretation**  The comparison suite has 36 synthetic checks. Why test missing objectives? Converting missing lead to zero could silently influence a frontier.

## 14.20 Portable evidence

Validate notebook structure on a copy, compare the original 327 cells to HEAD and parse new code. Check file headers, PNG integrity, JSON and protocol consistency, then hash emitted files excluding the manifest itself. A later rerun can change clocks and logs. Retain the approved protocol hash separately.

**Replay interpretation**  Use the comparison manifest and phase log together. Why exclude the manifest itself? Embedding its own digest would change its bytes.

# Step 15 — Frozen held-out evaluation

The original run used an isolated Python harness. These cells review preserved evidence without reading observations. Execute from the repository or notebooks directory. To repeat the complete six-phase evaluation explicitly, follow section 39 of the report. No prior training or export cell is required.

## 15.1 — Authorization and evaluation design

Training estimates parameters. Validation sets operating cutoffs and informed the three-model shortlist. Held-out evaluation measures transfer after those decisions freeze. Choosing a cutoff after seeing F4 would introduce selection bias because the same outcome would guide and judge the choice. Using future measurements as inputs would create temporal leakage. Notebooks 01 and 02 explored the full dataset, so historical exposure could have influenced hypotheses. The partition was held out from recorded fitting, threshold calibration and formal selection, yet complete historical independence cannot be claimed.

**Interview question**  Why isolate approval from the protocol?

The owner approved a specific byte digest. A separate UTC record preserves the original pending status and prevents editing the contract to make it appear approved.

[Recorded evidence](../../../reports/heldout_evaluation/authorization_record.json)

## 15.2 — Frozen inputs and numerical environment

Hash each file and the ordered JSON list of inputs before loading. Concatenate each helper cell’s source fragments exactly. The registered artifacts, five helpers and all 533 manifest entries matched. A reordered 30-column matrix could pass a shape check while sending pressure measurements into a different learned coordinate. The exact runtime also matters near a strict cutoff.

**Interview question**  Can a checksum make joblib safe?

A digest detects changes relative to a trusted reference. Pickle-based artifacts can execute code, so the harness uses only the registered local files with verified provenance.

[Recorded evidence](../../../reports/heldout_evaluation/feature_schema_verification.csv)

## 15.3 — Controlled projections

Run.load permits only the designated paths and column lists after the gate. Read timestamp, segment, frozen inputs and six switches for context. Read processed timestamps separately. Hash all three score streams before loading labels and event onsets. The four logged projections avoid the full feature matrix. The earlier schema inspection read metadata only.

**Interview question**  Why separate switch context from inference?

Maintenance teams need operating context. None of these three detector schemas accepts the six digital switches as direct inputs, so only the diagnostic code receives them.

[Recorded evidence](../../../reports/heldout_evaluation/dataset_access_log.csv)

## 15.4 — Quality and temporal integrity

Compare ordered unique model-ready timestamps with original processed timestamps. Set G to the assumed processed endpoint and B to its successor nanosecond. With H equal to 24 h, require t + H < B and t + H ≤ G. All 364,956 rows qualify. The median interval was 10 seconds with 91 gaps over 20 seconds. Missing temporal inputs stay missing. Upstream feature causality depends on Notebook 04 and the saved preparation records.

**Interview question**  Why avoid subtracting a second day?

The model-ready end already reflects horizon filtering. Shortening it again would discard eligible monitoring and distort daily workload.

[Recorded evidence](../../../reports/heldout_evaluation/test_partition_metadata.json)

## 15.5 — Global score and explanations

For sensor j, zⱼ = (xⱼ − μⱼ)/σⱼ uses the training mean μ and positive standard deviation σ. The largest absolute z is the score. Its sign and sensor remain available for diagnosis. Float64 calculations scored all 364,956 rows. DV_pressure dominated the peak of the first F4 match. Missing required values would invalidate that row.

**Interview question**  What would a score of four mean?

In a synthetic reading the most extreme channel lies four training standard deviations from its mean. This distance has no direct interpretation as failure probability.

[Recorded evidence](../../../reports/heldout_evaluation/Global/frozen_reference.json)

## 15.6 — Temporal Isolation Forest

Short tree paths isolate unusual observations quickly. For sample size n, c(n) = 2Hₙ₋₁ − 2(n−1)/n uses the harmonic sum H. The theoretical score is 2 raised to −E[h(x)]/c(n), where E[h] averages path length across trees. We use negative score_samples from the frozen scikit-learn estimator, including its path corrections and approximations. Ordered float32 inputs gave 362,179 valid scores. The first matched span was 29 seconds.

**Interview question**  Why preserve the negative sign?

The library gives lower scores to unusual rows. Negation aligns the frozen upper-tail comparison across detectors. Reversing it after seeing results would change the experiment.

[Recorded evidence](../../../reports/heldout_evaluation/IF-C/frozen_reference.json)

## 15.7 — PCA reconstruction

Use the fixed scaler to standardize each input z. For orthonormal columns V and center m, project t = Vᵀ(z−m), reconstruct ẑ = m + Vt and take residual r = z−ẑ. SPE = Σrⱼ² and the score is SPE/30. Eleven components were retained. T² = Σtₗ²/λₗ measures retained-coordinate distance using eigenvalues λ. It stays diagnostic. Peak residual shares sum to 100% for positive SPE. Motor current rolling variation led the earliest matched peak.

**Interview question**  What can reconstruction miss?

A large shift inside the retained subspace can reconstruct accurately. A large residual locates poor reconstruction without proving a physical root cause.

[Recorded evidence](../../../reports/heldout_evaluation/PCA-C/frozen_reference.json)

## 15.8 — Available and common observations

For model m define Vₘ as positions with finite scores. Coverage is the size of Vₘ divided by 364,956. The common mask intersects the three sets and retains 362,179 positions, including 6,154 positive rows. The other 2,777 positions remain continuity breaks. Exposure uses connected seconds, so row coverage and warning-window coverage can differ sharply.

**Interview question**  Why rebuild alerts on shared rows?

Dropping missing positions before persistence could join two short runs. Rebuilding with explicit breaks changed Global’s unmatched count from 33 to 14.

[Recorded evidence](../../../reports/heldout_evaluation/scoring_coverage.csv)

## 15.9 — Strict frozen decisions

For a finite score A, flag only A > τ using the full saved threshold τ. Represent an unavailable decision separately. Global had 30 exact primary ties, which contribute zero alerts. Its normal exceedance rate was 0.7083%. A percentile estimated on validation does not enforce the same rate under changed score distributions.

**Interview question**  Why avoid a new test percentile?

It would adapt the decision rule to this period. A fixed threshold lets us measure operational transfer.

[Recorded evidence](../../../reports/heldout_evaluation/threshold_verification.csv)

## 15.10 — Point metrics

A positive target denotes a documented failure within 24 hours. TP and FP are flagged positive and negative rows. FN and TN are their unflagged counterparts. Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN). Balanced accuracy averages recall and specificity. Undefined denominators remain missing. PCA-C achieved AP 0.1131 at prevalence 0.0170. ROC area credits ties by half. AP sums precision weighted by recall increments.

**Interview question**  Why can a detector rank well yet miss most positive rows?

A fixed cutoff selects one point on a ranking curve. PCA-C ranked well but flagged only 347 of 6,154 positive rows. Correlated labels cannot substitute for independent failures.

[Recorded evidence](../../../reports/heldout_evaluation/point_level_comparison.csv)

## 15.11 — Persistence and episodes

Each uninterrupted exceedance qualifies when current time minus raw start reaches 30 seconds. A gap above 20 seconds, segment change, unavailable score or return to the cutoff resets the clock. A switch change alone does not. The frozen helpers count activation through last active sample. IF-C yielded 3,638 raw flags, 882 active readings and 166 episodes on available rows.

**Interview question**  How can a persistent warning have zero observed active span?

A run can qualify once and immediately end. Qualification used earlier elapsed time, while post-activation duration starts at the qualifying sample.

[Recorded evidence](../../../reports/heldout_evaluation/persistence_comparison.csv)

## 15.12 — Documented event evaluation

For adjacent connected times a and b, eligible seconds equal max(0, min(b,B−H,G−H)−a). Intersect those intervals with each event window [f−H,f), where f is onset. The unchanged evaluator assigns each evaluable activation to its earliest future eligible event at most once. F4 had partial coverage for all three models. Nine Global episodes matched one event. Missing lead stays undefined.

**Interview question**  Can a matched episode prove a precursor?

Timing alone cannot distinguish early fault behavior from an incidental transition. The maintenance log endpoint is assumed.

[Recorded evidence](../../../reports/heldout_evaluation/event_detection.csv)

## 15.13 — Observable warning reliability

For each matched episode, lead is onset minus activation. Active span ends at the final active reading. For duration D, find the first actual active timestamp at or after activation plus D. Global’s earliest 60-second confirmation came 3,974 seconds before onset. IF-C had none. Nested duration bands describe observed activity retrospectively and leave the operating rule intact.

**Interview question**  Why does a 60-second confirmation cost more than a minute?

Global activated at 13:22:37 and first met the condition at 13:23:46. Discrete sampling consumed 69 seconds.

[Recorded evidence](../../../reports/heldout_evaluation/warning_reliability_comparison.csv)

## 15.14 — Workload and monitoring

Divide eligible seconds by 86,400 to get monitored days. Divide unmatched episodes by that exposure. Episode precision is matches divided by matches plus unmatched episodes. Unevaluable episodes stay separate. IF-C generated 110 unmatched episodes in 41.6519 monitored days, about 2.641 per day. Sensor issues, operating changes or undocumented work could contribute.

**Interview question**  How do you compare unequal observation periods?

Present raw counts alongside normalized rates and coverage. A site needs its own staffing limits and review costs before judging suitability.

[Recorded evidence](../../../reports/heldout_evaluation/operational_comparison.csv)

## 15.15 — Generalization

Within matching model and scenario keys subtract validation from test. For nonzero baseline v and new value u, relative change equals 100(u−v)/v. Fractions change by 100(u−v) percentage points. IF-C’s unmatched daily rate fell from 3.542 to 2.641 despite two additional unmatched episodes. Use aligned_validation_test_comparison.csv for common rows. Historical coverage denominators required harmonization.

**Interview question**  Why avoid a significance claim?

Validation F3 and test F4 differ in coverage and operating conditions. Thousands of correlated rows provide only two event histories.

[Recorded evidence](../../../reports/heldout_evaluation/generalization_summary.csv)

## 15.16 — Diagnostic transfer

Reuse the validation-derived diagnostic cutoffs on both available and shared masks. Original validation caps constrained normal alarm counts. The held-out counts are observed consequences of fixed cutoffs. PCA-C lead declined from 22,096 to 5,996 seconds. IF-C’s available unmatched count fell from 110 to 86. Both outcomes remain in evidence.

**Interview question**  Does a lower burden justify changing the primary setting?

That choice would exploit test outcomes. The primary and diagnostic roles remain as approved.

[Recorded evidence](../../../reports/heldout_evaluation/diagnostic_threshold_comparison.csv)

## 15.17 — Candidate assessment

Compare coverage, timing, duration, interpretability and review burden without fitting a new decision rule. Global generated the longest matched activity at 297 seconds. IF-C warned earliest. PCA-C gave the highest available ROC area at 0.8963. Those findings concern one partially observed event. The reference and challenger roles stay fixed.

**Interview question**  What would deployment require?

Independent failures, verified maintenance coverage, agreed intervention time, streaming feature parity, safety review and operator acceptance remain outstanding.

[Recorded evidence](../../../reports/heldout_evaluation/candidate_assessment.csv)

## 15.18 — Synthetic tests and audit

Use synthetic clocks and labels to isolate threshold equality, continuity, boundary inclusion and event matching. Review calls in the orchestration module and verify all historical hashes again. The original 146 tests and 47 new cases passed. A static review cannot monitor arbitrary activity outside this process.

**Interview question**  What would a synthetic boundary case check?

At t + H = B the row fails the exclusive boundary. At t + H = G it can qualify if B lies later.

[Recorded evidence](../../../reports/heldout_evaluation/automated_test_summary.csv)

## 15.19 — Evidence preservation

Store one record per detector and scenario, detailed episode evidence, deterministic score and decision digests and plot references. Write IEEE float64 scores in original order and encode missing decisions as −1. Hash the resulting bytes. Separate replay directories protect the original run. The reporting audit explains the preserved first coverage export.

**Interview question**  Why retain an unfavorable diagnostic?

Omitting PCA-C’s shorter diagnostic lead would hide an important trade-off and make the record difficult to audit.

[Recorded evidence](../../../reports/heldout_evaluation/historical_integrity_verification.json)

## 15.20 — Research conclusion

All three detectors matched F4, with roughly 71% of its window monitored. No matched alert remained active for 300 seconds. The evidence supports further investigation of timing and workload. It cannot establish reliable population recall, a unique winner or safe deployment. A future test-informed development cycle needs fresh independent evaluation evidence.

**Interview question**  What result matters most to a maintenance planner?

The time available after an observable confirmation matters alongside the earliest crossing. Actual operational requirements remain unknown.

[Recorded evidence](../../../reports/heldout_evaluation/research_conclusion.json)

# Step 16 — Frozen inference, reproducibility and technical audit

The six-phase harness generated the evidence below. Run these cells in order to review it, load the three trusted registered artifacts and exercise synthetic examples. No training, calibration or held-out replay occurs. Graphs explicitly distinguish validation fixtures from historical outcomes. Read [the input and output contract](../../../docs/anomaly_inference_contract.md) before using the classes.

## 16.1 — Governance and scope

Training estimates parameters. Evaluation measures fixed behavior. Serialization stores the learned state, packaging connects it to a versioned interface, and inference uses that state on new inputs. Deployment would operate the system for users. Monitoring would track behavior over time. Production readiness also requires safety and operational acceptance. The gate verified 407 historical cells at ea12006 before appending anything. Notebook state alone cannot enforce trust or repeatability.

**Interview question**  Why freeze before packaging?

Otherwise a threshold change could masquerade as a software improvement. The original protocol digest and identities provide a reference independent of this interface.

[Evidence](../../../reports/anomaly_detection_final/governance_record.json)

## 16.2 — Historical inventory

Follow the eight registry records to nine parameter files. State uses both fallback and conditional tables. Each inventory record preserves the ordered inputs, digest, version requirements, reference population and configuration. The six joblib files require compatible software. Three research candidates may score independently. Other variants stay historical and the diagnostic cutoffs remain evaluation-only.

**Interview question**  Why keep unsuccessful variants?

State and both A and B variants of the forest and PCA missed F3. Their low workloads illustrate the risk of optimizing alert counts alone.

[Evidence](../../../reports/anomaly_detection_final/artifact_inventory.csv)

## 16.3 — Global parameter restoration

For sensor j, zⱼ = (xⱼ − μⱼ)/σⱼ. Here x is a reading and μ and σ are its frozen normal-training mean and positive scale. Taking max abs(z) lets one large standardized deviation trigger a flag across unlike units. Equal magnitudes choose the first sensor in registry order. The 512-byte CSV recovers the float64 parameters with round-trip parsing. No executable statistical object is required.

**Interview question**  Why keep the sign?

In a synthetic channel with mean 10 and scale 2, values 2 and 18 both score four. The signed deviations distinguish a drop from a rise. Neither score estimates failure probability.

[Evidence](../../../reports/anomaly_detection_final/serialization_verification.csv)

## 16.4 — Isolation Forest C

For n samples, c(n) = 2Hₙ₋₁ − 2(n−1)/n uses the harmonic sum H. The theoretical isolation score is two raised to −E[h(x)]/c(n). Shorter mean path length E[h] increases it. Restore the original 200 trees, max_samples 1,024 and seed 42. Use the frozen library’s negative score_samples on ordered float32 inputs to retain its path corrections. The trusted artifact occupies 4,661,437 bytes.

**Interview question**  Why avoid rebuilding trees with the same seed?

A seed alone cannot preserve sampled rows, implementation details or tree layouts across versions. Reusing identical bytes and comparing node arrays gives stronger evidence.

[Evidence](../../../reports/anomaly_detection_final/parameter_parity.csv)

## 16.5 — PCA-C bundle

Standardize each channel with its fitted mean and scale. Given standardized z, PCA center m and retained columns V, compute t = Vᵀ(z−m) and ẑ = m + Vt. Residual r = z−ẑ yields SPE = Σrⱼ² and MSE = SPE/30. Diagnostic T² = Σtₗ²/λₗ uses retained eigenvalues. The 30 by 30 basis retained 11 components. Maximum orthogonality error was 1.89 × 10⁻¹⁵, below 10⁻¹².

**Interview question**  Why preserve both centers?

The scaler sets sensor units while PCA centers the standardized coordinates. Losing either changes the reconstruction and can move a point across the strict decision boundary.

[Evidence](../../../reports/anomaly_detection_final/serialization_verification.csv)

## 16.6 — Versioned registry

The loader compares deterministic JSON with a complete schema derived from the pinned protocol. This enforces ordered feature names, versions, exact cutoff values, role assignments, missingness and time rules. Package 1.0.0 uses schema 1 and artifact digests as learned versions. The diagnostic mode uses budget_threshold. The registry leaves winner null and production readiness false.

**Interview question**  Can the interface change without retraining?

Yes. A new interface release can still reference the exact same artifact hash. A changed hash requires investigation even if filenames are identical.

[Evidence](../../../reports/anomaly_detection_final/registry_validation.json)

## 16.7 — Trusted loading

Resolve a fixed local path, reject substitutions and traversal, check runtime versions and verify SHA-256 before deserializing the same bytes in memory. Validate estimator structure after loading. All three snapshots loaded. Each constructor verifies again. Keep an engine for repeated requests and reconstruct it explicitly after a controlled upgrade.

**Interview question**  Why is a matching hash insufficient?

Joblib uses pickle machinery that can execute code. An attacker controlling the trusted reference and artifact can replace both. Restrict storage and code writes and establish trusted provenance independently.

[Evidence](../../../reports/anomaly_detection_final/feature_schema_verification.csv)

## 16.8 — Model-ready schema

Input is a named table with timezone-naive project timestamps, integer segments and six or 30 real numeric features. Reorder by registry name. Reject duplicates, missing columns, invalid metadata and empty batches. Preserve rows containing missing or infinite values as unscorable. Exclude labels and context. No training-range filter is applied because unusual values can be the signal.

**Interview question**  Why distinguish a missing column from a missing reading?

The former violates the request contract. A single missing value has a known position and must interrupt that stream without discarding neighboring valid scores.

[Evidence](../../../reports/anomaly_detection_final/feature_schema_verification.csv)

## 16.9 — Independent batch scoring

Select one engine and mode per call. For finite score A and cutoff τ, the raw flag is A > τ. Equality gives false and an unavailable score gives null. Each result stays at its original position. The validation run produced 262,665 Global scores and 260,842 for each temporal model. Do not average native scores from different families.

**Interview question**  Why forbid caller-supplied cutoffs?

Allowing arbitrary overrides would make workload and episode timing irreproducible. Named modes preserve the exact validated rules.

[Evidence](../../../reports/anomaly_detection_final/score_parity.csv)

## 16.10 — One prepared observation

score_one constructs a single named row and delegates to the same batch path. Individual scores agreed exactly on the bounded fixtures. A prepared temporal row already encodes history supplied upstream. The scorer cannot manufacture a five-minute rolling statistic from one raw reading.

**Interview question**  Can one score establish persistence?

A first observation starts a clock at zero. The engine needs subsequent uninterrupted exceedances spanning at least 30 seconds before an operational alert exists.

[Evidence](../../../reports/anomaly_detection_final/batch_sequential_parity.csv)

## 16.11 — Temporal alert state

Each AlertStream owns a detector, artifact version, threshold mode and stream. For a raw run starting at s, elapsed duration at t equals t−s. Require 0 < Δt ≤ 20 seconds and activate at duration ≥ 30 seconds. Break on a segment change, unavailable score or non-exceedance. A switch change alone is irrelevant. Reject duplicates and reversed timestamps before mutation. The synthetic sequence produced four episodes for each detector.

**Interview question**  How is restart handled?

State is volatile. A fresh instance begins with no history. Explicit reset clears IDs and timing. Reusing state for another stream, model or mode is rejected.

[Evidence](../../../reports/anomaly_detection_final/alert_state_transition_tests.csv)

## 16.12 — Stable output records

Stateless rows contain model identity, time, segment, score, threshold, mode, reason and raw decision. Their alert state is not_evaluated. Updating a stream adds timing, local episode identity, active count and reset reason. The synthetic missing row had null score and decision. Strict JSON encoding rejects nonfinite tokens.

**Interview question**  Why not use false for every absent flag?

A valid non-exceedance, an unavailable score and an unevaluated alert require different operator responses. Null preserves that distinction.

[Evidence](../../../reports/anomaly_detection_final/synthetic_example.json)

## 16.13 — Supported explanations

Global reports the signed extremum with its reading and reference. PCA returns squared residuals, family totals and percentages 100rⱼ²/SPE. For zero SPE, shares and largest contributor remain undefined. Checks covered 32 valid validation examples per model. IF-C explicitly reports feature attribution unavailable.

**Interview question**  Can the largest contribution identify a failed part?

Correlated rolling features can share the same physical source. A reconstruction discrepancy suggests what to inspect. It cannot establish mechanical causality.

[Evidence](../../../reports/anomaly_detection_final/explanation_parity.csv)

## 16.14 — Serialization verification

Compare original and independently restored scores on aligned rows. For absolute differences eᵢ = abs(originalᵢ − restoredᵢ), report maximum and arithmetic mean over finite pairs. Compare missing masks separately. Predeclared absolute and relative tolerances were 10⁻¹² with zero permitted decision changes. Maximum and mean errors were exactly zero for every detector.

**Interview question**  Why also test binary decisions?

Small numerical differences around a strict threshold can reset an entire run. An acceptable average error could still hide an operational change.

[Evidence](../../../reports/anomaly_detection_final/score_parity.csv)

## 16.15 — Deterministic replay boundary

Repeatability checks a fixed setup. Reproducibility also depends on preserving code, data, environment and provenance. Step 16 verified saved Step 15 digests and replayed validation only. Step 15 replay(reason) writes separately and reuses the original gate. Its prior authorization does not authorize a new test read. Separate explicit approval is required.

**Interview question**  What would a future exact replay compare?

Compare chronological scores, missing masks, decisions, counts, episode boundaries, matches, exposure and lead. Runtime and timestamps vary. Saved hashes alone cannot establish independent test reproduction.

[Evidence](../../../reports/anomaly_detection_final/replay_verification.json)

## 16.16 — Batch and sequential equivalence

Compare one-row calls and chunks of 3, 4, 5, 6, 7, 11 and 15 rows against batch results. The 20-row synthetic stream exercises activation and interruptions. The first 64 validation rows include 33 scorable temporal positions. All 48 model, fixture and size combinations agreed. Full validation also matched the original episode helper in both modes.

**Interview question**  What remains unverified?

The scorer receives prepared inputs. An online history buffer must independently reproduce feature values, warm-up rules and segment boundaries.

[Evidence](../../../reports/anomaly_detection_final/chunked_alert_parity.csv)

## 16.17 — Computational measurements

Use perf_counter around each operation. Throughput is N/T rows per second for N observations in T seconds. T/N averages over a batch. Single-request latency requires separate calls. A 2,048-row batch reached about 211k, 77k and 196k rows/s for Global, IF-C and PCA-C. These are local timings without transport or streaming features.

**Interview question**  Why benchmark cold and warm separately?

A fresh process pays initialization costs. Retaining a verified engine avoids repeated loading. The filesystem cache can still be warm even in a fresh process.

[Evidence](../../../reports/anomaly_detection_final/computational_benchmark.csv)

## 16.18 — Failure handling and logs

Request errors reject invalid schema or mode. Fatal integrity failures prevent loading. Missing numeric inputs remain row-level interruptions. The machsense.anomaly logger attaches operation-specific attributes including model identity, counts, duration, exception category or reset reason. It does not log whole sensor records. Corrupt state requires an explicit reset.

**Interview question**  What would you monitor first?

Track unavailable rows separately from normal scores, then alert workload, reset reasons and latency by model version. A drop in alerts can also mean lost measurements.

[Evidence](../../../reports/anomaly_detection_final/error_handling_verification.csv)

## 16.19 — Automated tests

Discover existing suites with the approved Anaconda environment. Synthetic tests exercise typed inputs, trust failures, score direction, exact equality, time boundaries, JSON and independent streams. All 81 new cases and 193 previous cases passed with no errors or skips. Existing ordinary tests use synthetic inputs and historical metadata.

**Interview question**  Why test invalid requests explicitly?

Silent fallback could label an unavailable sensor normal. The negative tests verify that integrity failures surface before deserialization and malformed input is never treated as a healthy observation.

[Evidence](../../../reports/anomaly_detection_final/automated_test_summary.csv)

## 16.20 — Leakage and causality

The saved training references excluded both positive labels. Validation informed calibration and the shortlist. Notebooks 01 and 02 explored the entire dataset. Earlier exposure may have shaped hypotheses. Check the corrected common coverage fractions 260,842/262,665 and 362,179/364,956. All six corrected rows and the unaffected records reconciled.

**Interview question**  How strong is the audit?

Source checks, historical hashes and instrumented execution support a bounded claim. They cannot prove the absence of every past influence or verify a future streaming implementation.

[Evidence](../../../reports/anomaly_detection_final/reporting_correction_verification.json)

## 16.21 — Architecture boundary

Follow the architecture from historical training through trusted loading and named feature projection to score-only records and optional alert state. Event matching and exposure normalization belong to a separate offline path. The architecture document shows eleven diagrams, including future interfaces. Labels cannot enter the online score matrix.

**Interview question**  Where would future services attach?

A causal feature builder would supply prepared rows. A service could route ordered streams and persist outputs. Authentication, concurrency and delivery guarantees would require independent engineering.

[Evidence](../../../reports/anomaly_detection_final/governance_record.json)

## 16.22 — Reproducible package

Use the original repository layout with pinned runtime and verified artifact references. Run the synthetic example from the repository root. Its six timestamps go from pending through activation, missingness and a fresh pending run. No historical notebook execution or dataset is needed for the example. A clone without the trusted binaries cannot load the temporal candidates.

**Interview question**  Why use references instead of duplicate binaries?

One authoritative file avoids divergent copies. Portability then depends on restoring the exact trusted bytes and environment.

[Evidence](../../../reports/anomaly_detection_final/synthetic_example.json)

## 16.23 — Readiness assessment

The matrix separates verified research engineering from missing operational evidence. F4 had about 71% warning-window coverage. All three matched it, but none sustained a five-minute match. The saved lead and workload results answer different questions. Independent failures, complete maintenance logs, useful warning requirements and operator limits remain unresolved.

**Interview question**  Does a passing test suite establish deployment safety?

Tests establish behavior under specified inputs. They cannot establish safe response actions, adequate warning value, monitoring reliability or acceptance by maintenance staff.

[Evidence](../../../reports/anomaly_detection_final/production_readiness_matrix.csv)

## 16.24 — Final synthesis

All three frozen components remain independently usable for model-ready research inference. Global has the simplest explanation and lowest recorded F4 burden. IF-C warned earliest but briefly. PCA-C ranked F4 points best by ROC area and AP. No post-test rule selects a winner. The historical protocol and results remain unchanged.

**Interview question**  What is the next defensible engineering question?

Can an upstream causal feature builder reproduce the prepared inputs on independent streams with gaps and restarts? That verification requires a separate scope. No supervised or deployment work began.

[Evidence](../../../reports/anomaly_detection_final/final_research_conclusion.json)
