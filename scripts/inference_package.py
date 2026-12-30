"""Build a reference-only package after validating the Step 15 evidence chain."""

import json, subprocess
from scripts.verify_mentor_review import verify_complete
from scripts.operational_freeze import (
    ROOT,
    BASE,
    OP,
    IND,
    BOOK,
    REG,
    PRIOR,
    gate,
    confirm,
    read,
    digest,
    require,
    rel,
    write,
)
from scripts.forecast_ranking import SETS, ENV

OUT = BASE / "frozen_inference/v1"
ARCH = ROOT / "archive/notebooks/failure_prediction/steps_01_15/v1" / BOOK.name
OLD = ROOT / "mentor_review_v1.json"
T = "6b302c5822644529a8d52d366462342df0cd937c7e458a52c1546c3d71a0179b"
P = "bfd7156eba89d997ad75c0d76336a7e544e9d119c363eb0101d2049f9a788e01"
STATUS = "REPRODUCIBLE_OFFLINE_RESEARCH_CANDIDATE"
FIELDS = ["timestamp", "stream_id", "segment_id"] + SETS["A"]


def historical():
    require(
        digest(OLD) == "f792192e31c42caa1203be1ec075f99e9470b3dc959d77bd2c771e561016b67d",
        "mentor record",
    )
    require(
        digest(REG) == T and digest(IND / "prospective_evaluation_protocol.json") == P,
        "registry or protocol",
    )
    for name, h in read(OLD)["sha256"].items():
        path = ROOT / name
        if path == BOOK and ARCH.exists():
            path = ARCH
        require(digest(path) == h, name)
    copies = {}
    for step, key, phrase in [
        ("13", "RF-U-F2-1h-A", "85 true-positive"),
        ("14", "RF-U-F2-24h-A", "1,306.75"),
    ]:
        path = ROOT / f"CODEX_NOTEBOOK_06_STEP_{step}_REPORT_CLARIFIED.md"
        txt = path.read_text(encoding="utf8")
        require(
            key in txt and phrase in txt and "Fold 2" in txt and "failure event F3" in txt,
            "reading copy",
        )
        original = path.with_name(path.name.replace("_CLARIFIED", "")).read_text(encoding="utf8")
        lines = txt.splitlines()
        same = [line for line in lines if line and not line.startswith(">") and key not in line]
        require(same == [line for line in original.splitlines() if line and key not in line], step)
        copies[rel(path)] = digest(path)
    return copies


def build():
    copies = historical()
    verify_complete()
    df, records = gate()
    require(df.loc["RF-U-F2-1h-A", "eval_events"] == "F3", "fold")
    if not ARCH.exists():
        ARCH.parent.mkdir(parents=True, exist_ok=True)
        with ARCH.open("xb") as f:
            f.write(BOOK.read_bytes())
    require(digest(BOOK) == digest(ARCH), "snapshot")
    OUT.mkdir(parents=True, exist_ok=True)
    lock = confirm()["rows"]
    types = read(PRIOR / "output_contract.json")["score_types"]
    rows = {}
    for key, (r, path) in sorted(records.items()):
        item = lock[key]
        a = r["algorithm"]
        require(
            item["id"] == key
            and item["artifact"] == rel(path.parent)
            and item["available"]
            and r["eval_events"] == f"F{r['fold']+1}",
            key,
        )

        def ref(name):
            return dict(path=rel(path.parent / name), sha256=r["hashes"][name])

        rows[key] = dict(
            model_id=key,
            family=a,
            model_version="v1",
            training_fold=r["fold"],
            training_events=r["train_events"],
            evaluated_event=r["eval_events"],
            horizon_hours=r["hours"],
            feature_set=r["configuration"],
            features=r["features"],
            weighting="balanced" if r["weight"] == "B" else "unweighted",
            estimator=ref("model.ubj" if a == "XGB" else "model.joblib"),
            scaler=ref("scale.joblib") if a == "LR" else None,
            score_type=types[a],
            orientation="higher ranks first",
            threshold=item["threshold"],
            threshold_registry=rel(REG),
            threshold_registry_sha256=T,
            persistence_seconds=30,
            max_gap_seconds=20,
            runtime=ENV,
            readiness=STATUS,
            calibration_status="uncalibrated",
        )
    require(len(rows) == 96, "registry")
    write(
        OUT / "preflight.json",
        dict(
            snapshot=rel(ARCH),
            snapshot_sha256=digest(ARCH),
            verified_models=96,
            verified_scalers=32,
            verified_evaluation_arrays=96,
            thresholds_sha256=T,
            prospective_sha256=P,
            reading_copies=copies,
            runtime=ENV,
            git=subprocess.check_output(
                ["git", "--no-optional-locks", "status", "-sb"], cwd=ROOT, text=True
            ).splitlines(),
        ),
    )
    write(OUT / "model_registry.json", rows)
    write(
        OUT / "input_schema.json",
        dict(
            ordered_fields=FIELDS,
            timestamp="timezone-naive pandas Timestamp or datetime; strictly increasing per stream/model",
            stream_id="nonempty string",
            segment_id="integer",
            measurements="processed float64, numeric only; null/NaN/infinity unavailable",
            units={
                n: "unchanged processed scale; units not specified by frozen feature registry"
                for n in SETS["A"]
            },
            extras="reject all other fields including targets and maintenance information",
            source="processed sensors only",
        ),
    )
    write(OUT / "feature_contract.json", read(BASE / "steps_04_06/v1/feature_specification.json"))
    write(
        OUT / "alert_policy.json",
        dict(
            threshold_registry=rel(REG),
            sha256=T,
            comparison="strict >",
            persistence_seconds=30,
            max_gap_seconds=20,
            history="seven observations, reset on segment, explicit reset or excessive gap",
            activation="first observed, no backdating",
            persistence_reset=["unavailable", "non-exceedance", "segment", "gap", "explicit reset"],
            purpose="offline research only",
        ),
    )
    write(OUT / "runtime.json", ENV)
    write(
        OUT / "readiness_assessment.json",
        dict(
            status=STATUS,
            independent_validation="NOT_INDEPENDENTLY_VALIDATED",
            deployment="NOT_APPROVED_FOR_PRODUCTION",
            selection=None,
            scope="synthetic inference plus stored development trace replay",
        ),
    )
    write(
        OUT / "output_schema.json",
        dict(
            required=[
                "timestamp",
                "stream_id",
                "segment_id",
                "model_id",
                "model_version",
                "horizon_hours",
                "score_type",
                "data_available",
                "unavailability_reason",
                "score",
                "threshold",
                "raw_alert",
                "persistence_state",
                "alert_active",
                "elapsed_seconds",
                "activation",
                "episode_id",
                "reset_reason",
                "calibration_status",
                "readiness",
            ],
            nullable=[
                "score",
                "raw_alert",
                "alert_active",
                "elapsed_seconds",
                "activation",
                "episode_id",
                "reset_reason",
                "unavailability_reason",
            ],
            unavailable="null score, decisions and duration; reason required",
            states=["unavailable", "below_or_equal", "pending", "active"],
            calibration_status="uncalibrated",
            readiness=STATUS,
        ),
    )
    files = [
        "model_registry",
        "input_schema",
        "output_schema",
        "feature_contract",
        "alert_policy",
        "runtime",
        "readiness_assessment",
    ]
    write(
        OUT / "package_manifest.json",
        dict(
            version="v1",
            mode="repository-relative verified references",
            models=96,
            scalers=32,
            files={name + ".json": digest(OUT / (name + ".json")) for name in files},
            thresholds=T,
            trust="Only trusted local project files. Hashes detect changes but cannot establish pickle safety.",
        ),
    )
    print(digest(OUT / "package_manifest.json"))


if __name__ == "__main__":
    build()
