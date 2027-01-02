"""Explicit create, upgrade and verify operations for the dedicated development DB."""

import sys
from alembic.config import Config
from alembic import command
from sqlalchemy import text, inspect
from api.core.config import Settings, ROOT
from database.connection import engine_for, Database, check_target
from database.registry import validate_registry


def create(config):
    admin = engine_for(config, admin=True)
    try:
        with admin.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
            if (
                c.exec_driver_sql("SELECT DB_ID(N'MachSenseAI')").scalar_one()
                is not None
            ):
                raise RuntimeError("Refusing to create over existing database")
            c.exec_driver_sql("CREATE DATABASE [MachSenseAI]")
            c.exec_driver_sql("USE [MachSenseAI]")
            c.exec_driver_sql(
                "EXEC sys.sp_addextendedproperty @name=N'MachSenseOwner',@value=N'Phase2-development'"
            )
    finally:
        admin.dispose()


def verify(db):
    db.ready()
    with db.session() as s:
        validate_registry(s)
        inspector = inspect(s.connection())
        for table in [
            "assets",
            "contracts",
            "models",
            "telemetry",
            "predictions",
            "episodes",
            "explanations",
            "checkpoints",
        ]:
            assert inspector.get_pk_constraint(table, schema="dbo")[
                "constrained_columns"
            ]
        names = set(
            s.execute(
                text(
                    "SELECT name FROM sys.indexes WHERE object_id IN (SELECT object_id FROM sys.tables WHERE schema_id=SCHEMA_ID('dbo')) AND is_disabled=0"
                )
            ).scalars()
        )
        assert {
            "uq_asset_time",
            "uq_prediction",
            "uq_open_episode",
            "ix_episode_time",
            "ix_prediction_model",
        } <= names
        assert (
            s.execute(
                text(
                    "SELECT COUNT(*) FROM sys.foreign_keys WHERE is_disabled=0 AND is_not_trusted=0"
                )
            ).scalar_one()
            == 9
        )
        assert not s.execute(
            text(
                "SELECT COUNT(*) FROM sys.check_constraints WHERE is_disabled=1 OR is_not_trusted=1"
            )
        ).scalar_one()
    print("ms01: 8 tables, 104 models, registry and indexes verified")


def main(action):
    config = Settings()
    if action == "create":
        create(config)
    db = Database(config)
    try:
        if action in ("create", "upgrade"):
            cfg = Config()
            cfg.set_main_option("script_location", str(ROOT / "database/migrations"))
            with db.engine.begin() as c:
                check_target(c)
                cfg.attributes["connection"] = c
                command.upgrade(cfg, "head")
            with db.session() as s:
                validate_registry(s, seed=True)
        verify(db)
    finally:
        db.close()


if __name__ == "__main__":
    main(sys.argv[1])
