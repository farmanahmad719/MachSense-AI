"""Initial synthetic development schema. No destructive downgrade."""

from pathlib import Path
from alembic import op

revision = "ms01"
down_revision = None


def upgrade():
    op.get_bind().exec_driver_sql(
        (Path(__file__).resolve().parents[2] / "schema.sql").read_text(encoding="utf8")
    )


def downgrade():
    raise RuntimeError("Forward-only development schema")
