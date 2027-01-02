# MachSense AI

MachSense AI studies whether sensor readings from a railway air compressor can give maintenance teams useful warning before a failure. It compares two approaches on [MetroPT-3](https://archive.ics.uci.edu/dataset/791/metropt+3+dataset). Anomaly detectors flag departures from normal operation. Supervised models rank the risk of a documented failure within 1, 6, 12 or 24 hours.

**Status** · Notebook 09 integrates frozen inference and attribution for synthetic replay. No model has been selected for deployment. Independent validation remains open.

## What the experiments showed

The dataset contains four documented failures. Many positive rows refer to the same event, so row counts can overstate the evidence for generalization. Earlier exploration also covered later observations.

- **Anomaly detection.** A global statistical reference, Isolation Forest and PCA each matched the final event under the primary rule. Monitoring covered about 71% of its window. None met the five-minute match criterion. [Model card and comparison](docs/anomaly_model_card.md)
- **Failure prediction.** Across 96 development runs, none of the 48 evaluated on event F2 alerted in the qualifying window. On F3, 31 of 48 did. The difference between events limits what a ranking score can tell us about operational warning. [Supervised findings](docs/reports/failure_prediction/README.md)

## Pipeline

| Stage | Implementation |
|---|---|
| Understand the data | [01 · Data understanding](notebooks/01_data_understanding.ipynb) and [02 · Exploration](notebooks/02_eda.ipynb) examine sensor behavior, timestamps and events. |
| Prepare inputs | [03 · Preprocessing](notebooks/03_preprocessing.ipynb) and [04 · Feature engineering](notebooks/04_feature_engineering.ipynb) handle quality flags, labels and historical features. |
| Detect anomalies | [05 · Anomaly detection](notebooks/05_anomaly_detection.ipynb) compares global and state-aware statistics, Isolation Forest and PCA reconstruction errors. |
| Forecast failures | [06 · Failure prediction](notebooks/06_failure_prediction.ipynb) compares baselines, logistic regression, random forests and XGBoost on chronological folds. |
| Evaluate and explain | [07 · Model evaluation](notebooks/07_model_evaluation.ipynb) reviews experimental evidence. [08 · Explainability](notebooks/08_explainable_ai.ipynb) attributes frozen scores. |
| Integrate inference | [09 · Integrated inference](notebooks/09_integrated_inference.ipynb) exercises causal features, independent alerts, attribution and restart. [Engineering report](docs/reports/integrated_inference/README.md) |

[Pipeline architecture](docs/architecture/README.md) · [Evaluation methodology](docs/methodology/README.md) · [Anomaly experiments](docs/reports/anomaly_detection/README.md)

## Review and reproduce

Start with the saved notebook outputs. Historical cells include training and evaluation commands. Avoid running all cells.

For static review, clone the full Git history and install Python 3.13 and nbformat. The recorded Anaconda environment used Python 3.13.5. From the repository root in PowerShell, run

```powershell
python -m pip install nbformat==5.10.4
python -B -m scripts.validate_notebooks
python -B -m unittest discover -s tests -p test_notebook_format.py -v
```

For full historical verification, run `python -B -m scripts.verify_notebook_cleanup` with the original local artifacts and preserved line endings. Some model files are excluded from Git. Missing evidence causes verification to fail. Obtain the registered originals before checking integrity. The [environment record](reports/failure_prediction/feasibility/v1/environment.json) documents the feasibility setup. The root requirements file is empty.

## Repository guide

| Location | Contents |
|---|---|
| `notebooks/`, `src/`, `configs/` | Working notebooks, Python implementations and configuration |
| `scripts/`, `tests/` | Experiment utilities, historical verification and tests |
| `data/`, `models/` | Local datasets and model artifacts |
| [reports](reports/) and [docs](docs/) | Recorded results, plots, technical reports and [audits](docs/audits/repository_organization_report.md) |
| [archive](archive/) and [audit](audit/) | Immutable snapshots, original source versions, cell mappings and digests |

Some root reports remain at their original paths because historical checks or frozen links depend on them. [Repository policy](AGENTS.md) governs new work.

## Next engineering decisions

Independent event and asset coverage, maintenance records, acceptable alert burden and minimum actionable lead time must be agreed before a prospective study. The [research plan](docs/research/README.md) describes the evidence needed before considering monitored deployment.
