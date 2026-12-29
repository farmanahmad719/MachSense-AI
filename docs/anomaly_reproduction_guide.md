# Reproducing the research inference checks

Use PowerShell at the project root with the original trusted local files. The Git repository alone may lack the ignored binaries and validation data. Retrieve the registered originals through the project owner. Never reconstruct them by fitting. No notebook, web service or installation is required for inference.

```powershell
& "$HOME/anaconda3/python.exe" -B -c "from src.anomaly_registry import registry; print([r['model'] for r in registry()['models']])"
& "$HOME/anaconda3/python.exe" -B -m examples.anomaly_inference_example
& "$HOME/anaconda3/python.exe" -B -m unittest discover -s tests
& "$HOME/anaconda3/python.exe" -B -c "from scripts.anomaly_audit import step15,h; h.audit(); print(step15()['count'])"
```

Expected rejection logs appear during negative tests. Keep commit ea12006 and earlier history for the checks. The Step 15 notebook hash applies to the original Git snapshot. The current notebook has an additional section, so the verifier separately compares its first 407 parsed cells. Some CSVs have Windows line endings. Preserve authoritative working-tree bytes. A checkout that changes their encoding or line endings can fail verification. Investigate mismatches without rewriting manifests.

For a fresh validation-only benchmark and score comparison in a new directory run the following once per unique path. This uses the prepared validation file, no labels, and the frozen original implementations. It does not run historical notebook stages.

```powershell
& "$HOME/anaconda3/python.exe" -B -c "from scripts import anomaly_audit as a; import tempfile; a.OUT=a.ROOT/'reports'/('validation_check_'+a.time.strftime('%Y%m%d_%H%M%S')); a.OUT.mkdir(); a.h.audit(); a.step15(); a.phase3(); print(a.OUT)"
```

Compare score_parity, decision_parity, chunked_alert_parity and the frozen hashes. Tolerance is absolute and relative 1e-12 for numeric comparison with identical decisions and masks mandatory. Timings, memory, UTC fields and hardware can vary. An exact held-out replay is pending separate owner authorization. Do not invoke the historical replay function under this approval.

The [runtime record](../reports/anomaly_detection_final/runtime_environment.json) pins Python and packages. Different scikit-learn releases can unpack different tree structures, NumPy and BLAS can change accumulation order, and dtype conversion can move a score through a strict cutoff. The loader rejects mismatches. Use the validated environment and trusted code plus controlled storage. A SHA-256 digest cannot authenticate an attacker-controlled manifest.
