# MachSense AI — Step 13 · PCA reconstruction detectors

## 1. Executive summary

**Only temporal PCA detected F3.** Its first of three matched activations came 8 h 52 min 13 s before onset. The first two matches each lasted only one active reading after persistence. The final match lasted 89 seconds. These window matches warrant review against maintenance records. They do not establish that a specific fault was already present.

The workload comparison changes with the denominator. Temporal PCA produced 46 unmatched episodes versus 49 for the global benchmark on available observations. On common observations with matched normal point budgets it produced 45 versus 41. The apparent workload advantage over global scoring therefore does not hold under both controls. The temporal forest warned earlier but generated 86 unmatched episodes on that matched comparison.

**All results are conditional on documented-event coverage.** One partially monitored validation event cannot establish generalization. No final detector was selected.

[Primary results](../../../reports/pca/baseline_comparison.csv) · [Primary common population](../../../reports/pca/comparison/primary_common.csv) · [Matched common budget](../../../reports/pca/matched_alarm_budget_comparison.csv) · [Diagnostic full population](../../../reports/pca/comparison/budget_full.csv)

## 2. Completion and execution map

All 18 substeps completed sequentially. Code indices below are zero-based notebook JSON positions. Each new code cell follows an explanatory Markdown cell.

| Step | Cell | Work executed |
|---|---:|---|
| 13.1 | 292 | Established mathematical conventions, imports and reusable helper loader |
| 13.2 | 294 | Verified the three ordered schemas, binary checksums and registry |
| 13.3 | 296 | Audited projected data, domains and chronology |
| 13.4 | 298 | Matched historical training populations and validation coverage |
| 13.5 | 300 | Fitted independent training-only scalers |
| 13.6 | 302 | Fitted complete deterministic SVDs, selected dimensions and recorded rank |
| 13.7 | 304 | Reconstructed and scored both partitions |
| 13.8 | 306 | Verified additive contributions and explained bounded samples |
| 13.9 | 308 | Ran four test suites and real-data prefix checks |
| 13.10 | 310 | Evaluated 11 unique predefined subspaces |
| 13.11 | 312 | Calibrated normal-validation thresholds |
| 13.12 | 314 | Replayed historical scorers and derived the shared integer budget |
| 13.13 | 316 | Computed point metrics in four scenarios |
| 13.14 | 318 | Regenerated persistent episodes for each mask and threshold |
| 13.15 | 320 | Evaluated exposure and events, added activation explanations |
| 13.16 | 322 | Compared eight detectors and verified historical primary parity |
| 13.17 | 324 | Wrote trusted bundles and human-readable contracts |
| 13.18 | 326 | Replayed validation, reran tests and verified artifact integrity |

## 3. Files and execution boundaries

[Notebook 05](../../../notebooks/05_anomaly_detection.ipynb) gained cells 291–326. [src/pca_detector.py](../../../src/pca_detector.py) contains eligibility, scaling, fitting, dimension selection, projection, scoring, contributions and trusted loading. [tests/test_pca_detector.py](../../../tests/test_pca_detector.py) adds 45 synthetic tests. Outputs are in [reports/pca](../../../reports/pca/) and ignored [models/pca](../../../models/pca/).

To reproduce in a clean kernel run original cells **1, 3, 135, 165, 178**, then Step 13 only. The isolated execution harness used these prerequisites and all 18 new code cells with noninteractive plotting. It did not run the whole notebook. The helper loader imports the definitions from cells 248 and 280 without executing historical fitting or writing code. Runtime measurements were recorded by the harness. Markdown findings were added after execution without inserting simulated cell outputs.

## 4. Mathematical foundation

Let $X$ have $n$ eligible rows and $d$ features. Estimate $\mu_j=\sum_i x_{ij}/n$ and $\sigma_j^2=\sum_i(x_{ij}-\mu_j)^2/n$. Standardization gives $z_{ij}=(x_{ij}-\mu_j)/\sigma_j$. Subtract the fitted PCA center $m$ from the standardized rows to obtain $Z$. PCA solves $Cv_j=\lambda_jv_j$ for $C=Z^TZ/(n-1)$. Orthogonal eigenvectors represent uncorrelated directions of descending training variance. Uncorrelated coordinates need not be independent.

With $Z=U\Sigma V^T$, the columns of $V$ are principal directions and $\lambda_j=\Sigma_{jj}^2/(n-1)$. Let $V_k$ contain the first $k$ columns. Project $t=V_k^T(z-m)$ and reconstruct $\hat z=m+V_kt$. Residual $r=z-\hat z$ measures deviations from linear relationships. Flipping a direction and its coordinate together leaves the reconstruction unchanged.

## 5. Worked reconstruction

For two standardized channels, center zero and direction $(1,1)/\sqrt2$, the point (3,1) projects to $4/\sqrt2$. Its reconstruction is (2,2). Residual (1,−1) gives SPE 2, MSE 1 and 50% per channel. The point (100,100) lies on that line and reconstructs almost exactly. For retained eigenvalue 2 its theoretical T² is 10,000. The synthetic test verified near-zero MSE and T² above 9,000. Reconstruction alone is blind to this kind of extreme.

## 6. Controlled experimental design

A measures current analog relationships. B adds six switch axes to test whether operating information helps. C adds causal history without changing IF-C's feature order. The scaler and full unwhitened PCA were fitted once per experiment. Training variance alone determined the smallest dimension reaching 95%, capped at d−1. Other targets and thresholds are diagnostics. No setting was selected from F3. T² is never combined with MSE.

## 7. Exact ordered schemas

A and the first six columns of B and C are TP2, H1, DV_pressure, Reservoirs, Oil_temperature, Motor_current. B appends COMP, DV_eletric, Towers, MPG, LPS, Pressure_switch. The six-bit key is categorical diagnostic context only.

C appends these exact 24 columns after the raw six.

```text
TP2_change_6
DV_pressure_change_6
Reservoirs_change_6
Oil_temperature_change_6
Motor_current_change_6
TP2_rolling_mean_1min
DV_pressure_rolling_mean_1min
H1_rolling_std_5min
DV_pressure_rolling_std_5min
Reservoirs_rolling_std_5min
Motor_current_rolling_std_5min
TP2_lag_6
DV_pressure_lag_6
Reservoirs_lag_6
Motor_current_lag_6
TP2_ema_deviation_30
DV_pressure_ema_deviation_30
Reservoirs_ema_deviation_30
Oil_temperature_ema_deviation_30
Motor_current_ema_deviation_30
TP2_median_deviation_5min
H1_median_deviation_5min
DV_pressure_median_deviation_5min
Motor_current_median_deviation_5min
```

Ordered schema CSVs, IF manifest, estimator configurations, schema digests and registry families agreed. No selection or redundancy filtering was repeated.

## 8. Data quality

Projected 36 distinct sensor/history columns plus four metadata columns from train and validation only. The 838,521 training rows precede the 262,665 validation rows. Timestamps were unique and increasing. Segment IDs were nondecreasing. One same-segment gap over 20 seconds occurred in training and none in validation. Timestamps are datetime64[ns], segments int32, labels int8 and model inputs float32 before conversion. The constant failure_label reflects upstream exclusion of ongoing failures. No model channel was constant. No duplicate columns, infinite inputs or invalid switch domains were observed.

C had 87,984 missing cells affecting 5,917 training rows, and 27,023 missing cells affecting 1,823 validation rows. These positions retain unscorable status. There was no imputation. A and B had complete inputs.

## 9. Normal training populations

Both labels must equal zero. Require all selected inputs finite and binary channels exactly zero or one. Labels, timestamp and segment never enter fitting matrices. This is label-informed selection followed by unsupervised fitting.

| Model | Eligible | Excluded | Invalid inputs | Reference coverage | Segments |
|---|---:|---:|---:|---:|---:|
| A | 824754 | 13767 | 0 | 98.3582% | 189 |
| B | 824754 | 13767 | 0 | 98.3582% | 189 |
| C | 818991 | 19530 | 5917 | 97.6709% | 164 |

All matched the corresponding forests. Invalid inputs and target-based exclusions overlap. C lost 5,763 otherwise eligible rows. This affects fitted relationships as well as monitoring availability.

## 10. Training-only scaling

StandardScaler uses population variance with divisor n. PCA uses n−1 for covariance. Fit each scaler on exactly the same training rows as its PCA. Apply it unchanged to both splits. No whitening. Equalizing variance prevents a large numerical unit from dominating squared distances. The implementation checked finite positive scales and rejected SD at or below $10^{-12}\max(1,|\mu|)$ or artificial scale substitution. No controlled feature required removal.

## 11. Scaler findings

A's TP2 mean was 1.113199 and SD 2.993605 bar. H1 mean was 7.828012 and SD 3.060287 bar. C's oil-temperature mean was 59.9059°C with SD 6.2586°C. These are newly computed population moments on PCA references. Historical detector parameters remain untouched. See [A](../../../reports/pca/analog/scaler_parameters.csv), [B](../../../reports/pca/analog_digital/scaler_parameters.csv) and [C](../../../reports/pca/temporal/scaler_parameters.csv).

For a binary channel with prevalence p, variance is $p(1-p)$ and the standardized one is $\sqrt{(1-p)/p}$.

| Switch | p | Scale | Standardized one |
|---|---:|---:|---:|
| COMP | .866616 | .339989 | .3923 |
| DV_eletric | .134827 | .341539 | 2.5332 |
| Towers | .930859 | .253693 | .2725 |
| MPG | .860548 | .346418 | .4026 |
| LPS | .001992 | .044589 | 22.3826 |
| Pressure_switch | .993510 | .080301 | .0808 |

The rare LPS one and rare Pressure_switch zero can be extreme in standardized units. Their residuals depend on how much the retained directions explain.

## 12. Fitting methodology

The full eligible float64 reference was used for each deterministic full SVD with two numerical-library threads during fitting. No sample reduction, incremental approximation or randomized solver was needed. A separate 4,096-row seed-42 training sample supported visualization. The sample was not used to estimate components. The solver may center its own temporary matrix in place, leaving source frames unchanged.

## 13. Eigenvalues and effective rank

| Model | Leading eigenvalue | Last eigenvalue | PC1 share | PC2 share | SVD rank |
|---|---:|---:|---:|---:|---:|
| A | 3.025776 | .015548 | 50.43% | 25.46% | 6 |
| B | 6.206070 | .001657 | 51.72% | 14.56% | 12 |
| C | 9.874645 | 3.235e−16 | 32.92% | 21.33% | 30 |

Rank counts singular values above $\epsilon\max(n,d)s_1$. C's tiny last eigenvalue indicates near dependence despite full rank at this SVD tolerance. Historical lags, current levels and differences can be nearly deterministic combinations. The tiny tail was discarded. No retained primary subspace spanned the effective training rank.

## 14. Component selection

| Model | k at 80%, 90%, 95%, 99% | Primary retained | Discarded |
|---|---|---:|---:|
| A | 3, 4, 4, 5 | 96.3962% | 3.6038% |
| B | 4, 5, 7, 8 | 97.4779% | 2.5221% |
| C | 5, 8, 11, 17 | 95.1625% | 4.8375% |

All targets were attained below full dimension. A's 90% and 95% choices are identical. The cap prevents trivially reconstructing every vector. Retaining an entire lower effective rank could still yield almost zero training errors and unstable empirical calibration.

## 15. Loading interpretation

The stored unit directions are separate from covariance loadings $v_j\sqrt{\lambda_j}$. A's PC1 relates TP2 (+.910), motor current (+.847) and H1 (−.851). B contrasts COMP (+.977), MPG (+.972) and H1 (+.947) with DV_eletric (−.968) and TP2 (−.958). C emphasizes TP2 trailing mean (+.898), current TP2 (+.880) and motor current (+.831). Signs may flip globally. They indicate joint variation, not causal direction.

## 16. Reconstruction method

Compute $SPE=\sum_j r_j^2$ and primary $MSE=SPE/d$ in standardized space. Only presentation uses the inverse scaling relationship $\hat x_j=x_j-\sigma_jr_j$. Score valid observations in blocks of 16,384 and restore original positions. The output includes time, segment, MSE, SPE, T², status, model and ordered schema identifier. A fixed reduction order keeps prefix calculations stable. Raw numerical magnitudes cannot be interpreted across detector families as probabilities.

## 17. MSE distributions

| Split | Finite | Mean | SD | Min | Median | P90 | P95 | P99 | P99.9 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A train | 838521 | .03592 | .12197 | 4.04e−9 | .01620 | .07748 | .10606 | .22391 | 1.3980 | 7.9082 |
| A validation | 262665 | .03782 | .12895 | 2.51e−9 | .01484 | .07808 | .11813 | .25800 | 2.0871 | 5.7033 |
| B train | 838521 | .02513 | .08518 | 3.53e−6 | .00903 | .04526 | .06235 | .44099 | .8403 | 4.3137 |
| B validation | 262665 | .02959 | .09337 | 2.19e−5 | .00730 | .04672 | .07468 | .63343 | .8563 | 2.1075 |
| C train | 832604 | .04832 | .12222 | .000480 | .02564 | .10786 | .17612 | .35488 | 1.2405 | 31.3253 |
| C validation | 260842 | .08184 | .13888 | .000467 | .03779 | .24403 | .40728 | .40728 | 1.5768 | 7.7800 |

All valid scores were finite. These distributions include pre-failure observations. Normal-only calibration has a different denominator. C shows a substantial validation shift, including a repeated upper-tail score.

## 18. SPE and Hotelling diagnostics

$T^2=\sum_{l=1}^{k}t_l^2/\lambda_l$ uses only finite retained eigenvalues above the squared rank tolerance divided by n−1. With no valid eigenvalue it is undefined. It never enters the primary score.

| Model | Validation mean SPE | Median SPE | Mean T² | Max T² | MSE at max T² |
|---|---:|---:|---:|---:|---:|
| A | .22693 | .08906 | 4.9347 | 746.81 | .18188 |
| B | .35504 | .08755 | 11.1858 | 839.83 | .06531 |
| C | 2.45530 | 1.13358 | 14.0936 | 3488.42 | 2.26533 |

A and B's largest in-plane distances did not exceed their MSE thresholds. That is a real geometric blind spot. It does not establish that these observations were mechanical failures.

## 19. Feature contributions

For channel j report $r_j$, $r_j^2$, $r_j^2/d$ and $100r_j^2/SPE$ where SPE is positive. Percentages are undefined at zero. Every valid validation row passed both sum checks within 1e−12. Detailed samples combined peaks, evenly spaced warning rows, seed-42 normal controls and activations. Unique counts were 134, 115 and 147 for A, B and C. Contributions describe reconstruction mismatch, not physical cause.

At each model's highest F3-window MSE, A's largest term was Motor_current at June 4 18:01:51 (+1.986 SD, 61.21%). B's was TP2 at June 4 22:54:37 (+2.575 SD, 34.70%). C's was H1_median_deviation_5min at June 5 07:23:18 (+3.437 SD, 21.06%). B's digital channels together contributed 23.40% of all validation SPE, 25.74% above threshold and 12.25% in F3's window. Digital channels did not dominate total error.

## 20. Sensor-family contributions

C's [family table](../../../reports/pca/temporal/sensor_family_contributions.csv) groups squared residuals by the source sensor. More derivatives give a channel more opportunities to contribute. At the first matched activation the largest individual term was TP2_ema_deviation_30 at 11.67%. The following totals show why the family view matters.

| Family | Inputs | SPE sum | Mean per input |
|---|---:|---:|---:|
| TP2 | 6 | 5.5683 | .9280 |
| DV_pressure | 7 | 1.4130 | .2019 |
| H1 | 3 | 2.2171 | .7390 |
| Reservoirs | 5 | 1.2600 | .2520 |
| Oil_temperature | 3 | 2.4461 | .8154 |
| Motor_current | 6 | 2.1297 | .3550 |

At the warning peak H1 supplied the largest individual term while the TP2 family contributed the largest total (14.6512). Correlated inputs share error and are not independent fault causes.

## 21. Component sensitivity

[Complete distributions and point metrics](../../../reports/pca/component_sensitivity.csv). These diagnostic counts came from training only. Every row below uses its own normal-validation P99. Repeated A dimensions were scored once.

| Model | k | Train mean | Validation mean | P99 cutoff | ROC area | AP |
|---|---:|---:|---:|---:|---:|---:|
| A | 3 | .10091 | .15037 | .66978 | .32940 | .02253 |
| A | 4 | .03592 | .03782 | .25993 | .50290 | .03191 |
| A | 5 | .00257 | .00302 | .04936 | .42105 | .02804 |
| B | 4 | .17082 | .20170 | 2.18153 | .37485 | .02461 |
| B | 5 | .09438 | .13945 | .96453 | .35942 | .02357 |
| B | 7 | .02513 | .02959 | .63343 | .47567 | .02992 |
| B | 8 | .00958 | .01312 | .55449 | .39506 | .02572 |
| C | 5 | .17832 | .26043 | 1.66361 | .37991 | .02505 |
| C | 8 | .09504 | .14949 | .61785 | .35856 | .02385 |
| C | 11 | .04832 | .08184 | .40728 | .39759 | .02551 |
| C | 17 | .00855 | .01356 | .11143 | .39359 | .02679 |

More directions decrease residual energy but did not consistently improve discrimination. None of these diagnostic findings changed the primary model.

## 22. Calibration

Use finite validation scores with both labels zero. Interpolate linearly at zero-based sorted position $(n-1)q$. Use strict greater-than. A and B had 253,949 normal calibration rows and C had 252,126.

| q | A | B | C |
|---|---:|---:|---:|
| .90 | .078320 | .047108 | .252085 |
| .95 | .119101 | .075722 | .407285 |
| .975 | .187722 | .174786 | .407285 |
| **.99** | **.25993162245711826** | **.6334304826400338** | **.4072845704205488** |
| .995 | .538669 | .633430 | .533617 |
| .999 | 2.142610 | .861098 | 1.582966 |

## 23. Score ties

A had no ties at the six interpolated thresholds. B had 3,711 at both P99 and P99.5, all in 000000. C had 14,951 at P95, P97.5 and P99. Of these, 11,940 were in 011001 and 3,011 in 000000. Strict comparison excludes equality. Observed normal exceedances were 2,540 (1.00020%), 501 (0.19728%) and 2,230 (0.88448%). The finite-sample effect is small for A. Ties explain much larger differences in B and C.

## 24. Matched alarm budgets

[Budget evidence](../../../reports/pca/diagnostics/budget.csv). The eight-way intersection contained 260,842 valid rows with 252,126 normal. Replaying global scoring at 3.1443386793426074 gave **2,184** normal exceedances, or **0.866234%**. For each sorted unique score u count $n-\#(A\le u)$. Choose the smallest cutoff whose count does not exceed the cap. Retain the original global cutoff and never divide ties.

| Model | Diagnostic cutoff | Count | Shortfall | Ties | Achieved % | Episodes | Unmatched/day |
|---|---:|---:|---:|---:|---:|---:|---:|
| Global | 3.144339 | 2184 | 0 | 29 | .86623 | 42 | 1.34467 |
| State | 11.584868 | 467 | 1717 | 3706 | .18522 | 1 | .03280 |
| IF-A | .618741 | 2184 | 0 | 1 | .86623 | 16 | .52475 |
| IF-B | .670118 | 1966 | 218 | 3706 | .77977 | 12 | .39356 |
| IF-C | .589775 | 2184 | 0 | 1 | .86623 | 92 | 2.82054 |
| PCA-A | .255618 | 2184 | 0 | 1 | .86623 | 11 | .36077 |
| PCA-B | .633430 | 500 | 1684 | 3706 | .19831 | 6 | .19678 |
| PCA-C | .411426 | 2184 | 0 | 1 | .86623 | 48 | 1.47586 |

The matched diagnostic on larger available populations gave 50, 2, 26, 22, 92, 27, 6 and 48 episodes respectively. The common cap is not guaranteed on larger populations. For instance PCA-A's full normal rate rose to about 1.039%. Temporal clustering changes workload even when point counts match.

## 25. Primary point evaluation

| Metric | PCA-A | PCA-B | PCA-C |
|---|---:|---:|---:|
| TP / FP | 43 / 2540 | 8 / 501 | 53 / 2230 |
| TN / FN | 251409 / 8673 | 253448 / 8708 | 249896 / 8663 |
| Precision % | 1.6647 | 1.5717 | 2.3215 |
| Recall % | .4933 | .0918 | .6081 |
| Specificity % | 98.9998 | 99.8027 | 99.1155 |
| F1 | .00761 | .00173 | .00964 |
| Balanced accuracy | .49747 | .49947 | .49862 |
| ROC-AUC | .50290 | .47567 | .39759 |
| Average precision | .03191 | .02992 | .02551 |
| Positive prevalence % | 3.3183 | 3.3183 | 3.3415 |
| Scoring coverage % | 100 | 100 | 99.3060 |

Precision is TP/(TP+FP), recall TP/(TP+FN), specificity TN/(TN+FP), F1 2TP/(2TP+FP+FN) and balanced accuracy the mean of recall and specificity. Undefined ratios remain missing. ROC area measures pairwise ranking with half credit for ties. Average precision weights precision by recall increments. All AP values are below prevalence. Positive observations are 8,716 correlated rows from one warning window. Ordinary accuracy would be dominated by negatives.

## 26. Persistence

A strict exceedance must continue for at least 30 elapsed seconds. Timestamp gaps over 20 seconds, segment changes, unscorable rows and nonexceedances break the run. A normal switch transition does not. The reused helper verified every activation against independently tracked start times.

| Model | Raw | Active | Suppressed | Suppression % |
|---|---:|---:|---:|---:|
| A | 2583 | 1006 | 1577 | 61.05 |
| B | 509 | 217 | 292 | 57.37 |
| C | 2283 | 1091 | 1192 | 52.21 |

## 27. Episode generation

Group continuous active readings. Verify chronological activation, unique episode IDs, one continuity block per group and complete active-row accounting. Active duration is last active timestamp minus activation, excluding the initial 30-second qualification. Median / maximum active seconds were 169 / 2,945 for A, 14.5 / 1,665 for B and 89 / 1,913 for C. Each table includes active counts, scores, state composition and modal largest residual feature.

## 28. Documented event evaluation

Read the saved exclusive B = 2020-07-11 00:00:00, assumed G = 2020-07-10 23:59:56 and horizon H = 24 h. Require $t+H<B$ and $t+H\le G$. Each valid adjacent interval contributes $\max(0,\min(b,B-H,G-H)-a)$ seconds. Establish continuity before removing unscorable rows. Do not subtract a second horizon from prediction eligibility.

An activation in $[f-H,f)$ matches the earliest qualifying onset f. Zero coverage is separate from a miss. All three models had one documented and eligible partial window with 86,394 seconds of coverage (99.9931%), zero zero-coverage events and no unevaluable episodes. F3 began June 5 at 10:00. A and B missed it and have undefined lead time.

| C activation on June 5 | Lead seconds | Active observations | Active seconds | Representative residual |
|---|---:|---:|---:|---|
| 01:07:47 | 31933 | 1 | 0 | TP2_ema_deviation_30 |
| 07:22:28 | 9452 | 1 | 0 | DV_pressure_median_deviation_5min |
| 09:51:09 | 531 | 10 | 89 | DV_pressure_median_deviation_5min |

These are three matches for one failure. The longer final episode began 20 seconds after the global activation. The early single-reading activations deserve separate operational review.

## 29. Operational performance

A and B retained all 2,652,559 eligible seconds (30.700914 days). C retained 2,634,392 (30.490648 days), or 99.3151% of v2 exposure. All warning rows remained available. Unmatched counts describe absence of a qualifying documented match and are not confirmed physical false alarms. Episode precision is matched divided by matched plus unmatched. Exposure-adjusted workload is unmatched count divided by eligible seconds/86,400.

## 30. Primary comparison with historical candidates

| Model | ROC | AP | Detected | Lead s | Episodes | Matched | Unmatched | Episode precision % | Unmatched/day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Global | .40515 | .02710 | 1 | 551 | 50 | 1 | 49 | 2.00 | 1.59604 |
| State | .45375 | .02815 | 0 | — | 2 | 0 | 2 | 0 | .06514 |
| IF-A | .34017 | .02337 | 0 | — | 26 | 0 | 26 | 0 | .84688 |
| IF-B | .34622 | .02328 | 0 | — | 22 | 0 | 22 | 0 | .71659 |
| IF-C | .38319 | .02790 | 1 | 46338 | 114 | 6 | 108 | 5.26 | 3.54207 |
| PCA-A | .50290 | .03191 | 0 | — | 27 | 0 | 27 | 0 | .87945 |
| PCA-B | .47567 | .02992 | 0 | — | 6 | 0 | 6 | 0 | .19543 |
| PCA-C | .39759 | .02551 | 1 | 31933 | 49 | 3 | 46 | 6.12 | 1.50866 |

The historical point and operational fields were reproduced against the saved primary comparison. On common rows the primary episode counts in table order were 42, 1, 16, 12, 114, 11, 6, 49. PCA-C therefore produced 46 unmatched versus 41 for global on identical primary monitoring. On common rows PCA-A/B/C had ROC areas .50461/.47713/.39759 and AP .03240/.03028/.02551. Common prevalence was .033415. See the linked comparison tables for all counts, denominators, runtime and complexity fields.

## 31. Corresponding forest comparisons

A improved ranking over IF-A but still missed F3, with one more available-population episode. B improved ranking over IF-B and reduced workload. Ties account for much of the quiet behavior. C improved ROC area slightly against IF-C while losing average precision and 14,405 seconds of earliest lead. It had 62 fewer unmatched episodes at primary settings and 41 fewer on shared budget.

Using the prior state-support definition, unsupported modes accounted for 910/2,583 raw and 839/1,006 persistent A rows, 371/509 raw and 217/217 persistent B rows, and 411/2,283 raw and 351/1,091 persistent C rows. Sparse modes dominated persistent activity in A and B despite digital terms not dominating B's total energy. This distinction matters when deciding what to investigate.

## 32. Figure guide

The [plot directory](../../../reports/pca/plots/) contains 28 verified PNGs. For grouped filenames the suffixes are analog, analog_digital and temporal, respectively.

| Figure | Interpretation |
|---|---|
| scaling_analog | Native units differ. Standardization balances training scale before measuring distance. |
| scaling_analog_digital | Standardized switches remain discrete. Their correlation structure explains shared directions. |
| scaling_temporal | Repeated histories produce correlated blocks and a very small terminal eigenvalue. |
| binary | LPS has the lowest one prevalence and smallest switch scale. |
| spectrum_analog | Four directions preserve 96.40%. Current and pressure load together. |
| spectrum_analog_digital | The first direction captures 51.72% and separates several switches. |
| spectrum_temporal | Variance spreads across more directions. Eleven reach the primary target. The PC scatter shows only two. |
| errors_analog | Lower validation median but larger P99 than training. The extreme T² row sits below the MSE threshold. |
| errors_analog_digital | A visible score mass influences P99. Binary context need not create large residuals. |
| errors_temporal | Elevated validation median and repeated upper-tail values. TP2 identity plots show physical reconstruction, while alerting uses standardized errors. |
| warning_peak_analog | Motor current contributes 61.21% of the peak warning error. |
| warning_peak_analog_digital | TP2 contributes 34.70%. No sustained warning follows. |
| warning_peak_temporal | H1 median displacement is the largest channel, TP2 the largest family. |
| activation_analog | First available activation has a positive motor-current residual near 1.04 SD. It is unmatched. |
| activation_analog_digital | First activation has a negative motor-current residual near −2.86 SD. It is unmatched. |
| activation_temporal | First matched activation shows several families sharing the score. |
| sensitivity | Mean error decreases as dimensions increase. Ranking does not improve monotonically. |
| calibration | Strict upper tails show large ties in B and C. |
| ranking | All eight common AP values remain below prevalence. PCA-A is closest to chance ROC ranking. |
| points | Confusion matrices and histograms reveal extensive overlap. Sensitivity curves are descriptive. |
| persistence | C retained the most active rows. Daily bars show counts without exposure adjustment. |
| warning_1440 | A/B/C had 43/8/53 raw and 0/0/12 active warning rows. |
| warning_30 | Neither A nor B crossed threshold. C crossed 16 times. Pressure and mode traces give physical context. |
| warning_10 | C's ten active samples spanned two switch modes. Mode changes did not reset persistence. |
| operations | Available-row C burden is slightly below global, with some exposure lost. |
| budget | After matching exposure and normal budget the burden ordering reverses. |
| paired | PCA improved ROC area against each corresponding forest. Event utility did not follow consistently. |
| cost | PCA scoring was faster than forest scoring locally. The plot uses detector-only serialized sizes before contract packaging. |

Training scatters and residual panels use bounded samples. Mode boxes use up to the first 2,000 valid rows per mode and hide outlier markers. They are not population tail estimates. Inspect the full numeric distributions before drawing conclusions.

## 33. Executed automated checks

[Validation summary](../../../reports/pca/validation_test_summary.csv). Both the pre-calibration and post-reload gates passed 45 PCA, 27 forest, 26 state and 12 evaluation tests. That is **110 tests per gate**, no skips, failures or errors.

The PCA suite covers ordered schemas, missing and extra columns, duplicates, metadata and target exclusion, invalid values, reference eligibility, constants, known means and scales, centering, orthogonality, selection and cap, known projection, inverse mapping, signed residuals, SPE, MSE, nonnegativity, additivity, zero percentages, T², degenerate eigenvalues, off-plane ranking and in-plane blindness. It checks determinism, frozen parameters, prefix and future invariance, label independence, alignment, no input mutation, missing-row preservation, strict thresholds, schema hashes, library agreement and serialization.

Run tests with the recorded Anaconda interpreter, for example:

```powershell
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_pca_detector.py
```

## 34. Temporal integrity and leakage

Static inspection verified the ordered historical IF-C schema, registry families and [saved temporal audit](../../../reports/final_temporal_causality_summary.csv). Segment-local trailing windows, lagged changes, EWM and median deviations require causal preprocessing. No upstream features were regenerated. The real-data prefix test compared 4,096 rows against each full PCA stream exactly. Library transforms and truncated inverse transforms agreed on 4,096 sampled validation rows per experiment within 1e−12. These verify frozen scoring, not every upstream transformation.

Training alone supplied means, scales, eigenvectors and dimensions. Normal validation scores alone supplied primary and diagnostic thresholds. F3 was used for reporting only. Test observations were never read. These are development metrics because calibration and evaluation share validation.

## 35. Serialization and replay

[Local models](../../../models/pca/) contain pca_analog.joblib, pca_analog_digital.joblib and pca_temporal.joblib. Each contains the scaler, complete PCA basis, rank, retained count and inference contract. External JSON includes the file digest, ordered feature hash, exact numerical parameters, environment, threshold settings and preparation provenance. Loading pickle/joblib can execute arbitrary code. Only load trusted local artifacts. Checksums detect changes against a trusted record but do not certify provenance.

```python
from pathlib import Path
import json
from src import pca_detector as pc

cfg = json.loads(Path("reports/pca/analog/model_configuration.json").read_text())
model = pc.load_trusted(Path(cfg["artifact"]), cfg)
out = pc.score(model, frame[["timestamp", "segment_id"] + cfg["features"]])
raw = out.anomaly_score.gt(cfg["threshold"])
```

Downstream processing still needs continuity and elapsed persistence. C needs the upstream temporal pipeline. No live streaming inference is claimed.

All 262,665 validation positions per fresh bundle matched. Across standardized inputs, projections, reconstructions, residuals, squared terms, percentages, MSE terms, SPE, MSE and T², maximum absolute and relative differences were **0.0** for each model. Relative comparisons exclude zero denominators. All missing positions, statuses, timestamps and schemas matched. No changes at the primary, six percentile or matched-budget decisions. Tolerances were 1e−12 absolute and relative in the same runtime.

## 36. Measured runtime

| Model | Scale fit s | PCA fit s | Train score s | Validation score s | Full replay audit s | Bundle bytes |
|---|---:|---:|---:|---:|---:|---:|
| A | .0435 | .2108 | .3419 | .1006 | 1.7058 | 6043 |
| B | .0845 | .2868 | .5610 | .1496 | 2.4588 | 8840 |
| C | .2387 | 1.0786 | .9768 | .3201 | 3.8804 | 25890 |

Fresh historical validation calls took approximately .082/.231/1.692/1.719/1.790 seconds for global, state and forests A/B/C. Existing global and state fit times are unavailable. The saved forest timings were used for historical fit cost. PCA cost scales roughly with d times k for each projection and reconstruction. Timings exclude temporal feature generation. Full replay includes repeated intermediate computations and comparisons.

## 37. Memory and checkpoint audit

The float64 reference payloads were 39,588,192, 79,176,384 and 196,557,840 bytes. Four-matrix preflight estimates were 158,352,768, 316,705,536 and 786,231,360 bytes with at least 2.16 billion available before each SVD. Input projections and output bytes are in data_quality.csv and scoring_coverage.csv. The process peak includes libraries, plotting, arrays and resident results. It is not per-stage incremental allocation.

| Phase | Seconds | Peak MiB so far | Verified |
|---|---:|---:|---|
| Foundation | 7.783 | 916.87 | Reference, schemas, chronology and scaling |
| Development | 12.591 | 1140.91 | SVD, subspace, reconstruction and contributions |
| Calibration | 19.909 | 1140.91 | Tests, prefixes, diagnostic dimensions and shared cap |
| Evaluation | 20.007 | 1140.91 | Points, continuity, event interpretation and exposure |
| Comparison | 2.760 | 1140.91 | Eight candidates and historical parity |
| Serialization | 10.369 | 1140.91 | Full replay, integrity and regression tests |

[Checkpoint log](../../../reports/pca/phase_checkpoints.csv). Total measured phase execution was 73.42 seconds excluding development pauses. The combined historical paths and contents, including forest binaries, matched SHA-256 `a9807669c8cdbee5a9cdfe702eb3c88cea3480fd8f3cfc16fc0029276ce3f6f7` at every checkpoint.

## 38. Environment

Anaconda Python 3.13.5, NumPy 2.1.3, pandas 2.2.3, scikit-learn 1.6.1, SciPy 1.15.3, joblib 1.4.2, PyArrow 19.0.0, Matplotlib 3.10.0 and psutil 7.2.2. No package changes.

## 39. Interview questions and answers

1. **Why center?** PCA should describe variation around the reference mean rather than distance from the origin.
2. **Why standardize?** A high-unit channel could otherwise dominate squared distance.
3. **Why two variance denominators?** StandardScaler uses population moments. PCA reports sample covariance eigenvalues.
4. **What does an eigenvector represent?** A direction of variation in standardized feature space.
5. **What does its eigenvalue measure?** Training sample variance along that direction.
6. **Why use SVD?** It obtains orthogonal directions directly without explicitly forming the covariance matrix.
7. **Why can signs flip?** Both signs describe the same line. The coordinate flips with the basis vector.
8. **Does orthogonality guarantee independence?** No. Linear decorrelation does not eliminate nonlinear dependence.
9. **Why avoid whitening here?** The experiment retains ordinary orthogonal reconstruction geometry and separately diagnoses leverage.
10. **Why cap k below d?** A complete basis reconstructs arbitrary finite vectors almost exactly.
11. **What if k reaches effective rank?** Training errors may approach numerical noise even with k below d.
12. **Why keep the fitted center after scaling?** It preserves the exact fitted transformation including floating-point residual offsets.
13. **How do SPE and MSE differ?** MSE divides summed squared residuals by feature count.
14. **Is MSE a probability?** No. It measures standardized distance outside a learned plane.
15. **What can reconstruction miss?** Extreme points parallel to the retained plane.
16. **What does T² add?** A variance-weighted measure of position within that plane.
17. **Why exclude invalid eigenvalues?** Division by a tiny or zero variance can produce unstable leverage.
18. **Why can binary inputs matter disproportionately?** Small Bernoulli variance amplifies the rare value.
19. **Why avoid ordinal switch encoding?** Consecutive integers do not imply similar switch patterns.
20. **Why is a residual contribution exact but not causal?** Squared terms sum algebraically while physical mechanisms may involve several channels.
21. **Why report family means?** A family with more derived columns has more chances to accumulate error.
22. **Why preserve missing positions?** Removing them too early can create false continuity.
23. **Why use seconds?** Irregular sampling makes a fixed row count an unreliable duration.
24. **Why can P99 yield far fewer alerts than 1%?** Strict exceedance excludes every observation at a tied cutoff.
25. **Why use a common integer cap?** It fixes the eligible population and avoids fractional count ambiguity.
26. **Why rebuild episodes for common rows?** A newly excluded observation can interrupt a previously continuous alert.
27. **Why is missed lead time undefined?** No qualifying activation exists from which to subtract.
28. **Why is one warning event insufficient?** Repeated samples from one failure are correlated and do not represent independent operating histories.
29. **Why replay intermediate arrays?** Final scores alone could conceal compensating changes in preprocessing and reconstruction.
30. **Why trust the model source separately from its checksum?** An attacker could replace both file and digest.

## 40. Limitations and unresolved issues

The assumed ground-truth endpoint is not independent proof of maintenance-log completeness. Large score ties deserve a source-data review, especially the repeated C values in two switch modes. No physical cause for those repetitions has been established. Small state populations, segment concentration, near dependence and representation changes complicate inference. A single early qualifying activation may be incidental. Replay verifies this runtime only. Streaming and upstream temporal-generation parity remain unverified. Notebook cell 6 has an existing missing-ID warning. It was left unchanged.

## 41. Git and artifact scope

Branch `feature/state-aware-anomaly-detection`, starting HEAD `3f90897`. The tracked diff adds 1,136 notebook lines without deletions. The original 291 cells equal HEAD. New files include the PCA module, tests, this report, 149 CSVs, nine JSONs and 28 PNGs. The [integrity manifest](../../../reports/pca/artifact_integrity_manifest.json) excludes itself and the separately finalized checkpoint log. All three joblib files are covered by the existing models/ ignore rule. Five earlier untracked reports remain untouched. Notebook JSON and Python syntax were checked. Git diff --check passed with a Windows line-ending advisory. No commits or pushes.

## 42. Final assessments

- **PCA-A — Mixed performance.** Strongest common ranking here, but near chance. It missed F3 and yielded one more episode than IF-A. It cannot replace the global warning on this evidence.
- **PCA-B — Deteriorated for early warning relative to global.** Fewer episodes and higher ranking than IF-B, but no F3 detection and substantial tie-driven underuse of the point budget.
- **PCA-C — Mixed performance.** Earlier than global, later than IF-C. Much lower workload than IF-C. Slightly higher unmatched burden than global on identical monitoring and budgets. Ranking and AP remain weak.

These assessments concern this development period only. No final model selection was made.

## 43. Recommended next actions

Review the two single-active-reading C matches with maintenance staff and trace repeated score masses to their underlying telemetry. Confirm whether maintenance records cover all validation intervals. Agree on operational costs for missed warnings, nuisance workload and useful warning duration before any formal model selection. Keep the test partition locked. No Step 14 work was performed.
