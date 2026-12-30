# Notebook 06 · Development ranking interview notes

**Why must features precede the horizon mask?** Removing censored or active rows first changes the meaning of six rows back and can bridge missing segments. Compute within each chronological side, reset at discontinuities and retain unavailable rows until masking.

**Why can the same sensor vector have different eligibility by horizon?** The full outcome interval must mature strictly before the side ends. The 24-hour population loses information available to shorter horizons.

**Which observations determine the scaler and weights?** Only feature-ready, eligible training rows. Fitting the scaler on evaluation rows leaks future distribution information even without labels.

**Why compare AP to prevalence?** Tied scores assign the same rank to every observation. At full recall the resulting precision equals that cohort’s positive fraction. A higher AP at a longer horizon can simply reflect more positives.

**Does weighting fix missing event documentation?** Weighting changes the optimization cost for observed classes. It cannot reconstruct missing events or create independent failures.

**Why inspect both folds separately?** The training history expands and F2 moves from evaluation into training. Changes may reflect the specific event, recording coverage or drift. A row-level confidence interval would treat dependent observations as independent.

**How do the three diagnostics differ?** LR gives signed changes in a linear score per training standard deviation. RF aggregates weighted impurity reductions. XGBoost gain averages the objective improvement at splits using a feature. Correlated inputs can redistribute all three.

**Does shared evaluation support isolate the feature effect?** It removes timestamp differences at scoring time. Training exposure, estimated weights and the feature space can still change.

**Why retain raw margins?** Ranking depends on order. The margin avoids ties caused by saturating the logistic transform. A margin has no direct interpretation as a calibrated risk.

**What do these experiments establish about warnings?** Only observation ranking under documented labels. They cannot establish a tolerable alert workload, actionable lead time or deployment readiness.
