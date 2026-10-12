"""initial_schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-10-12 08:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Tabel admins
    op.create_table(
        'admins',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False, server_default='Admin Kampus'),
        sa.Column('role', sa.String(length=20), nullable=False, server_default='admin'),
        sa.Column('biro', sa.String(length=20), nullable=False, server_default='ALL'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_admins')),
        sa.UniqueConstraint('email', name=op.f('uq_admins_email'))
    )
    op.create_index(op.f('ix_admins_email'), 'admins', ['email'], unique=True)

    # 2. Tabel complaints
    op.create_table(
        'complaints',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('ticket_code', sa.String(length=8), nullable=False),
        sa.Column('text_masked', sa.Text(), nullable=False),
        sa.Column('is_anonymous', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('contact_encrypted', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=20), server_default='baru', nullable=False),
        sa.Column('needs_human_review', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('priority', sa.String(length=10), nullable=True),
        sa.Column('sensitive', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint(
            "status IN ('baru', 'ditinjau', 'sedang_diproses', 'diproses', 'selesai', 'ditolak')",
            name=op.f('ck_complaints_chk_complaints_status')
        ),
        sa.CheckConstraint(
            "priority IS NULL OR priority IN ('Rendah', 'Sedang', 'Tinggi')",
            name=op.f('ck_complaints_chk_complaints_priority')
        ),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_complaints')),
        sa.UniqueConstraint('ticket_code', name=op.f('uq_complaints_ticket_code'))
    )
    op.create_index(op.f('ix_complaints_ticket_code'), 'complaints', ['ticket_code'], unique=True)
    op.create_index(op.f('ix_complaints_status'), 'complaints', ['status'], unique=False)
    op.create_index(op.f('ix_complaints_priority'), 'complaints', ['priority'], unique=False)
    op.create_index(op.f('ix_complaints_created_at'), 'complaints', ['created_at'], unique=False)
    op.create_index(op.f('ix_complaints_needs_human_review'), 'complaints', ['needs_human_review'], unique=False)
    op.create_index(op.f('ix_complaints_sensitive'), 'complaints', ['sensitive'], unique=False)

    # 3. Tabel analyses
    op.create_table(
        'analyses',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('complaint_id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.String(length=20), nullable=False),
        sa.Column('model_name', sa.String(length=100), nullable=False),
        sa.Column('prompt_version', sa.String(length=20), server_default='v1', nullable=False),
        sa.Column('result_json', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('valid', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('emotion', sa.String(length=20), nullable=True),
        sa.Column('sarcasm', sa.Boolean(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('priority_reason', sa.Text(), nullable=True),
        sa.Column('latency_ms', sa.Integer(), server_default='0', nullable=False),
        sa.Column('tokens_in', sa.Integer(), nullable=True),
        sa.Column('tokens_out', sa.Integer(), nullable=True),
        sa.Column('cost_estimate', sa.Float(), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['complaint_id'], ['complaints.id'], name=op.f('fk_analyses_complaint_id_complaints'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_analyses'))
    )
    op.create_index(op.f('ix_analyses_complaint_id'), 'analyses', ['complaint_id'], unique=False)

    # 4. Tabel issues
    op.create_table(
        'issues',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('analysis_id', sa.Integer(), nullable=False),
        sa.Column('category', sa.String(length=3), nullable=False),
        sa.Column('detail', sa.Text(), nullable=False),
        sa.Column('entities_json', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('evidence_span', sa.Text(), nullable=False),
        sa.Column('evidence_ok', sa.Boolean(), server_default='true', nullable=False),
        sa.CheckConstraint(
            "category IN ('AKD', 'FAS', 'DSN', 'ADM', 'KSJ', 'LLN', 'LNN')",
            name=op.f('ck_issues_chk_issues_category')
        ),
        sa.ForeignKeyConstraint(['analysis_id'], ['analyses.id'], name=op.f('fk_issues_analysis_id_analyses'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_issues'))
    )
    op.create_index(op.f('ix_issues_analysis_id'), 'issues', ['analysis_id'], unique=False)

    # 5. Tabel embeddings
    op.create_table(
        'embeddings',
        sa.Column('complaint_id', sa.Integer(), nullable=False),
        sa.Column('model_name', sa.String(length=100), nullable=False),
        sa.Column('dim', sa.Integer(), nullable=False),
        sa.Column('vector', sa.ARRAY(sa.Float()), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['complaint_id'], ['complaints.id'], name=op.f('fk_embeddings_complaint_id_complaints'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('complaint_id', name=op.f('pk_embeddings'))
    )

    # 6. Tabel clusters & cluster_members
    op.create_table(
        'clusters',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('label', sa.String(length=255), nullable=True),
        sa.Column('category', sa.String(length=10), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_clusters'))
    )

    op.create_table(
        'cluster_members',
        sa.Column('cluster_id', sa.Integer(), nullable=False),
        sa.Column('complaint_id', sa.Integer(), nullable=False),
        sa.Column('similarity', sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(['cluster_id'], ['clusters.id'], name=op.f('fk_cluster_members_cluster_id_clusters'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['complaint_id'], ['complaints.id'], name=op.f('fk_cluster_members_complaint_id_complaints'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('cluster_id', 'complaint_id', name=op.f('pk_cluster_members'))
    )

    # 7. Tabel replies
    op.create_table(
        'replies',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('complaint_id', sa.Integer(), nullable=False),
        sa.Column('draft_text', sa.Text(), nullable=True),
        sa.Column('final_text', sa.Text(), nullable=True),
        sa.Column('approved_by', sa.Integer(), nullable=True),
        sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['approved_by'], ['admins.id'], name=op.f('fk_replies_approved_by_admins')),
        sa.ForeignKeyConstraint(['complaint_id'], ['complaints.id'], name=op.f('fk_replies_complaint_id_complaints'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_replies')),
        sa.UniqueConstraint('complaint_id', name=op.f('uq_replies_complaint_id'))
    )

    # 8. Tabel overrides & audit_logs
    op.create_table(
        'overrides',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('complaint_id', sa.Integer(), nullable=False),
        sa.Column('admin_id', sa.Integer(), nullable=True),
        sa.Column('field', sa.String(length=50), nullable=False),
        sa.Column('old_value', sa.Text(), nullable=True),
        sa.Column('new_value', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['admin_id'], ['admins.id'], name=op.f('fk_overrides_admin_id_admins')),
        sa.ForeignKeyConstraint(['complaint_id'], ['complaints.id'], name=op.f('fk_overrides_complaint_id_complaints'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_overrides'))
    )
    op.create_index(op.f('ix_overrides_complaint_id'), 'overrides', ['complaint_id'], unique=False)

    op.create_table(
        'audit_logs',
        sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column('admin_id', sa.Integer(), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('payload', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['admin_id'], ['admins.id'], name=op.f('fk_audit_logs_admin_id_admins')),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_audit_logs'))
    )


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_index(op.f('ix_overrides_complaint_id'), table_name='overrides')
    op.drop_table('overrides')
    op.drop_table('replies')
    op.drop_table('cluster_members')
    op.drop_table('clusters')
    op.drop_table('embeddings')
    op.drop_index(op.f('ix_issues_analysis_id'), table_name='issues')
    op.drop_table('issues')
    op.drop_index(op.f('ix_analyses_complaint_id'), table_name='analyses')
    op.drop_table('analyses')
    op.drop_index(op.f('ix_complaints_sensitive'), table_name='complaints')
    op.drop_index(op.f('ix_complaints_needs_human_review'), table_name='complaints')
    op.drop_index(op.f('ix_complaints_created_at'), table_name='complaints')
    op.drop_index(op.f('ix_complaints_priority'), table_name='complaints')
    op.drop_index(op.f('ix_complaints_status'), table_name='complaints')
    op.drop_index(op.f('ix_complaints_ticket_code'), table_name='complaints')
    op.drop_table('complaints')
    op.drop_index(op.f('ix_admins_email'), table_name='admins')
    op.drop_table('admins')
