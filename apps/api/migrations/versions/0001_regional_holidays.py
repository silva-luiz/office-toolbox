"""Create the regional_holidays table.

Revision ID: 0001
Revises:
Create Date: 2026-12-17
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "regional_holidays",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("scope", sa.String(5), nullable=False),
        sa.Column("uf", sa.String(2), nullable=False),
        sa.Column("city", sa.String(120), nullable=True),
        sa.Column("month", sa.Integer(), nullable=False),
        sa.Column("day", sa.Integer(), nullable=False),
        sa.Column("year", sa.Integer(), nullable=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("source", sa.String(500), nullable=True),
        sa.CheckConstraint("scope IN ('state', 'city')", name="ck_regional_holidays_scope"),
        sa.CheckConstraint(
            "scope = 'state' OR city IS NOT NULL", name="ck_regional_holidays_city_required"
        ),
        sa.CheckConstraint("month BETWEEN 1 AND 12", name="ck_regional_holidays_month"),
        sa.CheckConstraint("day BETWEEN 1 AND 31", name="ck_regional_holidays_day"),
    )
    op.create_index("ix_regional_holidays_uf", "regional_holidays", ["uf"])


def downgrade() -> None:
    op.drop_index("ix_regional_holidays_uf", table_name="regional_holidays")
    op.drop_table("regional_holidays")
