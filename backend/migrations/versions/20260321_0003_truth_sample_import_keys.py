"""truth sample import keys

Revision ID: 20260321_0003
Revises: 20260321_0002
Create Date: 2026-03-21 13:20:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260321_0003"
down_revision = "20260321_0002"
branch_labels = None
depends_on = None


TRACKED_TABLES = (
    "seed_target",
    "source_snapshot",
    "standard_term",
    "person",
    "organization",
    "tenure_fact",
)


def upgrade() -> None:
    for table_name in TRACKED_TABLES:
        op.add_column(table_name, sa.Column("sample_id", sa.String(length=64), nullable=True))
        op.add_column(
            table_name,
            sa.Column("external_key", sa.String(length=255), nullable=True),
        )
        op.create_index(
            f"ix_{table_name}_external_key",
            table_name,
            ["external_key"],
            unique=True,
        )


def downgrade() -> None:
    for table_name in reversed(TRACKED_TABLES):
        op.drop_index(f"ix_{table_name}_external_key", table_name=table_name)
        op.drop_column(table_name, "external_key")
        op.drop_column(table_name, "sample_id")
