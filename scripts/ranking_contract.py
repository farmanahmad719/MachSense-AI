"""Step 11 ranking record validation. No model calls."""

import math
import re
from numbers import Real
from scripts.development_diagnostics import OUT, read, require


def validate_output(row):
    spec = read(OUT / "output_contract.json")
    require(set(row) == set(spec["fields"]), "fields")
    key = re.fullmatch(r"(LR|RF|XGB)-[UB]-F[12]-(1|6|12|24)h-[AB]", row["model_id"])
    require(
        key and int(key[2]) == row["horizon_hours"] and type(row["horizon_hours"]) is int,
        "identifier",
    )
    require(row["score_type"] == spec["score_types"][key[1]], "score type")
    for field in ["calibration_status", "model_version"]:
        require(row[field] == spec[field], field)
    s = row["score"]
    require(type(row["data_available"]) is bool, "availability")
    if row["data_available"]:
        require(
            isinstance(s, Real) and not isinstance(s, bool) and math.isfinite(s), "finite score"
        )
        require(key[1] != "RF" or 0 <= s <= 1, "RF bounds")
    else:
        require(s is None, "missing must be null")
    return True
