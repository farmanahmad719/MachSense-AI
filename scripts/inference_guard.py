"""Step 16 entry point. Reject dataset paths before any project module runs."""

import os
import sys
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def guard(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes)):
        return
    p = os.path.abspath(os.fsdecode(args[0]))
    if os.path.normcase(p).startswith(os.path.normcase(str(ROOT / "data") + os.sep)) or (
        p.lower().endswith((".parquet", ".feather"))
        and Path(p) != ROOT / "reports/anomaly_correlation_matrix.parquet"
    ):
        raise PermissionError("Datasets forbidden in Step 16")


if __name__ == "__main__":
    sys.addaudithook(guard)
    sys.argv = sys.argv[1:]
    runpy.run_module("scripts." + sys.argv[0], run_name="__main__")
