"""timeline result read model

Revision ID: 20260321_0007
Revises: 20260321_0006
Create Date: 2026-03-21 23:45:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260321_0007"
down_revision = "20260321_0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())

    if "timeline_event_result" not in table_names:
        op.create_table(
            "timeline_event_result",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("sample_id", sa.String(length=64), nullable=True),
            sa.Column("external_key", sa.String(length=255), nullable=True),
            sa.Column("subject_type", sa.String(length=50), nullable=False),
            sa.Column("subject_id", sa.Integer(), nullable=True),
            sa.Column("organization_id", sa.Integer(), nullable=True),
            sa.Column("title_term_id", sa.Integer(), nullable=True),
            sa.Column("event_type", sa.String(length=50), nullable=False),
            sa.Column("event_date", sa.Date(), nullable=True),
            sa.Column(
                "status",
                sa.String(length=50),
                nullable=False,
                server_default="candidate",
            ),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.ForeignKeyConstraint(["organization_id"], ["organization.id"]),
            sa.ForeignKeyConstraint(["title_term_id"], ["standard_term.id"]),
        )
        op.create_index(
            "ix_timeline_event_result_external_key",
            "timeline_event_result",
            ["external_key"],
            unique=True,
        )
        return

    existing_columns = {
        column["name"] for column in inspector.get_columns("timeline_event_result")
    }
    existing_indexes = {
        index["name"] for index in inspector.get_indexes("timeline_event_result")
    }

    with op.batch_alter_table("timeline_event_result") as batch_op:
        if "sample_id" not in existing_columns:
            batch_op.add_column(sa.Column("sample_id", sa.String(length=64), nullable=True))
        if "external_key" not in existing_columns:
            batch_op.add_column(
                sa.Column("external_key", sa.String(length=255), nullable=True)
            )
        if "organization_id" not in existing_columns:
            batch_op.add_column(sa.Column("organization_id", sa.Integer(), nullable=True))
            batch_op.create_foreign_key(
                "fk_timeline_event_result_organization_id",
                "organization",
                ["organization_id"],
                ["id"],
            )
        if "title_term_id" not in existing_columns:
            batch_op.add_column(sa.Column("title_term_id", sa.Integer(), nullable=True))
            batch_op.create_foreign_key(
                "fk_timeline_event_result_title_term_id",
                "standard_term",
                ["title_term_id"],
                ["id"],
            )

    if "ix_timeline_event_result_external_key" not in existing_indexes:
        op.create_index(
            "ix_timeline_event_result_external_key",
            "timeline_event_result",
            ["external_key"],
            unique=True,
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())
    if "timeline_event_result" not in table_names:
        return

    existing_indexes = {
        index["name"] for index in inspector.get_indexes("timeline_event_result")
    }
    existing_columns = {
        column["name"] for column in inspector.get_columns("timeline_event_result")
    }

    if "ix_timeline_event_result_external_key" in existing_indexes:
        op.drop_index(
            "ix_timeline_event_result_external_key",
            table_name="timeline_event_result",
        )

    with op.batch_alter_table("timeline_event_result") as batch_op:
        if "title_term_id" in existing_columns:
            batch_op.drop_constraint(
                "fk_timeline_event_result_title_term_id",
                type_="foreignkey",
            )
            batch_op.drop_column("title_term_id")
        if "organization_id" in existing_columns:
            batch_op.drop_constraint(
                "fk_timeline_event_result_organization_id",
                type_="foreignkey",
            )
            batch_op.drop_column("organization_id")
        if "external_key" in existing_columns:
            batch_op.drop_column("external_key")
        if "sample_id" in existing_columns:
            batch_op.drop_column("sample_id")
