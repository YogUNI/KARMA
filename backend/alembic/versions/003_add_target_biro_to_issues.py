"""add_target_biro_to_issues

Revision ID: 003_issue_target_biro
Revises: 002_add_keu_kmh
Create Date: 2026-12-01 21:00:00.000000

E-11: satu keluhan dapat memuat beberapa masalah dengan unit berbeda
("AC mati + wifi lemot" -> BSP dan BTI). Sebelumnya disposisi hanya tersimpan
sebagai satu `target_biro` di level analisis, sehingga unit kedua tidak pernah
melihat tiketnya.

Migrasi ini:
1. Menambah kolom `issues.target_biro` (nullable, indexed).
2. Backfill baris lama dari `analyses.result_json->>'target_biro'` (perilaku
   lama = satu unit untuk semua isu). Data lama tetap terbaca, tidak hilang.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "003_issue_target_biro"
down_revision: Union[str, None] = "002_add_keu_kmh"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("issues", sa.Column("target_biro", sa.String(length=10), nullable=True))
    op.create_index("ix_issues_target_biro", "issues", ["target_biro"], unique=False)

    # Backfill: ambil biro level-analisis sebagai biro setiap isu (perilaku pra-E-11).
    op.execute(
        """
        UPDATE issues AS i
        SET target_biro = a.result_json->>'target_biro'
        FROM analyses AS a
        WHERE i.analysis_id = a.id
          AND i.target_biro IS NULL
          AND a.result_json->>'target_biro' IS NOT NULL
        """
    )


def downgrade() -> None:
    op.drop_index("ix_issues_target_biro", table_name="issues")
    op.drop_column("issues", "target_biro")