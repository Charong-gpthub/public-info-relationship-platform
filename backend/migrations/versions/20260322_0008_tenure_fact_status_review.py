"""tenure fact status review

Revision ID: 20260322_0008
Revises: 20260321_0007
Create Date: 2026-03-22 10:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260322_0008"
down_revision = "20260321_0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())
    if "tenure_fact" not in table_names:
        return

    existing_columns = {column["name"] for column in inspector.get_columns("tenure_fact")}
    if "status" not in existing_columns:
        with op.batch_alter_table("tenure_fact") as batch_op:
            batch_op.add_column(
                sa.Column(
                    "status",
                    sa.String(length=50),
                    nullable=False,
                    server_default="candidate",
                )
            )

    op.execute(
        sa.text(
            """
            UPDATE tenure_fact
            SET status = CASE
                WHEN external_key LIKE 'sample:%' THEN 'candidate'
                WHEN external_key LIKE 'extract:%' THEN 'extracted'
                ELSE COALESCE(status, 'candidate')
            END
            """
        )
    )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())
    if "tenure_fact" not in table_names:
        return

    existing_columns = {column["name"] for column in inspector.get_columns("tenure_fact")}
    if "status" in existing_columns:
        with op.batch_alter_table("tenure_fact") as batch_op:
            batch_op.drop_column("status")
