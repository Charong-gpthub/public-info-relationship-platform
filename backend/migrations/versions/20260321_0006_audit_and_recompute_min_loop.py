"""audit and recompute min loop

Revision ID: 20260321_0006
Revises: 20260321_0005
Create Date: 2026-03-21 19:10:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260321_0006"
down_revision = "20260321_0005"
branch_labels = None
depends_on = None


def _table_exists(table_name: str) -> bool:
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    return table_name in inspector.get_table_names()


def _has_column(table_name: str, column_name: str) -> bool:
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    return column_name in {column["name"] for column in inspector.get_columns(table_name)}


def upgrade() -> None:
    if not _table_exists("change_set"):
        op.create_table(
            "change_set",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("name", sa.String(length=255), nullable=False),
            sa.Column("status", sa.String(length=50), nullable=False, server_default="draft"),
            sa.Column("summary", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
        )

    if not _table_exists("review_log"):
        op.create_table(
            "review_log",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("change_set_id", sa.Integer(), nullable=True),
            sa.Column("entity_type", sa.String(length=50), nullable=False),
            sa.Column("entity_id", sa.Integer(), nullable=False),
            sa.Column("action", sa.String(length=50), nullable=False),
            sa.Column("reason", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.ForeignKeyConstraint(["change_set_id"], ["change_set.id"], name="fk_review_log_change_set_id"),
        )
    elif not _has_column("review_log", "change_set_id"):
        op.add_column("review_log", sa.Column("change_set_id", sa.Integer(), nullable=True))

    if not _has_column("seed_target", "needs_recompute"):
        op.add_column(
            "seed_target",
            sa.Column(
                "needs_recompute",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
        )


def downgrade() -> None:
    if _has_column("seed_target", "needs_recompute"):
        op.drop_column("seed_target", "needs_recompute")

    if _table_exists("review_log"):
        op.drop_table("review_log")

    if _table_exists("change_set"):
        op.drop_table("change_set")
