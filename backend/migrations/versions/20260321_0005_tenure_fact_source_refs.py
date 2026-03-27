"""tenure fact source refs

Revision ID: 20260321_0005
Revises: 20260321_0004
Create Date: 2026-03-21 18:15:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260321_0005"
down_revision = "20260321_0004"
branch_labels = None
depends_on = None


def _has_column(table_name: str, column_name: str) -> bool:
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    return column_name in {column["name"] for column in inspector.get_columns(table_name)}


def upgrade() -> None:
    if not _has_column("tenure_fact", "source_refs_json"):
        op.add_column("tenure_fact", sa.Column("source_refs_json", sa.Text(), nullable=True))


def downgrade() -> None:
    if _has_column("tenure_fact", "source_refs_json"):
        op.drop_column("tenure_fact", "source_refs_json")
