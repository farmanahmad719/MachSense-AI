# Notebook 06 · Step 15 · Independent evaluation feasibility

**INDEPENDENT_VALIDATION_NOT_AVAILABLE**

Current ceiling for all 96 supervised configurations is reproducible offline candidate within the experimental research scope. No independent supervised validation, field qualification, safety certification or deployment approval exists.

[Historical audit](reports/failure_prediction/independent_evaluation/v1/independence_audit.md) · [Event support](reports/failure_prediction/independent_evaluation/v1/event_support_summary.csv) · [Evidence gaps](reports/failure_prediction/independent_evaluation/v1/evidence_gap_matrix.csv) · [Readiness](reports/failure_prediction/independent_evaluation/v1/readiness_assessment.json)

## What is independent?

![Development roles](reports/failure_prediction/independent_evaluation/v1/plots/support.png)

F1 trains both folds. F2 is evaluated in May and enters the next training history. F3 is the second development outcome. The two evaluations are dependent and had already been examined before this operational review. Earlier EDA touched the wider record and the anomaly project examined the final event under separate authorization. A chronological boundary cannot undo historical exposure. This audit used existing reports only. It neither opened the supervised holdout nor evaluated F4.

[Historical timeline](reports/failure_prediction/independent_evaluation/v1/plots/history.png) · [Proposed future timeline](reports/failure_prediction/independent_evaluation/v1/plots/prospective.png) · [Readiness stages](reports/failure_prediction/independent_evaluation/v1/plots/readiness.png) · [Evidence-gap matrix](reports/failure_prediction/independent_evaluation/v1/plots/gaps.png)

Millions of sensor readings can still describe only a few trajectories. Neighboring samples overlap in features and prediction windows. Failure clusters share wear, regimes and repairs. Maintenance can intervene before onset and alter outcomes. Asset identity, operator practice, rare event mix and incomplete records limit transfer. Unknown reporting completeness prevents equating a negative label with verified health.

## Uncertainty and study size

- **Point-level** variation concerns timestamp ranking and error rates. Adjacent samples violate independent Bernoulli assumptions. Future block methods require physically defensible dependence lengths and enough separate blocks.
- **Event-level** uncertainty concerns detection and lead. An exact binomial interval is appropriate only for a prespecified common detection probability and independent trials with unambiguous coverage and outcomes. For k successes in n trials, two-sided Clopper–Pearson limits use beta quantiles at α/2 with (k,n−k+1) and 1−α/2 with (k+1,n−k). Use boundary values 0 and 1 where required. Exact intervals can be conservative and cannot repair selection bias.
- **Clustered outcomes** require resampling whole independent event histories, including their windows and linked exposure, when enough representative event clusters exist. Overlapping episodes or recurrent failures may require grouping by repair cycle. Assess workload with representative non-event exposure too.
- **Cross-asset** uncertainty requires enough independent assets. An asset-clustered bootstrap resamples assets with all their observations and events intact. Define asset versus exposure weighting first. Few assets or shared site conditions can invalidate the approximation.
- **Temporal transfer** concerns future drift. Repeated forward studies across seasons, policy changes and regimes are needed. Resampling past windows cannot simulate an unobserved operating shift.

No interval was computed from these dependent development results. Design event and asset counts from owner-defined targets, acceptable precision, censoring, expected clustering, operating mix and desired assurance. There is no universal minimum.

## Proposed path

[Prospective protocol](reports/failure_prediction/independent_evaluation/v1/prospective_evaluation_protocol.md) · [Machine-readable version](reports/failure_prediction/independent_evaluation/v1/prospective_evaluation_protocol.json) · [Unsigned owner template](reports/failure_prediction/independent_evaluation/v1/operational_acceptance_template.md)

Isolate future periods or assets under independent custody. Preregister the frozen pipeline, endpoints and owner requirements. Verify maintenance onset, release and reporting gaps. Run authorized shadow monitoring with availability, delay and operator-response logging. Assess outcomes only after full maturity. Separate inner event-aware expanding-window development, future calibration and outer transfer studies. Any new adaptation requires an independent protocol. Engineering gates include live data validation, rollback, monitoring, incident response and independent safety review.

Canonical UTF-8 JSON uses sorted keys, compact separators and a final LF. SHA-256 is bfd7156eba89d997ad75c0d76336a7e544e9d119c363eb0101d2049f9a788e01. Run python -B -m unittest discover -s tests -p test_independent_review.py in the recorded environment. Seven tests passed, 0 failed, 0 skipped.

**PENDING_INDEPENDENT_DATA_AND_HUMAN_APPROVAL**
