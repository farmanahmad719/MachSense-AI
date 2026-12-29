# MachSense research model card · inference package 1.0.0

## Intended use and population

Offline research and integration testing with MetroPT-3 compressor model-ready inputs. No automated intervention, certified safety function, calibrated failure forecasting or use on new assets without independent evaluation. Human review is required. Four documented failures exist. Formal validation and test each contained one eligible failure. Notebooks 01 and 02 explored the full data including later observations. The test period was held out of recorded fitting, calibration and formal shortlisting, but historical exploratory influence remains possible.

## Models and operating points

Normal training references excluded both positive labels. Global uses the maximum absolute standardized deviation of six analog channels. IF-C uses negative score_samples on 30 ordered float32 features. PCA-C reconstructs 30 standardized features with 11 retained components and uses mean squared residual. The temporal inputs require upstream history. Normal validation P99 supplied primary cutoffs. A validation normal alarm cap supplied diagnostic cutoffs. Validation also informed the shortlist.

| Model | Role | Primary | Diagnostic |
| --- | --- | ---: | ---: |
| Global | Reference | 3.1443386793426074 | 3.1443386793426074 |
| IF-C | Challenger | 0.5849131839654956 | 0.5897753818143452 |
| PCA-C | Challenger | 0.4072845704205488 | 0.4114262901790516 |

Strict exceedance activates after 30 elapsed seconds. Gaps above 20 seconds, non-exceedance, missing scores and segment changes interrupt runs. No imputation. Unavailable score and decision are null. Anomaly scores are not calibrated failure probabilities. Global exposes signed deviations. PCA exposes residual shares and T². IF-C feature attribution is unavailable. Consult the [contract](anomaly_inference_contract.md).

## Recorded primary results on available rows

| Model | F3 → F4 ROC area | F3 → F4 AP | First lead in seconds | Unmatched per monitored day | F4 longest active seconds |
| --- | --- | --- | --- | --- | ---: |
| Global | .4052 → .8430 | .0271 → .0574 | 551 → 4,043 | 1.596 → .786 | 297 |
| IF-C | .3832 → .8651 | .0279 → .0982 | 46,338 → 46,633 | 3.542 → 2.641 | 30 |
| PCA-C | .3976 → .8963 | .0255 → .1131 | 31,933 → 22,096 | 1.509 → 1.585 | 218 |

All matched both events. F3 monitoring was almost complete. F4 coverage was 70.96% for Global and 70.60% for the temporal models. F4 point recall was 3.12%, 9.57% and 5.64% respectively. Missing temporal history, fragmented activations, repeated scores and shifts in normal operation can limit performance. No five-minute match occurred for F4. A match cannot prove a precursor. Maintenance coverage remains uncertain, and an unmatched alert may still warrant investigation. [Historical comparison](../reports/heldout_evaluation/aligned_validation_test_comparison.csv).

## Provenance and limits

Use the [registry](../configs/anomaly_inference_registry.json) with original trusted files and the [pinned environment](../reports/anomaly_detection_final/runtime_environment.json). Loading pickle-based artifacts can execute code. Restrict write access to code and storage and verify provenance separately from hashes. Earlier experimental variants remain offline. No unique winner, deployment approval, verified streaming parity or agreed workload limit exists. Future test-informed development requires independent evidence and operator safety review.
