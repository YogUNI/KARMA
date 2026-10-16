"""add_keu_kmh_to_issues_constraint

Revision ID: 002_add_keu_kmh
Revises: 001_initial_schema
Create Date: 2026-10-16 11:40:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '002_add_keu_kmh'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Perbarui CheckConstraint issues.category agar mencakup seluruh 8 kategori resmi KARMA (docs/06 §2.1)
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS ck_issues_chk_issues_category")
    op.execute(
        "ALTER TABLE issues ADD CONSTRAINT ck_issues_chk_issues_category "
        "CHECK (category IN ('AKD', 'FAS', 'DSN', 'ADM', 'KEU', 'KMH', 'KSJ', 'LLN', 'LNN'))"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS ck_issues_chk_issues_category")
    op.execute(
        "ALTER TABLE issues ADD CONSTRAINT ck_issues_chk_issues_category "
        "CHECK (category IN ('AKD', 'FAS', 'DSN', 'ADM', 'KSJ', 'LLN', 'LNN'))"
    )
