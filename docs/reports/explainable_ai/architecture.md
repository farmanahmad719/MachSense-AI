# Notebook 08 · Explanation architecture

[Architecture and evidence levels](../../../reports/explainable_ai/v1/plots/01_architecture.png)

## Trust and access

The adapter pins the Notebook 07 verification inventory by SHA-256. The anomaly registry resolves only its recorded paths. The supervised loader checks its pinned package, cutoff ledger, estimator and scaler before deserializing verified bytes. The State lookup uses the existing CSV restoration routine after checksum checks. Recheck identity after running. The scoped legacy verifier runs separately and only uses authorized historical context.

Only the processed and model_ready train and validation Parquet files are opened. The sampling code checks literal paths, row-group timestamps, split labels, uniqueness and order. File hashes identify this local run. Its process-level guard rejects other data paths and held-out reports. Native library calls and unrelated processes lie outside this hook. Access permissions still matter.

## Execution graph

1. [Sampling](../../../scripts/xai_samples.py) records the registry, scope, four partition digests, backgrounds, case metadata and schema provenance. The seven-row forecast history is reconstructed with the existing prepare function in chronological order. Sampling requires complete inputs across representations.
2. [Adapters](../../../src/explainability.py) project an already ordered input into a score and an independently checked explanation. No persistence state or equipment controls are passed.
3. [Family review](../../../scripts/xai_review.py) verifies maximum identities, isolation paths, retained PCA reconstruction, class averaging and additive outputs. Private contracts include the historical episode overlay.
4. [Comparisons](../../../scripts/xai_analysis.py) repeat bounded explanations, evaluate interventions, form compatible contrasts and separate reference games. [Event review](../../../scripts/xai_evidence.py) joins observations to preserved historical outcomes.
5. [Figures](../../../scripts/xai_plots.py) and [notebook](../../../notebooks/08_explainable_ai.ipynb) consume saved evidence. [Verifier](../../../scripts/verify_xai.py) checks prior history, private input digests, images, deterministic event replay and the seal.

## Reproduction

Use a separate clean workspace with the same prior seals, trusted models, approved four development files, sources and environment. Both reports/explainable_ai/v1 and models/explainable_ai/v1 must be absent for a fresh build. Existing evidence must remain intact. The normal verification command requires the corresponding private local artifacts.

```powershell
& "$HOME\anaconda3\python.exe" -B -m scripts.verify_xai --build
& "$HOME\anaconda3\python.exe" -B -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=python3 notebooks/08_explainable_ai.ipynb
& "$HOME\anaconda3\python.exe" -B -m scripts.verify_xai --checkpoint
& "$HOME\anaconda3\python.exe" -B -m scripts.verify_xai --seal
& "$HOME\anaconda3\python.exe" -B -m scripts.verify_xai
```

The recorded execution used nbclient with a temporary Jupyter runtime and no timing metadata. The commands above describe an equivalent clean-copy workflow. Runtime, memory, kernel metadata and renderer differences can change digests between builds. Do not compare new measurements with the original seal as though they were deterministic.

## Data retention

Private model vectors, PCA details, contract arrays, background rows and full precursor terms remain in ignored models/explainable_ai/v1. No deployment identities live there. Public artifacts retain only the bounded summaries, hashes and visualizations needed for review. Private artifacts are necessary for complete replay. A recipient without them can inspect the notebook and published results but cannot independently repeat all numerical checks without equivalent authorization.
