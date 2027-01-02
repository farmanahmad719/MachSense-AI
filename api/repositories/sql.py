"""Durable Notebook 09 transactions. Only static internal identifiers enter SQL text."""

from contextlib import contextmanager
from copy import copy
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import json
from sqlalchemy import text
from api.core.exceptions import Problem
from database.registry import lock, validate_registry
from src import integrated_inference as core


def ns(t):
    return core.stamp(t).value if t else None


def insert(session, table, values, output=None):
    fields = ",".join("[" + k + "]" for k in values)
    params = ",".join(":" + k for k in values)
    returning = " OUTPUT INSERTED." + output if output else ""
    result = session.execute(
        text(f"INSERT dbo.{table} ({fields}){returning} VALUES ({params})"), values
    )
    if output:
        return result.scalar_one()


def restore(session, engine, asset):
    row = (
        session.execute(
            text("SELECT * FROM dbo.checkpoints WHERE asset_id=:asset"),
            dict(asset=asset),
        )
        .mappings()
        .one_or_none()
    )
    latest = session.execute(
        text(
            "SELECT TOP(1) observed_ns FROM dbo.telemetry WHERE asset_id=:asset ORDER BY observed_ns DESC"
        ),
        dict(asset=asset),
    ).scalar_one_or_none()
    if row is None and latest is None:
        return 0
    try:
        if (
            not row
            or latest != row["last_ns"]
            or row["pipeline_digest"] != engine.identity
        ):
            raise ValueError()
        payload = json.loads(row["payload_json"])
        if payload["generation"] != row["generation"] or set(payload["state"]) != {
            asset
        }:
            raise ValueError()
        # Reuse the sealed parser and bounded history checks without editing Notebook 09.
        restored = copy(engine)
        restored.state = {}
        restored.generation = 0
        with TemporaryDirectory() as folder:
            path = Path(folder) / "checkpoint.json"
            path.write_text(
                core.encode(dict(payload=payload, sha256=row["payload_digest"]))
            )
            restored.restore(path, row["payload_digest"])
        h = restored.state[asset]
        if ns(h["last"]) != latest or h["segment"] != row["segment_id"]:
            raise ValueError()
        active = {
            (m, v["episodes"], ns(v["activation"]))
            for m, v in h["alerts"].items()
            if v["activation"]
        }
        stored = set(
            map(
                tuple,
                session.execute(
                    text(
                        "SELECT model_id,sequence_no,activation_ns FROM dbo.episodes WHERE asset_id=:asset AND status='active'"
                    ),
                    dict(asset=asset),
                ),
            )
        )
        if active != stored:
            raise ValueError()
        engine.state[asset] = h
        return restored.generation
    except (KeyError, TypeError, ValueError, OverflowError, IndexError) as e:
        raise Problem(409, "checkpoint_incompatible") from e


def episode(session, asset, stamp, score):
    a = score["alert"]
    if not a["active"] and not a["ended_episode"]:
        return
    keys = dict(
        asset_id=asset,
        model_id=score["model_id"],
        model_version=score["version"],
        sequence_no=a["episode_id"] or a["ended_episode"],
    )
    quality = core.encode(score["quality_flags"])
    if a["activation"] == stamp:
        insert(
            session,
            "episodes",
            dict(
                **keys,
                activation_ns=ns(stamp),
                last_active_ns=ns(stamp),
                status="active",
                quality_json=quality,
            ),
        )
        return
    update = (
        "last_active_ns=:t"
        if a["active"]
        else "closure_ns=:t,status='closed',closure_reason=:reason"
    )
    statement = f"""UPDATE dbo.episodes SET {update},quality_json=:q OUTPUT INSERTED.episode_id
 WHERE asset_id=:asset_id AND model_id=:model_id AND model_version=:model_version AND sequence_no=:sequence_no AND status='active'"""
    if (
        session.execute(
            text(statement), dict(**keys, t=ns(stamp), q=quality, reason=a["reset"])
        ).scalar_one_or_none()
        is None
    ):
        raise Problem(409, "episode_conflict")


def persist(session, engine, rows, results, generations):
    for r, o in zip(rows, results, strict=True):
        obs = insert(
            session,
            "telemetry",
            dict(
                asset_id=r["asset"],
                observed_ns=ns(r["timestamp"]),
                arrival_ns=ns(r.get("arrival")),
                segment_id=r["segment_id"],
                version=r["version"],
                quality=o["quality"],
                missing_json=core.encode(o["missing"]),
                **{n: r[n] for n in core.A + core.D},
            ),
            "observation_id",
        )
        for category in ("anomaly", "ranking"):
            for k, d in o[category].items():
                pid = insert(
                    session,
                    "predictions",
                    dict(
                        observation_id=obs,
                        model_id=k,
                        model_version=d["version"],
                        category=category,
                        score=d["score"],
                        margin=d["margin"],
                        raw_decision=d["alert"]["raw"],
                        available=d["available"],
                        reason=d["reason"],
                        batch_ms=o["batch_ms"],
                        alert_json=core.encode(d["alert"]),
                        fallback_json=(
                            core.encode(d["fallback"]) if d["fallback"] else None
                        ),
                    ),
                    "prediction_id",
                )
                x = d["explanation"]
                insert(
                    session,
                    "explanations",
                    dict(
                        prediction_id=pid,
                        method=engine.rows[k]["method"],
                        available=x["explanation_available"],
                        reason=x["unavailable_reason"],
                        dominant_sensor=(x.get("dominant_sensors") or [None])[0],
                        fidelity_error=x.get("additivity_error"),
                        detail_json=core.encode(x),
                    ),
                )
                episode(session, r["asset"], r["timestamp"], d)
    for asset, count in Counter(r["asset"] for r in rows).items():
        h = engine.state[asset]
        generation = generations[asset] + count
        payload = dict(
            version=1, identity=engine.identity, generation=generation, state={asset: h}
        )
        values = dict(
            asset_id=asset,
            version=1,
            generation=generation,
            last_ns=ns(h["last"]),
            segment_id=h["segment"],
            pipeline_digest=engine.identity,
            payload_digest=core.digest(payload),
            payload_json=core.encode(payload),
        )
        if not generations[asset]:
            insert(session, "checkpoints", values)
        else:
            fields = ",".join(k + "=:" + k for k in values if k != "asset_id")
            updated = session.execute(
                text(
                    f"UPDATE dbo.checkpoints SET {fields} OUTPUT INSERTED.generation WHERE asset_id=:asset_id AND generation=:old"
                ),
                dict(**values, old=generations[asset]),
            ).scalar_one_or_none()
            if updated != generation:
                raise Problem(409, "checkpoint_conflict")


class SQLStreams:
    def __init__(self, pipeline, settings, db):
        self.pipeline = pipeline
        self.settings = settings
        self.db = db
        db.ready()
        with db.session() as session:
            validate_registry(session)

    @contextmanager
    def transaction(self, assets):
        if len(assets) > self.settings.max_assets:
            raise Problem(429, "asset_limit")
        with self.db.session() as session:
            # Shared estimators stay in memory. Histories are always loaded from committed SQL.
            staged = copy(self.pipeline)
            staged.state = {}
            staged.generation = 0
            generations = {}
            for asset in sorted(assets):
                if asset != asset.strip():
                    raise Problem(422, "invalid_asset")
                lock(session, "asset:" + core.digest(asset))
                active = session.execute(
                    text(
                        "SELECT active FROM dbo.assets WITH(UPDLOCK) WHERE asset_id=:asset"
                    ),
                    dict(asset=asset),
                ).scalar_one_or_none()
                if active is None:
                    raise Problem(404, "unknown_asset")
                if not active:
                    raise Problem(409, "inactive_asset")
                generations[asset] = restore(session, staged, asset)
            staged.persist = lambda rows, results: persist(
                session, staged, rows, results, generations
            )
            try:
                yield staged
            finally:
                del staged.persist
