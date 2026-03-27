"""relation result read model

Revision ID: 20260321_0004
Revises: 20260321_0003
Create Date: 2026-03-21 18:35:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260321_0004"
down_revision = "20260321_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())

    if "relation_result" not in table_names:
        op.create_table(
            "relation_result",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("sample_id", sa.String(length=64), nullable=True),
            sa.Column("external_key", sa.String(length=255), nullable=True),
            sa.Column("relation_type", sa.String(length=50), nullable=False),
            sa.Column("source_entity_type", sa.String(length=50), nullable=False),
            sa.Column("source_entity_id", sa.Integer(), nullable=True),
            sa.Column("target_entity_type", sa.String(length=50), nullable=False),
            sa.Column("target_entity_id", sa.Integer(), nullable=True),
            sa.Column("effective_start_date", sa.Date(), nullable=True),
            sa.Column("effective_end_date", sa.Date(), nullable=True),
            sa.Column("status", sa.String(length=50), nullable=False, server_default="candidate"),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
        )
        op.create_index(
            "ix_relation_result_external_key",
            "relation_result",
            ["external_key"],
            unique=True,
        )
        return

    existing_columns = {column["name"] for column in inspector.get_columns("relation_result")}
    existing_indexes = {index["name"] for index in inspector.get_indexes("relation_result")}

    with op.batch_alter_table("relation_result") as batch_op:
        if "sample_id" not in existing_columns:
            batch_op.add_column(sa.Column("sample_id", sa.String(length=64), nullable=True))
        if "external_key" not in existing_columns:
            batch_op.add_column(sa.Column("external_key", sa.String(length=255), nullable=True))

    if "ix_relation_result_external_key" not in existing_indexes:
        op.create_index(
            "ix_relation_result_external_key",
            "relation_result",
            ["external_key"],
            unique=True,
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())
    if "relation_result" not in table_names:
        return

    existing_indexes = {index["name"] for index in inspector.get_indexes("relation_result")}
    existing_columns = {column["name"] for column in inspector.get_columns("relation_result")}

    if "ix_relation_result_external_key" in existing_indexes:
        op.drop_index("ix_relation_result_external_key", table_name="relation_result")

    with op.batch_alter_table("relation_result") as batch_op:
        if "external_key" in existing_columns:
            batch_op.drop_column("external_key")
        if "sample_id" in existing_columns:
            batch_op.drop_column("sample_id")
