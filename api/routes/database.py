"""Bounded, read-only histories plus explicit synthetic asset registration."""

from typing import Annotated, Literal
import json
from fastapi import APIRouter, Depends, Request, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import text
from api.core.exceptions import Problem

router = APIRouter(prefix="/api/v1", tags=["SQL development"])


def database(request: Request):
    if request.app.state.service is None:
        raise Problem(503, "database_not_ready")
    return request.app.state.db


DB = Annotated[object, Depends(database)]


class Asset(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    asset_id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_.-]+$")
    asset_name: str = Field(min_length=1, max_length=100)
    machine_type: str = Field(min_length=1, max_length=100)
    operational_status: str = Field("unknown", min_length=1, max_length=32)
    active: bool = True
    synthetic: Literal[True]
    metadata: dict[str, str] = Field(default_factory=dict, max_length=32)

    @field_validator("asset_id", "asset_name", "machine_type", "operational_status")
    @classmethod
    def valid(cls, v):
        if v.strip() != v or v in (".", ".."):
            raise ValueError("Invalid identifier or label")
        return v


def decode(row):
    return {
        k.removesuffix("_json"): (
            json.loads(v) if k.endswith("_json") and v is not None else v
        )
        for k, v in row.items()
    }


def find(session, statement, key):
    row = session.execute(text(statement), dict(key=key)).mappings().one_or_none()
    if row is None:
        raise Problem(404, "not_found")
    return decode(row)


def asset_row(session, key):
    if key != key.strip():
        raise Problem(404, "not_found")
    return find(session, "SELECT * FROM dbo.assets WHERE asset_id=:key", key)


@router.post("/assets", status_code=201)
def register(asset: Asset, request: Request, db: DB):
    from api.repositories.sql import insert
    from database.registry import lock
    from src.integrated_inference import encode

    with db.session() as s:
        lock(s, "MachSenseAI:asset-admission")
        if s.execute(
            text("SELECT COUNT(*) FROM dbo.assets WHERE asset_id=:k"),
            dict(k=asset.asset_id),
        ).scalar_one():
            raise Problem(409, "asset_exists")
        if (
            s.execute(text("SELECT COUNT(*) FROM dbo.assets")).scalar_one()
            >= request.app.state.service.settings.max_assets
        ):
            raise Problem(429, "asset_limit")
        insert(
            s,
            "assets",
            dict(
                **asset.model_dump(exclude={"metadata"}),
                metadata_json=encode(asset.metadata),
            ),
        )
        return asset_row(s, asset.asset_id)


@router.get("/assets")
def assets(
    db: DB,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0, le=1000000),
):
    with db.session() as s:
        return [
            decode(r)
            for r in s.execute(
                text(
                    "SELECT * FROM dbo.assets ORDER BY asset_id OFFSET :offset ROWS FETCH NEXT :limit ROWS ONLY"
                ),
                dict(limit=limit, offset=offset),
            ).mappings()
        ]


@router.get("/assets/{asset_id}")
def asset(asset_id: str, db: DB):
    with db.session() as s:
        return asset_row(s, asset_id)


class Window(BaseModel):
    limit: int = Field(50, ge=1, le=200)
    offset: int = Field(0, ge=0, le=1000000)
    start: str | None = None
    end: str | None = None


queries = {
    "telemetry": (
        "SELECT t.*,c.units_json FROM dbo.telemetry t JOIN dbo.contracts c ON t.version=c.version",
        "observed_ns",
        "observation_id",
    ),
    "predictions": (
        """SELECT t.asset_id,t.observed_ns,p.*,m.threshold,m.score_type,m.threshold_role,m.horizon_hours,m.schema_digest FROM dbo.telemetry t JOIN dbo.predictions p ON t.observation_id=p.observation_id JOIN dbo.models m ON m.model_id=p.model_id""",
        "observed_ns",
        "prediction_id",
    ),
    "alerts": ("SELECT t.* FROM dbo.episodes t", "activation_ns", "episode_id"),
}


def history(db, key, kind, w):
    from api.repositories.sql import ns

    query, col, pk = queries[kind]
    params = dict(key=key, offset=w.offset, limit=w.limit)
    query += " WHERE t.asset_id=:key"
    if w.start is not None or w.end is not None:
        try:
            if not w.start or not w.end:
                raise ValueError()
            start, end = ns(w.start), ns(w.end)
            if not 0 < end - start <= 31 * 86400 * 10**9:
                raise ValueError()
        except (ValueError, OverflowError, TypeError):
            raise Problem(422, "invalid_window")
        query += f" AND t.{col}>=:start AND t.{col}<:end"
        params.update(start=start, end=end)
    query += f" ORDER BY t.{col} DESC,{pk} DESC OFFSET :offset ROWS FETCH NEXT :limit ROWS ONLY"
    with db.session() as s:
        asset_row(s, key)
        return [decode(r) for r in s.execute(text(query), params).mappings()]


@router.get("/assets/{asset_id}/telemetry")
def telemetry(asset_id: str, db: DB, window: Annotated[Window, Query()]):
    return history(db, asset_id, "telemetry", window)


@router.get("/assets/{asset_id}/predictions")
def predictions(asset_id: str, db: DB, window: Annotated[Window, Query()]):
    return history(db, asset_id, "predictions", window)


@router.get("/assets/{asset_id}/alerts")
def alerts(asset_id: str, db: DB, window: Annotated[Window, Query()]):
    return history(db, asset_id, "alerts", window)


@router.get("/alerts/{episode_id}")
def alert(episode_id: Annotated[int, Field(gt=0, lt=2**63)], db: DB):
    with db.session() as s:
        return find(s, "SELECT * FROM dbo.episodes WHERE episode_id=:key", episode_id)


@router.get("/predictions/{prediction_id}/explanation")
def explanation(prediction_id: Annotated[int, Field(gt=0, lt=2**63)], db: DB):
    with db.session() as s:
        return find(
            s, "SELECT * FROM dbo.explanations WHERE prediction_id=:key", prediction_id
        )
