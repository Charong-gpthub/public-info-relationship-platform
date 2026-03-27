"""workspace crud fields

Revision ID: 20260321_0002
Revises: 20260321_0001
Create Date: 2026-03-21 10:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260321_0002"
down_revision = "20260321_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "seed_target",
        sa.Column("status", sa.String(length=50), nullable=False, server_default="active"),
    )
    op.add_column(
        "source_snapshot",
        sa.Column("seed_target_id", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("source_snapshot", "seed_target_id")
    op.drop_column("seed_target", "status")
