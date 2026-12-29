# Notebook 06 consolidation

[Active notebook](notebooks/06_failure_prediction_consolidated.ipynb) · [Cell mapping](reports/failure_prediction/consolidation/v1/cell_mapping.csv) · [Verification summary](reports/failure_prediction/consolidation/v1/integrity_verification.json)

The four original notebooks remain in place as the immutable Steps 1–6 snapshots. Their SHA-256 digests matched their respective manifests before and after consolidation. All 76 files listed across the four prior output inventories matched. No historical notebook, script, report, model or manifest was edited. The original Step 1 notebook already differed from Git HEAD at preflight. Its accepted digest was the reference.

## What changed

The active copy has 112 cells. One new Markdown guide precedes 111 source cells in original order. The mapping uses zero-based indices and excludes the new guide at index 0. Each copied cell carries the same provenance fields in metadata. There were 0 ID collisions. All final IDs are unique.

All 40 code cells preserve their source, execution counts and 40 saved outputs exactly. This includes 5 HTML table outputs and 10 embedded figures. Both linked figures and the original Markdown warning table are preserved. All outputs are historical. No cell was executed, no dataset was opened and no model was run.

Standardized step headings and shortened 55 Markdown cells. Markdown went from 3,589 to 1,796 whitespace-separated words including the new guide. Detailed methods and interview material remain in the existing external documents.

## Static verification

Validated notebook structure, Python compilation, import locations, local exported names, undefined names across the ordered code, report files and 16 relative link occurrences. Runtime behavior was not retested. Step 2 would read training and validation data if executed. Earlier scripts that publish Step 1 should not be used to rebuild the active notebook.

Start from the repository root or notebooks directory. Steps 2, 3 and 4 each replace OUT. Step 4 also replaces the Step 1 read helper. Steps 5 and 6 depend on the preceding setup and Step 6 uses the Step 5 availability table. Restore the relevant setup before revisiting earlier cells. Source-local execution counts repeat by design.

## Future workflow

Append approved Steps 7–16 to the active notebook. Preserve each accepted checkpoint separately in a versioned snapshot with its own manifest. The verification summary records hashes for frozen inputs only. It imposes no whole-file hash constraint on the working notebook. For later output revisions, update the cell provenance to distinguish new executions from imported evidence.

The supervised evaluation protocol remains pending approval. Step 7 has not begun.
