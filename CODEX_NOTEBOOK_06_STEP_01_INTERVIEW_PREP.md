# Notebook 06 · Step 1 interview preparation

## 1. What outcome is being forecast?

A future documented onset within H hours. An active failure is already underway, so treating it as a warning rewards late detection and gives a misleading estimate of intervention time.

## 2. How does onset matching work?

Descending onset order lets a nearer future event overwrite a farther one. If two warnings overlap, the binary result stays one and attribution goes to the nearest future onset. Real development onsets are more than 24 hours apart.

## 3. Why exclude equality at a split?

A failure exactly at the next partition start belongs to that partition. A label ending there would reveal its outcome during training. Equality is acceptable at an inclusive verified log endpoint.

## 4. What is unknown about negative labels?

A sensor record can continue after maintenance reporting stops. Missing incidents would turn apparent negatives into false negatives in the documentation. Verify log continuity before interpreting absolute risks.

## 5. Why will row accuracy mislead management?

At one hour a silent rule gets about 99.92% training accuracy while detecting zero events. Show missed failures, lead times and alert burden together so the operating trade-off is visible.

## 6. Why use elapsed time for coverage?

F1 has 298 one-hour positives and F2 has 363, yet both windows are almost fully covered. Sampling density changes counts. Sum adjacent valid elapsed intervals and exclude outages.

## 7. Why are shorter labels audited separately?

The 24-hour maturity mask discards late observations that still have fully observed short outcomes. Restricting every horizon to that mask would alter exposure, prevalence and selection near the boundary.

## 8. What makes random cross-validation leak?

Adjacent rows can share almost all rolling inputs and the same future failure. A random fold can reward recognition of a local trajectory. Forward cuts preserve the direction of deployment.

## 9. What can the first fold establish?

F1 supplies the only positive training episode. Testing against F2 can reveal a broken pipeline or a failure to transfer, but cannot estimate variability across failure modes.

## 10. Why must feature selection be repeated?

A correlation screen on all historical training data includes May behavior. Even without labels, it encodes evaluation distribution in the F1 model. Repeat the screen inside each allowed training window.

## 11. Why defer anomaly scores?

A detector or threshold informed by later records leaks information backwards. Future work would need chronological out-of-fold training scores and a fixed scoring contract for subsequent periods.

## 12. Can weighting solve the scarcity?

Weights change the objective and sampling changes row frequency. Neither adds new failure mechanisms. Heavy weighting can make the estimator memorize a single pre-failure trajectory.

## 13. How does average precision differ from ROC-AUC?

AP weights precision by gained recall and depends on positive prevalence. ROC-AUC measures pair ordering. A small false positive fraction over many normal hours may still create excessive workload.

## 14. Why does a persistent alert need its activation time?

A qualifying run can only be recognized after the required duration has elapsed. Backdating to its first sample exaggerates lead time and can credit a warning that only matured after onset.

## 15. Why report event recall and episode precision together?

One matched activation can detect the sole validation event. Many unmatched episodes could accompany it. Event recall alone conceals that operational cost.

## 16. Can Brier loss justify a calibrated risk score?

An almost always low forecast can have low mean squared error under rare outcomes. Evidence of calibration requires repeated independent outcomes across risk levels and comparable exposure.

## 17. What would justify deployment review?

Collect new separated failures and normal exposure, verify log completeness and freeze decisions before prospective evaluation. Check performance across assets and regimes against pre-agreed maintenance response times and alert costs.