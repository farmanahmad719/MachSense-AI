# Explanation method cards

## Global maximum

Explain the largest absolute standardized deviation in Z units. Use ordered finite analog readings, frozen means and strictly positive scales. The signed vector describes direction. Only a maximum reconstructs the score. Correlation and small scales can distort apparent severity. Missing analog inputs preclude scoring.

## State maximum

Explain conditional Z units under the original ordered six-bit lookup. Report state support and fallback reason. Interpret local versus global differences at identical readings. Rare modes and invalid digital keys switch reference. An unstable channel can use its global scale. Sparse regimes and discontinuous reference changes limit comparisons.

## Isolation paths

Explain effective isolation depth in splits and its normalized exponential in anomaly-score units. Use estimator-specific terminal mass correction and frozen sample count. Check the historical score orientation. Tree-level variability and shallow split usage diagnose structure. They cannot allocate a normalized score additively.

## Feature and group replacement

Measure original minus altered score in the original score units using approved training medians, binary modes or declared quantiles. Require valid feature order and domains. Joint edits replace the whole sensor group at once. Strong dependence can make hybrids implausible. Missing references require abstention. Results depend on choice of replacement and can change sign.

## PCA reconstruction

Use the original scaler, center, non-whitened axes and retained count. Terms are squared residual divided by feature count in standardized squared units. Sum to mean squared error. An invalid schema, changed basis or inconsistent reconstruction fails verification. Percentages at zero are undefined. High variance loading alone does not measure residual anomaly.

## Linear margin

Multiply each standardized displacement from the selected reference by its frozen coefficient. Add the reference margin once. Units are uncalibrated decision margin. Verify scaler order, coefficients and intercept. Collinearity and differing training distributions can change signs and rankings. The standardized zero reference and training median give different allocations of the same output.

## RF impurity and tree outputs

Read average impurity decrease, tree variation, depth and split counts from fitted trees. Verify the mean positive leaf score equals the registered class output. Impurity importance is a normalized training statistic. Cardinality bias and redundant splits can mislead. Reject unexpected class mapping.

## RF path TreeSHAP

Use positive class index one after confirming classes [0,1]. Tree path masses define the reference. Contributions sum with the positive expected score in bounded score units. Reject unexpected output tensors and absolute errors above 1e−7. A repeated output may still have different attributions.

## Boosted split metrics and native TreeSHAP

Inspect mean and total gain, split count, and average and total cover. Use native exact contributions for raw margins. Cover bears training Hessian units and gain describes objective improvement. A zero split count is meaningful. Treat bias as the final column only. Require feature-name equality and error ≤2e−4. Class transformation would break this margin decomposition.

## Interventional TreeSHAP

Average substitutions using each fixed 32-row training background. Verify RF positive scores or XGB raw margins separately. A background switch changes the game. Off-support combinations may be influential. Do not combine allocations from incompatible games. Only representative configurations were tested.

## Interactions and agreement

Use supported symmetric path interactions. Row sums must reproduce the feature terms. Off-diagonal cells split a pair effect, diagonal cells are main effects. Interpret in the model's original units. Rank comparisons use identical timestamps where possible and label changed folds explicitly. Correlation can move importance between related sensors. Undefined rank correlations remain missing.

## Alert evidence and faithfulness

A score explanation is local. An episode needs time and continuity. Only a verified episode join establishes activation in this review. Feature replacement checks finite model sensitivity under the selected reference. Ranking agreement, reconstruction fidelity, event detection and mechanical truth require separate evidence.
