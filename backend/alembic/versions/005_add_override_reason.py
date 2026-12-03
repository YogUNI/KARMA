"""add_override_reason

Revision ID: 005_override_reason
Revises: 004_complaint_sla
Create Date: 2026-12-01 22:30:00.000000

E-21: `overrides.reason` wajib ada. Sebelumnya kolom ini tidak ada, padahal
`PATCH /admin/complaints/{id}` mengirim `reason=` ke model Override — akibatnya
perubahan prioritas gagal 500 (temuan audit 2026-11-30).

Backfill: baris lama diberi alasan eksplisit agar tidak tampak seperti data asli.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "005_override_reason"
down_revision: Union[str, None] = "004_complaint_sla"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("overrides", sa.Column("reason", sa.Text(), nullable=True))
    op.execute(
        """
        UPDATE overrides
        SET reason = 'Backfill migrasi 005: alasan asli tidak tercatat sebelum E-21'
        WHERE reason IS NULL
        """
    )


def downgrade() -> None:
    op.drop_column("overrides", "reason")