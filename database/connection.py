"""Loopback Windows authentication only. Database names are not user input."""

from contextlib import contextmanager
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from api.core.exceptions import Problem


def engine_for(config, admin=False):
    name = "master" if admin else "MachSenseAI"
    dsn = f"DRIVER={{ODBC Driver 18 for SQL Server}};SERVER=.\\{config.sql_instance};DATABASE={name};Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate=yes;LongAsMax=yes"
    engine = create_engine(
        URL.create("mssql+pyodbc", query={"odbc_connect": dsn}),
        pool_size=4,
        max_overflow=2,
        pool_timeout=config.sql_timeout,
        pool_pre_ping=True,
        connect_args={"timeout": config.sql_timeout},
        hide_parameters=True,
    )

    @event.listens_for(engine, "connect")
    def timeout(conn, _):
        conn.timeout = config.sql_timeout

    return engine


def check_target(conn):
    if (
        conn.execute(
            text(
                """SELECT COUNT(*) FROM sys.extended_properties WHERE DB_NAME()='MachSenseAI'
 AND class=0 AND name='MachSenseOwner' AND CONVERT(nvarchar(50),value)='Phase2-development'"""
            )
        ).scalar_one()
        != 1
    ):
        raise Problem(503, "unrecognized_database")


class Database:
    def __init__(self, config):
        self.engine = engine_for(config)
        self.sessions = sessionmaker(self.engine)

    @contextmanager
    def session(self):
        try:
            with self.sessions.begin() as session:
                check_target(session)
                yield session
        except SQLAlchemyError as exc:
            raise Problem(503, "database_unavailable") from exc

    def ready(self):
        with self.session() as s:
            if (
                s.execute(
                    text("SELECT version_num FROM dbo.alembic_version")
                ).scalar_one()
                != "ms01"
                or s.execute(text("SELECT COUNT(*) FROM dbo.models")).scalar_one()
                != 104
            ):
                raise Problem(503, "database_not_initialized")

    def close(self):
        self.engine.dispose()
