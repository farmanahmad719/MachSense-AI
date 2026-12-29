# MachSense AI · Notebook 06 · Step 2

**Target verification passed for historical reproduction. Supervised evaluation remains PENDING_HUMAN_APPROVAL.** Use each horizon’s processed timestamps as its population. The 24-hour table is incomplete for shorter targets. Maintenance-log completeness remains unverified.

[Executed continuation notebook](notebooks/06_failure_prediction_step_02.ipynb) · [Specification](reports/failure_prediction/target_verification/v1/target_specification.json) · [Evidence](reports/failure_prediction/target_verification/v1/)

## Scope and provenance

Step 1 records the entire original Notebook 06 in its integrity manifest. Step 2 therefore lives in a companion notebook. Its four code cells were executed in order in a shared Python namespace and their printed outputs captured. The original notebook and Step 1 evidence remain unchanged. Run the continuation from the repository root or notebooks directory with the Step 1 Anaconda environment.

The verifier checks saved input digests, reuses Step 1 event support, counts and historical split metadata, and reads selected columns only from processed and model-ready train and validation files. Only saved metadata supplies the final sensor endpoint. No later observations or labels, raw data or combined feature files were loaded. No fitting, optimization, resampling or dataset writes occurred.

## Target contract and endpoints

Notebook 03 cells 55–56, 61, 63 and 72 (zero-based) establish inclusive active intervals, descending onset assignment, horizon labels and split masking. Step 2 independently searches sorted onsets strictly to the right of each timestamp. An eligible sample is positive for t < f ≤ t + H and negative otherwise. Any active sample, t + H ≥ B or t + H > G gives an unavailable target, including when an onset is already known. B is June 1 for training and July 11 for validation, both midnight in the recorded 2020 clock. The specification lists each exclusive observation cutoff B − H.

Historical G is the saved sensor endpoint of September 1, 2020 at 03:59:50. No independent record establishes uninterrupted maintenance reporting through G. The checks reproduce documented labels under this assumption. A verified operational label requires continuous log coverage over the forecast window. Missing evidence requires abstention. Final censoring was checked through implementation review and synthetic equality and overrun cases. No final-partition rows were used.

[Eligibility and boundary details](reports/failure_prediction/target_verification/v1/target_eligibility_summary.csv) include counts for active and nonactive boundary exclusions. All eight split-horizon combinations agree with Step 1 counts. No active-mask differences, nullable target differences or inversions were found. Adjacent horizons were compared only where both labels are available. One actual sample sat exactly at a maturity cutoff, July 10 at midnight for validation 24 h. Its label was unavailable as required.

## Alignment and missing rows

Notebook 04 cells 280–283 define the saved 24-hour population. We selected inactive processed rows with valid 24-hour labels, required nonmissing unique increasing timestamps on each side, compared both set differences and ordered timestamps, then checked segment, split, active flag and 24-hour label by timestamp. All 838,521 training and 262,665 validation keys matched exactly. [Alignment evidence](reports/failure_prediction/target_verification/v1/timestamp_alignment.csv)

| Horizon | Eligible train | Eligible validation | Absent from ready train | Absent from ready validation |
|---|---:|---:|---:|---:|
| 1 h | 845,513 | 269,708 | 6,992 | 7,043 |
| 6 h | 843,698 | 268,966 | 5,177 | 6,301 |
| 12 h | 841,518 | 266,787 | 2,997 | 4,122 |
| 24 h | 838,521 | 262,665 | 0 | 0 |

![Eligible negatives omitted from the 24-hour table](reports/failure_prediction/target_verification/v1/excluded_rows.png)

Counts are eligible timestamps absent from the model-ready index. They overlap across horizons and should not be summed. All are historical negatives near the split ends. An inner join would inflate prevalence and remove monitored exposure. Counts reflect sampling gaps and cannot be converted directly to hours.

## Causal feature alignment

For each horizon, retain a unique key of split and timestamp plus segment identity. Calculate trailing features on ordered authorized history before applying the target mask. Join by key one-to-one, verify segment equality and keep unmatched flags. Reset at segment and fold boundaries, keep warm-up missingness explicit and avoid interpolation from future rows. Recompute any learned selection, imputation and state references inside future training folds only. No such fitting was performed here.

We checked the Notebook 04 cell 11 lag rule in memory. Shift each sensor by its indicated number of observations inside a segment and cast to float32. Compare by timestamp with the 33 saved lag columns. An initial comparison miscounted paired NaNs as differences. The corrected check treats paired missing values as agreement, reports them separately and rejects one-sided missingness. Of 27,671,193 training and 8,667,945 validation comparisons, 123,216 and 38,789 respectively were missing on both sides. Zero discrepancies remained. [Column evidence](reports/failure_prediction/target_verification/v1/lag_checks.csv)

For each shorter horizon, 120 excluded training and 60 excluded validation rows lack at least one finite lag. All other extra keys have all 33 finite lags in the diagnostic calculation. There are no saved counterparts on these extra rows. This checks feasibility for lag inputs only. Other features, including rolling statistics, fold-specific references and post-maintenance exclusions, need separate checks before use. No mixed-partition feature store was opened and no feature matrix was saved.

## Reproduction and review

The [15 focused synthetic tests](reports/failure_prediction/target_verification/v1/automated_tests.txt) passed with zero failures or skips. They cover shifted equal-size populations, duplicates, missing or reversed keys, payload errors, target boundaries, missing endpoints, nesting, shorter eligibility, paired missingness, lag resets and path restrictions. The new checks are in [verify_targets.py](scripts/verify_targets.py). Run the notebook to recompute and compare the saved aggregates without rewriting them. Run the tests from the repository root with the following command.

```powershell
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_target_verification.py -v
```

The [integrity record](reports/failure_prediction/target_verification/v1/manifest.json) covers the new deliverables and comparison counts for preserved files. No change to historical labels or the supervised protocol is recommended. Stop at Step 2 for mentor review.
