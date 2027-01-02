from sqlalchemy import text
from api.core.exceptions import Problem
from src import integrated_inference as core


def lock(s, key):
    value = s.execute(
        text(
            """SET NOCOUNT ON; DECLARE @rc int;
 EXEC @rc=sys.sp_getapplock @Resource=:key,@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=5000;
 SELECT @rc"""
        ),
        dict(key=key),
    ).scalar_one()
    if value < 0:
        raise Problem(503, "database_lock_timeout")


def validate_registry(s, seed=False):
    expected = []
    for k, r in core.registry().items():
        expected.append(
            dict(
                model_id=k,
                model_version=r["model_version"],
                family=r["kind"],
                research_role=r["role"],
                artifacts_json=core.encode(list(r["artifacts"].values())),
                schema_digest=r["schema_digest"],
                horizon_hours=r.get("horizon_hours"),
                features_json=core.encode(r["features"]),
                feature_set=r.get("feature_set", r.get("representation", "current")),
                score_type=r["score_space"],
                threshold=float(r["threshold"]),
                threshold_role=r["threshold_role"],
                diagnostic_threshold=r.get("budget_threshold"),
                method=r["method"],
            )
        )
    if seed:
        lock(s, "MachSenseAI:registry")
        if not s.execute(text("SELECT COUNT(*) FROM dbo.models")).scalar_one():
            fields = list(expected[0])
            s.execute(
                text(
                    "INSERT INTO dbo.models ("
                    + ",".join(fields)
                    + ") VALUES ("
                    + ",".join(":" + k for k in fields)
                    + ")"
                ),
                expected,
            )
        s.execute(
            text(
                "IF NOT EXISTS (SELECT 1 FROM dbo.contracts WHERE version=1) INSERT dbo.contracts VALUES (1,:units)"
            ),
            {"units": core.encode(core.UNITS)},
        )
    current = {
        r["model_id"]: dict(r)
        for r in s.execute(text("SELECT * FROM dbo.models")).mappings()
    }
    if current != {r["model_id"]: r for r in expected} or s.execute(
        text("SELECT units_json FROM dbo.contracts WHERE version=1")
    ).scalar_one() != core.encode(core.UNITS):
        raise Problem(503, "registry_mismatch")
