# Offline inference architecture

Sensor history feeds a time-ordered feature pipeline. Each inference path consumes its registered inputs and keeps its own model and decision rules.

| Path | Components | Review boundary |
|---|---|---|
| Anomaly detection | [Input checks](../../src/anomaly_validation.py), [registry](../../src/anomaly_registry.py), [scoring](../../src/anomaly_inference.py) and [alert state](../../src/anomaly_alerts.py) | [Architecture](../anomaly_detection_architecture.md) and [input and output contract](../anomaly_inference_contract.md) |
| Failure prediction | [Frozen inference](../../src/failure_inference.py) and [package manifest](../../reports/failure_prediction/frozen_inference/v1/package_manifest.json) | [Package review](../../reports/failure_prediction/frozen_inference/v1/review.md) |

For anomaly alerts, a strict threshold exceedance must persist for 30 elapsed seconds. A gap over 20 seconds interrupts the run. An unavailable score stays unavailable. Applying those rules consistently matters when comparing batch and sequential processing.

[Evaluation methodology](../methodology/README.md) · [Repository guide](../../README.md)
