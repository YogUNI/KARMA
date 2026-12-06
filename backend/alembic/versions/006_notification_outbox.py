"""notification_outbox (E-20)

Revision ID: 006_notification_outbox
Revises: 005_override_reason
Create Date: 2026-12-06 19:20:00.000000

Tabel outbox agar notifikasi tiket tidak memblokir request pembuatan keluhan.
Payload HANYA metadata (tanpa teks keluhan).
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "006_notification_outbox"
down_revision: Union[str, None] = "005_override_reason"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "notification_outbox",
        sa.Column("id", sa.Integer(), sa.Identity(), primary_key=True),
        sa.Column("complaint_id", sa.Integer(), sa.ForeignKey("complaints.id"), nullable=True),
        sa.Column("ticket_code", sa.String(length=50), nullable=False),
        sa.Column("penerima", sa.String(length=255), nullable=True),
        sa.Column("kanal", sa.String(length=20), nullable=False, server_default="log"),
        sa.Column("payload", JSONB(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="pending"),
        sa.Column("percobaan", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_notification_outbox_status", "notification_outbox", ["status"])
    op.create_index("ix_notification_outbox_ticket_code", "notification_outbox", ["ticket_code"])


def downgrade() -> None:
    op.drop_index("ix_notification_outbox_ticket_code", table_name="notification_outbox")
    op.drop_index("ix_notification_outbox_status", table_name="notification_outbox")
    op.drop_table("notification_outbox")