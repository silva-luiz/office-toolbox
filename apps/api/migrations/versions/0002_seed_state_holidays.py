"""Seed the state holidays from data/state_holidays.csv.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-17
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from toolbox_api.tools.deadlines.seed import load_state_holidays

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

regional_holidays = sa.table(
    "regional_holidays",
    sa.column("scope", sa.String),
    sa.column("uf", sa.String),
    sa.column("month", sa.Integer),
    sa.column("day", sa.Integer),
    sa.column("name", sa.String),
    sa.column("source", sa.String),
)


def upgrade() -> None:
    op.bulk_insert(regional_holidays, [{"scope": "state", **row} for row in load_state_holidays()])


def downgrade() -> None:
    op.execute(regional_holidays.delete().where(regional_holidays.c.scope == "state"))
