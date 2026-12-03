"""add_sla_due_at

Revision ID: 004_complaint_sla
Revises: 003_issue_target_biro
Create Date: 2026-12-01 22:00:00.000000

E-19: tenggat SLA tiket berdasarkan prioritas (Tinggi 1 hari, Sedang 3 hari,
Rendah 7 hari). Kolom nullable + backfill dari `created_at`, sehingga tiket lama
langsung punya tenggat tanpa mengubah data lain.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "004_complaint_sla"
down_revision: Union[str, None] = "003_issue_target_biro"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("complaints", sa.Column("sla_due_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_complaints_sla_due_at", "complaints", ["sla_due_at"], unique=False)

    op.execute(
        """
        UPDATE complaints
        SET sla_due_at = created_at + CASE COALESCE(priority, 'Sedang')
            WHEN 'Tinggi' THEN INTERVAL '1 day'
            WHEN 'Rendah' THEN INTERVAL '7 days'
            ELSE INTERVAL '3 days'
        END
        WHERE sla_due_at IS NULL
        """
    )


def downgrade() -> None:
    op.drop_index("ix_complaints_sla_due_at", table_name="complaints")
    op.drop_column("complaints", "sla_due_at")