# MachSense AI — Final anomaly detection interview guide

## 60-second introduction

I built a predictive-maintenance research pipeline for the MetroPT-3 compressor. I compared statistical, Isolation Forest and PCA detectors and preserved eight experiments. My main question was how an unusual reading becomes a warning someone could act on. I used chronological splits, a 24-hour target and a 30-second persistence rule. I froze three candidates before formal evaluation. All three matched the one eligible test failure, but IF-C warned earliest while Global stayed active longest. About 71% of that event window was monitored. I then packaged the three frozen models and verified exact validation score and decision agreement with 274 passing tests. I would keep the project in research use until independent failures and real operational requirements are available.

## Three-minute technical explanation

Start with the maintenance decision. An anomalous compressor reading could reflect a fault, a normal mode change or a sensor issue. The dataset contains four documented failures. Training a reliable failure probability model from such sparse independent events would be difficult. I used anomaly detectors to rank deviations from normal training behavior and kept failure metadata for defining reference populations and evaluating warnings.

Global compares six channels against training means and standard deviations. It scores the greatest absolute standardized difference. A state-aware variant conditions the reference on operating mode. The multivariate experiments used six analog channels, twelve analog and switch inputs or thirty analog and temporal features. Isolation Forest isolates unusual points quickly in random trees. PCA measures how poorly the retained normal subspace reconstructs a standardized row.

Normal validation scores supplied thresholds. The shortlist used F3 validation results, so it was important to freeze the candidates before opening formal evaluation. Notebooks 01 and 02 had previously explored the full raw dataset. I disclose that exposure because it might have influenced feature design. The formal held-out period was excluded from the recorded fitting and calibration workflow.

A point crossing became an alert only after thirty continuous seconds. Recording gaps above twenty seconds, segment changes, missing scores and a return to threshold interrupted qualification. The evaluator matched activations within the 24 hours preceding a documented failure. It measured workload per connected monitored day. That matters because calendar coverage varied.

On F4, IF-C warned nearly thirteen hours ahead. Its longest matched episode spanned thirty seconds after activation. Global first activated just over an hour before onset and maintained one episode for 297 seconds. PCA-C had the highest observed ROC area but its earliest activation lasted one reading. Each model answered a different practical question. The evidence could not justify choosing a single winner.

For the final engineering step I used a strict registry and immutable learned artifacts. The package verified schemas, runtime versions and file hashes. All three validation score streams, missing masks and primary decisions matched the historical implementation. I also tested chunk boundaries and failure cases. The central limitation remains the lack of independent event evidence. I would verify online feature parity and operator requirements before proposing deployment.

## Five-minute architecture walkthrough

Use the [architecture diagrams](docs/anomaly_detection_architecture.md) and pause at each boundary to show the corresponding example or evidence.

**Minute 1 — inputs and time.** Begin with a timestamp, segment and model-ready features. A raw reading supplies six analog values for Global if those inputs are complete. A temporal model also needs past-only changes, lags and rolling summaries. The thirty coordinates must mean the same thing in training and inference. Point to the first 64 validation observations in the bounded fixture. All were available to Global and only 33 to the temporal pair. The other positions are explicitly unavailable. Show why dropping them could accidentally connect separated alarm runs. The preparation layer is still an external dependency. The scoring API cannot infer missing history from the future.

**Minute 2 — registry and trust.** Show the approved protocol digest and the three entries. Explain why software version and learned identity are separate. The Global CSV contains parameters and the other files contain trusted serialized objects. A version mismatch rejects loading. The loader verifies the same bytes that it deserializes so a later disk replacement cannot switch the buffer between the check and load. Explain the limits. A compromised source tree or malicious trusted artifact could still be dangerous. Joblib can execute code. Control access and provenance. Show one rejected registry test.

**Minute 3 — model response.** Walk through named selection, the nonfinite mask and the three score definitions. Explain how a pressure deviation is expressed in standard deviations, how isolation path lengths produce the forest score and how a PCA residual measures distance outside the learned subspace. Show the synthetic explanation object. Explain that a residual indicates which feature reconstructed poorly. It cannot tell whether a valve, sensor or operating transition caused it. Show IF-C’s unavailable attribution marker. A raw score is compared only with its own registered cutoff.

**Minute 4 — temporal state.** Draw a timeline with readings at 0, 10, 20 and 30 seconds. The first three readings are pending. The fourth activates. Now place the next reading at 51 seconds. Twenty-one seconds have passed, so the current reading starts pending again. No unobserved interval counts as active time. Contrast a missing measurement with a valid below-cutoff measurement. Explain why preserving the object across batch boundaries matters and why restart clears history. Illustrate that a single activation can have zero observed active duration.

**Minute 5 — evidence and limits.** Show the zero-error validation table and explain how the original helper and the stateful implementation agreed at each active position. The historical Step 15 artifacts verified by hash, while a new test replay still requires separate permission. Show the normalized workload comparison. IF-C had 110 unmatched activations on F4’s test partition, yet its daily rate fell because the test period was longer. Point to the partial observation window. Explain why future work needs independent failure evidence, tested streaming features, operator limits, secure service integration and safe recovery procedures. Close with the distinction between a reusable scoring package and an approved industrial system.

## Questions and follow-ups

### 1. Why freeze before packaging?

Otherwise a threshold change could masquerade as a software improvement. The original protocol digest and identities provide a reference independent of this interface. Training estimates parameters. Evaluation measures fixed behavior. Serialization stores the learned state, packaging connects it to a versioned interface, and inference uses that state on new inputs. Deployment would operate the system for users. Monitoring would track behavior over time. Production readiness also requires safety and operational acceptance. The gate verified 407 historical cells at ea12006 before appending anything. Notebook state alone cannot enforce trust or repeatability.

### 2. Why keep unsuccessful variants?

State and both A and B variants of the forest and PCA missed F3. Their low workloads illustrate the risk of optimizing alert counts alone. Follow the eight registry records to nine parameter files. State uses both fallback and conditional tables. Each inventory record preserves the ordered inputs, digest, version requirements, reference population and configuration. The six joblib files require compatible software. Three research candidates may score independently. Other variants stay historical and the diagnostic cutoffs remain evaluation-only.

### 3. Why keep the sign?

In a synthetic channel with mean 10 and scale 2, values 2 and 18 both score four. The signed deviations distinguish a drop from a rise. Neither score estimates failure probability. For sensor j, zⱼ = (xⱼ − μⱼ)/σⱼ. Here x is a reading and μ and σ are its frozen normal-training mean and positive scale. Taking max abs(z) lets one large standardized deviation trigger a flag across unlike units. Equal magnitudes choose the first sensor in registry order. The 512-byte CSV recovers the float64 parameters with round-trip parsing. No executable statistical object is required.

### 4. Why avoid rebuilding trees with the same seed?

A seed alone cannot preserve sampled rows, implementation details or tree layouts across versions. Reusing identical bytes and comparing node arrays gives stronger evidence. For n samples, c(n) = 2Hₙ₋₁ − 2(n−1)/n uses the harmonic sum H. The theoretical isolation score is two raised to −E[h(x)]/c(n). Shorter mean path length E[h] increases it. Restore the original 200 trees, max_samples 1,024 and seed 42. Use the frozen library’s negative score_samples on ordered float32 inputs to retain its path corrections. The trusted artifact occupies 4,661,437 bytes.

### 5. Why preserve both centers?

The scaler sets sensor units while PCA centers the standardized coordinates. Losing either changes the reconstruction and can move a point across the strict decision boundary. Standardize each channel with its fitted mean and scale. Given standardized z, PCA center m and retained columns V, compute t = Vᵀ(z−m) and ẑ = m + Vt. Residual r = z−ẑ yields SPE = Σrⱼ² and MSE = SPE/30. Diagnostic T² = Σtₗ²/λₗ uses retained eigenvalues. The 30 by 30 basis retained 11 components. Maximum orthogonality error was 1.89 × 10⁻¹⁵, below 10⁻¹².

### 6. Can the interface change without retraining?

Yes. A new interface release can still reference the exact same artifact hash. A changed hash requires investigation even if filenames are identical. The loader compares deterministic JSON with a complete schema derived from the pinned protocol. This enforces ordered feature names, versions, exact cutoff values, role assignments, missingness and time rules. Package 1.0.0 uses schema 1 and artifact digests as learned versions. The diagnostic mode uses budget_threshold. The registry leaves winner null and production readiness false.

### 7. Why is a matching hash insufficient?

Joblib uses pickle machinery that can execute code. An attacker controlling the trusted reference and artifact can replace both. Restrict storage and code writes and establish trusted provenance independently. Resolve a fixed local path, reject substitutions and traversal, check runtime versions and verify SHA-256 before deserializing the same bytes in memory. Validate estimator structure after loading. All three snapshots loaded. Each constructor verifies again. Keep an engine for repeated requests and reconstruct it explicitly after a controlled upgrade.

### 8. Why distinguish a missing column from a missing reading?

The former violates the request contract. A single missing value has a known position and must interrupt that stream without discarding neighboring valid scores. Input is a named table with timezone-naive project timestamps, integer segments and six or 30 real numeric features. Reorder by registry name. Reject duplicates, missing columns, invalid metadata and empty batches. Preserve rows containing missing or infinite values as unscorable. Exclude labels and context. No training-range filter is applied because unusual values can be the signal.

### 9. Why forbid caller-supplied cutoffs?

Allowing arbitrary overrides would make workload and episode timing irreproducible. Named modes preserve the exact validated rules. Select one engine and mode per call. For finite score A and cutoff τ, the raw flag is A > τ. Equality gives false and an unavailable score gives null. Each result stays at its original position. The validation run produced 262,665 Global scores and 260,842 for each temporal model. Do not average native scores from different families.

### 10. Can one score establish persistence?

A first observation starts a clock at zero. The engine needs subsequent uninterrupted exceedances spanning at least 30 seconds before an operational alert exists. score_one constructs a single named row and delegates to the same batch path. Individual scores agreed exactly on the bounded fixtures. A prepared temporal row already encodes history supplied upstream. The scorer cannot manufacture a five-minute rolling statistic from one raw reading.

### 11. How is restart handled?

State is volatile. A fresh instance begins with no history. Explicit reset clears IDs and timing. Reusing state for another stream, model or mode is rejected. Each AlertStream owns a detector, artifact version, threshold mode and stream. For a raw run starting at s, elapsed duration at t equals t−s. Require 0 < Δt ≤ 20 seconds and activate at duration ≥ 30 seconds. Break on a segment change, unavailable score or non-exceedance. A switch change alone is irrelevant. Reject duplicates and reversed timestamps before mutation. The synthetic sequence produced four episodes for each detector.

### 12. Why not use false for every absent flag?

A valid non-exceedance, an unavailable score and an unevaluated alert require different operator responses. Null preserves that distinction. Stateless rows contain model identity, time, segment, score, threshold, mode, reason and raw decision. Their alert state is not_evaluated. Updating a stream adds timing, local episode identity, active count and reset reason. The synthetic missing row had null score and decision. Strict JSON encoding rejects nonfinite tokens.

### 13. Can the largest contribution identify a failed part?

Correlated rolling features can share the same physical source. A reconstruction discrepancy suggests what to inspect. It cannot establish mechanical causality. Global reports the signed extremum with its reading and reference. PCA returns squared residuals, family totals and percentages 100rⱼ²/SPE. For zero SPE, shares and largest contributor remain undefined. Checks covered 32 valid validation examples per model. IF-C explicitly reports feature attribution unavailable.

### 14. Why also test binary decisions?

Small numerical differences around a strict threshold can reset an entire run. An acceptable average error could still hide an operational change. Compare original and independently restored scores on aligned rows. For absolute differences eᵢ = abs(originalᵢ − restoredᵢ), report maximum and arithmetic mean over finite pairs. Compare missing masks separately. Predeclared absolute and relative tolerances were 10⁻¹² with zero permitted decision changes. Maximum and mean errors were exactly zero for every detector.

### 15. What would a future exact replay compare?

Compare chronological scores, missing masks, decisions, counts, episode boundaries, matches, exposure and lead. Runtime and timestamps vary. Saved hashes alone cannot establish independent test reproduction. Repeatability checks a fixed setup. Reproducibility also depends on preserving code, data, environment and provenance. Step 16 verified saved Step 15 digests and replayed validation only. Step 15 replay(reason) writes separately and reuses the original gate. Its prior authorization does not authorize a new test read. Separate explicit approval is required.

### 16. What remains unverified?

The scorer receives prepared inputs. An online history buffer must independently reproduce feature values, warm-up rules and segment boundaries. Compare one-row calls and chunks of 3, 4, 5, 6, 7, 11 and 15 rows against batch results. The 20-row synthetic stream exercises activation and interruptions. The first 64 validation rows include 33 scorable temporal positions. All 48 model, fixture and size combinations agreed. Full validation also matched the original episode helper in both modes.

### 17. Why benchmark cold and warm separately?

A fresh process pays initialization costs. Retaining a verified engine avoids repeated loading. The filesystem cache can still be warm even in a fresh process. Use perf_counter around each operation. Throughput is N/T rows per second for N observations in T seconds. T/N averages over a batch. Single-request latency requires separate calls. A 2,048-row batch reached about 211k, 77k and 196k rows/s for Global, IF-C and PCA-C. These are local timings without transport or streaming features.

### 18. What would you monitor first?

Track unavailable rows separately from normal scores, then alert workload, reset reasons and latency by model version. A drop in alerts can also mean lost measurements. Request errors reject invalid schema or mode. Fatal integrity failures prevent loading. Missing numeric inputs remain row-level interruptions. The machsense.anomaly logger attaches operation-specific attributes including model identity, counts, duration, exception category or reset reason. It does not log whole sensor records. Corrupt state requires an explicit reset.

### 19. Why test invalid requests explicitly?

Silent fallback could label an unavailable sensor normal. The negative tests verify that integrity failures surface before deserialization and malformed input is never treated as a healthy observation. Discover existing suites with the approved Anaconda environment. Synthetic tests exercise typed inputs, trust failures, score direction, exact equality, time boundaries, JSON and independent streams. All 81 new cases and 193 previous cases passed with no errors or skips. Existing ordinary tests use synthetic inputs and historical metadata.

### 20. How strong is the audit?

Source checks, historical hashes and instrumented execution support a bounded claim. They cannot prove the absence of every past influence or verify a future streaming implementation. The saved training references excluded both positive labels. Validation informed calibration and the shortlist. Notebooks 01 and 02 explored the entire dataset. Earlier exposure may have shaped hypotheses. Check the corrected common coverage fractions 260,842/262,665 and 362,179/364,956. All six corrected rows and the unaffected records reconciled.

### 21. Where would future services attach?

A causal feature builder would supply prepared rows. A service could route ordered streams and persist outputs. Authentication, concurrency and delivery guarantees would require independent engineering. Follow the architecture from historical training through trusted loading and named feature projection to score-only records and optional alert state. Event matching and exposure normalization belong to a separate offline path. The architecture document shows eleven diagrams, including future interfaces. Labels cannot enter the online score matrix.

### 22. Why use references instead of duplicate binaries?

One authoritative file avoids divergent copies. Portability then depends on restoring the exact trusted bytes and environment. Use the original repository layout with pinned runtime and verified artifact references. Run the synthetic example from the repository root. Its six timestamps go from pending through activation, missingness and a fresh pending run. No historical notebook execution or dataset is needed for the example. A clone without the trusted binaries cannot load the temporal candidates.

### 23. Does a passing test suite establish deployment safety?

Tests establish behavior under specified inputs. They cannot establish safe response actions, adequate warning value, monitoring reliability or acceptance by maintenance staff. The matrix separates verified research engineering from missing operational evidence. F4 had about 71% warning-window coverage. All three matched it, but none sustained a five-minute match. The saved lead and workload results answer different questions. Independent failures, complete maintenance logs, useful warning requirements and operator limits remain unresolved.

### 24. What is the next defensible engineering question?

Can an upstream causal feature builder reproduce the prepared inputs on independent streams with gaps and restarts? That verification requires a separate scope. No supervised or deployment work began. All three frozen components remain independently usable for model-ready research inference. Global has the simplest explanation and lowest recorded F4 burden. IF-C warned earliest but briefly. PCA-C ranked F4 points best by ROC area and AP. No post-test rule selects a winner. The historical protocol and results remain unchanged.

### 25. What is the predictive maintenance objective?

Give maintainers enough time to investigate a condition before a documented failure. Earliest lead is only part of the answer. A 29-second alert nearly thirteen hours ahead may require a different response from a sustained warning closer to onset.

### 26. Why use anomaly detection in this dataset?

There were only four documented failures. A normal reference can be estimated from many sensor readings, while generalizing failure classes from a few events is difficult. Unusual readings should prompt review rather than automatic intervention.

### 27. What does state conditioning change?

Global uses one reference. State uses switch-defined modes and falls back to global values for unsupported conditions. It reduced available F3 unmatched episodes to two but missed F3. A quieter detector can also hide a useful deviation.

### 28. What did the unsuccessful A and B experiments teach you?

A used analog values and B included switches. Neither forest nor PCA in those representations matched F3 after persistence. C added temporal history and matched F3. Different eligible populations and one failure prevent a general conclusion that history always helps.

### 29. Why standardize for PCA?

A large numerical scale can dominate squared error. Training scales give dimensions comparable units. A synthetic residual of two standardized units contributes four to SPE regardless of the original physical unit.

### 30. How do SPE and MSE differ?

SPE sums squared deviations. The C model divides by 30. A synthetic SPE of 15 yields an MSE of 0.5, which exceeds the frozen PCA-C primary threshold. One crossing alone leaves persistence pending.

### 31. What does Hotelling T² add?

T² weights retained coordinates by inverse variances. A synthetic coordinate of 4 with eigenvalue 2 contributes 8. An unusual point aligned with the retained subspace might have high T² and low MSE. T² remains diagnostic.

### 32. How does the forest score direction work?

Shorter average paths imply easier isolation. The approved code negates score_samples so that larger values indicate greater anomaly. The sign must remain unchanged for the upper-tail threshold to retain its meaning.

### 33. Why does a validation P99 fail to guarantee one percent later?

Repeated scores and distribution changes affect the strict tail. Global recorded 30 exact primary ties on test and a normal exceedance rate of about 0.708%. Recalculating a test percentile would contaminate the evaluation.

### 34. Were the diagnostic alarms equal on test?

No. Shared normal exceedances were 1,875, 2,621 and 2,808 for Global, IF-C and PCA-C. The budget experiment happened on validation. Test results measure transfer of fixed cutoffs.

### 35. What is an operational episode?

One continuous stretch of qualified observations beginning at activation. IF-C had 3,638 test raw alarms, 882 active readings and 166 episodes on available rows. Counting every crossing as a dispatch exaggerates workload.

### 36. How do event and point recall differ?

IF-C caught one eligible event out of one and flagged 589 of 6,154 positive rows. The latter is 9.57% point recall. Thousands of adjacent positive labels still represent the same failure.

### 37. How is a warning matched?

Assign an eligible activation to the earliest qualifying future documented onset f with activation in [f−24 h,f). An activation at onset is too late. Multiple episodes can match one event, and each episode has at most one assignment.

### 38. Why clip exposure?

Monitoring cannot span a missing interval. For connected endpoints a and b, add max(0,min(b,B−H,G−H)−a), using exclusive partition end B, assumed log endpoint G and horizon H. This puts workload on the actual evaluable clock.

### 39. How did you avoid double censoring?

Step 15 derived the endpoint from the original processed partition. The model-ready timestamps had already been filtered for the warning horizon. Subtracting another 24 hours from their maximum would have thrown away valid observations.

### 40. What is ROC-AUC measuring?

It is the probability that a positive ranks above a negative, giving half credit to ties. PCA-C achieved 0.8963 on F4 test rows. It does not imply that nearly 90% of future failures will be detected.

### 41. How do you interpret average precision?

Weight precision by each increment in recall. PCA-C achieved 0.1131 against a positive prevalence near 0.0170. This indicates ranking enrichment on the recorded period. A useful operating point still requires a workload and warning assessment.

### 42. Why did IF-C’s daily burden fall despite more alerts?

The unmatched count rose from 108 to 110. Exposure increased from about 30.49 to 41.65 days, so normalized workload fell from 3.542 to 2.641. Comparing counts alone would reverse the interpretation.

### 43. What does operational episode precision count?

Use matched divided by matched plus unmatched. For Global the calculation was 9/42 or 21.43%. Unevaluable episodes do not enter that denominator. This is distinct from point precision.

### 44. Why was the highest recall insufficient for selection?

IF-C had the highest F4 point recall at 9.57% but no matched span reached a minute. Its review burden was also highest. Without agreed intervention requirements those trade-offs do not yield a defensible production choice.

### 45. What does historical exposure mean for the evaluation?

The first two notebooks explored the entire raw series. F4 remained outside recorded detector fitting and threshold calibration, but hypotheses could reflect earlier exposure. I would avoid claiming an entirely unseen period.

### 46. Why is a successful test rerun different from checking files?

A file check verifies bytes against preserved digests. An exact rerun would reproduce inference, decisions, coverage and episode matches from the approved projection. Step 16 performed the former for Step 15. New held-out observation access requires separate authorization.

### 47. Why pin dependency versions?

Tree serialization structures, float32 conversions and numerical reductions can vary between releases. Even a tiny change can switch a strict comparison. This package verified Python 3.13.5, scikit-learn 1.6.1 and the remaining recorded dependencies.

### 48. Why use SHA-256 as a learned version?

It identifies artifact bytes deterministically. A changed file gets a different identity even with the same filename. An unchanged digest does not prove an object is safe to execute. Trust must come from controlled provenance.

### 49. How would you respond to a mismatched model file?

Reject the load, record the integrity error and obtain the approved bytes from a trusted source. Replacing the expected hash locally or retraining would break the original evidence chain.

### 50. What if input rows arrive out of order?

The stateless scorer can preserve arbitrary positional order. The alert object rejects timestamps earlier than or equal to its previous time. It leaves existing state unchanged and expects the caller to resolve ordering before retry.

### 51. Why separate data quality from model output?

Nonfinite input interrupts scoring. A large finite reading may be precisely the excursion we want to investigate. A physical validity policy should be based on confirmed sensor constraints rather than an arbitrary training-range filter.

### 52. Why is a five-minute warning claim unsupported?

The longest F4 matched spans were 297, 30 and 218 seconds. Even the longest fell three seconds short. Post-activation spans start only after qualification. Adding the earlier raw run would inflate the operator-visible duration.

### 53. What should an operator know about unmatched alerts?

Without complete maintenance records we cannot distinguish every ordinary transition, sensor problem and undocumented incident. Report unmatched burden and request review rather than labeling all such activations confirmed false alarms.

### 54. Which timing would you quote in an application interview?

The median single prepared request took 2.18 ms for Global, 9.64 ms for IF-C and 3.02 ms for PCA-C. Those measurements exclude data transport and feature building. Batch throughput answers a different capacity question.

### 55. How would you explain the model card to a reviewer?

It identifies the intended asset, required features, thresholds, limitations, deployment exclusions and known evidence. I would highlight the single partially monitored F4 window and the lack of verified online parity before discussing any AUC.

### 56. What would convince you to revisit the three roles?

A new evaluation plan with independent failure episodes, agreed review costs and a minimum useful lead could support a choice. Using F4 to revise the detector would make the next cycle exploratory. I would preserve the original roles and evaluate any revision on fresh evidence.
