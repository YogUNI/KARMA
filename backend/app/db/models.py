from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import (
    String,
    Text,
    Boolean,
    DateTime,
    Float,
    Integer,
    ForeignKey,
    CheckConstraint,
    Identity,
    ARRAY,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ==============================================================
# 1. TABEL ADMINS (Petugas Biro & Verifikator Kampus UMB)
# ==============================================================
class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False, default="Admin Kampus")
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="admin")
    biro: Mapped[str] = mapped_column(String(20), nullable=False, default="ALL")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # Relasi
    overrides: Mapped[List["Override"]] = relationship("Override", back_populates="admin")
    audit_logs: Mapped[List["AuditLog"]] = relationship("AuditLog", back_populates="admin")
    approved_replies: Mapped[List["Reply"]] = relationship("Reply", back_populates="approver")


# ==============================================================
# 2. TABEL COMPLAINTS (Aspirasi Mahasiswa - Teks Tersamar Saja)
# ==============================================================
class Complaint(Base):
    __tablename__ = "complaints"
    __table_args__ = (
        CheckConstraint("status IN ('baru', 'ditinjau', 'sedang_diproses', 'diproses', 'selesai', 'ditolak')", name="chk_complaints_status"),
        CheckConstraint("priority IS NULL OR priority IN ('Rendah', 'Sedang', 'Tinggi')", name="chk_complaints_priority"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    ticket_code: Mapped[str] = mapped_column(String(8), unique=True, nullable=False, index=True)
    text_masked: Mapped[str] = mapped_column(Text, nullable=False)
    is_anonymous: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    contact_encrypted: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="baru", nullable=False, index=True)
    needs_human_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    priority: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, index=True)
    # Tenggat SLA (E-19): waktu masuk + durasi sesuai prioritas. Disimpan agar
    # tidak bergantung pada jam mesin penampil.
    sla_due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    sensitive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    # Relasi Turunan (CASCADE saat keluhan dihapus)
    analyses: Mapped[List["Analysis"]] = relationship("Analysis", back_populates="complaint", cascade="all, delete-orphan")
    embedding: Mapped[Optional["Embedding"]] = relationship("Embedding", back_populates="complaint", uselist=False, cascade="all, delete-orphan")
    reply: Mapped[Optional["Reply"]] = relationship("Reply", back_populates="complaint", uselist=False, cascade="all, delete-orphan")
    overrides: Mapped[List["Override"]] = relationship("Override", back_populates="complaint", cascade="all, delete-orphan")
    cluster_memberships: Mapped[List["ClusterMember"]] = relationship("ClusterMember", back_populates="complaint", cascade="all, delete-orphan")


# ==============================================================
# 3. TABEL ANALYSES (Hasil Pemrosesan LLM & NLP Pipeline)
# ==============================================================
class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    complaint_id: Mapped[int] = mapped_column(ForeignKey("complaints.id", ondelete="CASCADE"), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(20), nullable=False)  # gemini / openai / deepseek
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(20), nullable=False, default="v1")
    result_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    valid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    emotion: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    sarcasm: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tokens_in: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tokens_out: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cost_estimate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # Relasi
    complaint: Mapped["Complaint"] = relationship("Complaint", back_populates="analyses")
    issues: Mapped[List["Issue"]] = relationship("Issue", back_populates="analysis", cascade="all, delete-orphan")


# ==============================================================
# 4. TABEL ISSUES (Pemisahan Multi-Isu per Biro & Kutipan Bukti)
# ==============================================================
class Issue(Base):
    __tablename__ = "issues"
    __table_args__ = (
        CheckConstraint("category IN ('AKD', 'FAS', 'DSN', 'ADM', 'KEU', 'KMH', 'KSJ', 'LLN', 'LNN')", name="chk_issues_category"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(3), nullable=False)
    # Biro penanggung jawab SPESIFIK isu ini (E-11). Satu keluhan bisa punya
    # beberapa isu dengan biro berbeda (multi-intent), sehingga disposisi tidak
    # lagi hanya bergantung pada satu `target_biro` di level analisis.
    target_biro: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, index=True)
    detail: Mapped[str] = mapped_column(Text, nullable=False)
    entities_json: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    evidence_span: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_ok: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relasi
    analysis: Mapped["Analysis"] = relationship("Analysis", back_populates="issues")


# ==============================================================
# 5. TABEL EMBEDDINGS (Vektor Semantik untuk Deteksi Duplikat)
# ==============================================================
class Embedding(Base):
    __tablename__ = "embeddings"

    complaint_id: Mapped[int] = mapped_column(ForeignKey("complaints.id", ondelete="CASCADE"), primary_key=True)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    dim: Mapped[int] = mapped_column(Integer, nullable=False)
    vector: Mapped[List[float]] = mapped_column(ARRAY(Float), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # Relasi
    complaint: Mapped["Complaint"] = relationship("Complaint", back_populates="embedding")


# ==============================================================
# 6. TABEL CLUSTERS & CLUSTER_MEMBERS
# ==============================================================
class Cluster(Base):
    __tablename__ = "clusters"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    label: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # Relasi
    members: Mapped[List["ClusterMember"]] = relationship("ClusterMember", back_populates="cluster", cascade="all, delete-orphan")


class ClusterMember(Base):
    __tablename__ = "cluster_members"

    cluster_id: Mapped[int] = mapped_column(ForeignKey("clusters.id", ondelete="CASCADE"), primary_key=True)
    complaint_id: Mapped[int] = mapped_column(ForeignKey("complaints.id", ondelete="CASCADE"), primary_key=True)
    similarity: Mapped[float] = mapped_column(Float, nullable=False)

    # Relasi
    cluster: Mapped["Cluster"] = relationship("Cluster", back_populates="members")
    complaint: Mapped["Complaint"] = relationship("Complaint", back_populates="cluster_memberships")


# ==============================================================
# 7. TABEL REPLIES (Tanggapan Resmi Biro Kampus)
# ==============================================================
class Reply(Base):
    __tablename__ = "replies"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    complaint_id: Mapped[int] = mapped_column(ForeignKey("complaints.id", ondelete="CASCADE"), unique=True, nullable=False)
    draft_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    final_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    approved_by: Mapped[Optional[int]] = mapped_column(ForeignKey("admins.id"), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relasi
    complaint: Mapped["Complaint"] = relationship("Complaint", back_populates="reply")
    approver: Mapped[Optional["Admin"]] = relationship("Admin", back_populates="approved_replies")


# ==============================================================
# 8. TABEL OVERRIDES & AUDIT_LOGS (Koreksi Admin & Jejak Rekam)
# ==============================================================
class Override(Base):
    __tablename__ = "overrides"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    complaint_id: Mapped[int] = mapped_column(ForeignKey("complaints.id", ondelete="CASCADE"), nullable=False, index=True)
    admin_id: Mapped[Optional[int]] = mapped_column(ForeignKey("admins.id"), nullable=True)
    field: Mapped[str] = mapped_column(String(50), nullable=False)
    old_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    new_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # E-21: alasan wajib untuk setiap override (sebelumnya kolom ini tidak ada,
    # sehingga PATCH prioritas gagal 500 — temuan audit 2026-11-30).
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # Relasi
    complaint: Mapped["Complaint"] = relationship("Complaint", back_populates="overrides")
    admin: Mapped[Optional["Admin"]] = relationship("Admin", back_populates="overrides")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    admin_id: Mapped[Optional[int]] = mapped_column(ForeignKey("admins.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    payload: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # Relasi
    admin: Mapped[Optional["Admin"]] = relationship("Admin", back_populates="audit_logs")


class NotificationOutbox(Base):
    """Outbox notifikasi tiket (E-20).

    Ditulis di transaksi yang sama dengan pembuatan tiket, lalu dikirim worker.
    Kolom `payload` SENGAJA hanya memuat metadata (kode tiket, biro, kategori,
    prioritas, tenggat) — TIDAK PERNAH teks keluhan (AGENTS.md aturan 4).
    """

    __tablename__ = "notification_outbox"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    complaint_id: Mapped[Optional[int]] = mapped_column(ForeignKey("complaints.id"), nullable=True)
    ticket_code: Mapped[str] = mapped_column(String(50), nullable=False)
    penerima: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    kanal: Mapped[str] = mapped_column(String(20), nullable=False, default="log")
    payload: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    percobaan: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
