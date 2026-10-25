import logging
import secrets
import string
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Analysis, Complaint, Issue, Reply
from app.schemas.analysis import AnalysisResult
from app.schemas.complaint import ComplaintCreateRequest
from app.services.analyzer import analyze_complaint
from app.services.masking import mask_complaint
from app.core.encryption import encrypt_contact

logger = logging.getLogger(__name__)

# Karakter alfanumerik bebas ambigu (tanpa 0, O, 1, I untuk kemudahan baca mahasiswa)
TICKET_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"


def generate_ticket_code(db: Session, length: int = 8) -> str:
    """
    Menghasilkan kode tiket 8-karakter unik alfanumerik.
    Menjamin tidak ada tabrakan (collision) di database.
    """
    for _ in range(10):
        code = "".join(secrets.choice(TICKET_ALPHABET) for _ in range(length))
        existing = db.execute(select(Complaint.id).where(Complaint.ticket_code == code)).scalar_one_or_none()
        if not existing:
            return code
    raise RuntimeError("Gagal menghasilkan tiket unik setelah 10 percobaan")


async def create_and_process_complaint(
    payload: ComplaintCreateRequest,
    db: Session,
    provider_override: Optional[Any] = None,
) -> Complaint:
    """
    Pipeline lengkap pengiriman keluhan mahasiswa (Step 9):
    1. Masking PII (NIM, HP, Email, Dosen, Nama) via masking.py
    2. Pembuatan ticket_code unik (8-char)
    3. Penyimpanan complaint record awal ke PostgreSQL (kontak dienkripsi via T-67)
    4. Analisis AI Triase Otomatis (Gemini / Mock via analyzer.py)
    5. Penyimpanan record Analysis & Issues (multi-isu & evidence)
    6. Sinkronisasi status, priority, sensitive, dan needs_human_review pada complaint
    7. Safe Fallback: Jika pemanggilan LLM gagal, complaint TETAP tersimpan aman dengan needs_human_review=True.
    """
    # 1. Masking PII (Aturan Wajib #4)
    mask_res = mask_complaint(payload.text)
    text_masked = mask_res.text_masked

    # 2. Generate unique ticket
    ticket_code = generate_ticket_code(db)

    # 3. Enkripsi kontak opsional secara simetris (T-67)
    encrypted_contact = None
    if payload.contact:
        encrypted_contact = encrypt_contact(payload.contact)

    # 4. Buat entitas Complaint
    complaint = Complaint(
        ticket_code=ticket_code,
        text_masked=text_masked,
        is_anonymous=payload.is_anonymous,
        contact_encrypted=encrypted_contact,
        status="baru",
        needs_human_review=False,
        priority=None,
        sensitive=False,
    )
    db.add(complaint)
    db.flush()  # Dapatkan complaint.id

    # 4. Analisis AI Triase Otomatis
    analysis_res: Optional[AnalysisResult] = None
    try:
        analysis_res = await analyze_complaint(
            text_masked=text_masked,
            provider=provider_override,
            use_cache=True,
        )
    except Exception as exc:
        logger.error(f"Gagal saat proses analisis LLM untuk tiket {ticket_code}: {exc}")

    # 5. Persistensi Hasil Analisis & Isu
    if analysis_res and analysis_res.valid:
        complaint.priority = analysis_res.priority.value
        complaint.sensitive = analysis_res.sensitive
        complaint.needs_human_review = analysis_res.needs_human_review

        # Simpan record Analysis
        db_analysis = Analysis(
            complaint_id=complaint.id,
            provider=settings.LLM_PROVIDER,
            model_name=settings.LLM_MODEL,
            prompt_version=settings.PROMPT_VERSION,
            result_json=analysis_res.model_dump(),
            valid=True,
            confidence=analysis_res.confidence,
            emotion=analysis_res.emotion.value,
            sarcasm=analysis_res.sarcasm,
            summary=analysis_res.summary,
            priority_reason=analysis_res.priority_reason,
            latency_ms=0,
            error=None,
        )
        db.add(db_analysis)
        db.flush()

        # Simpan record Issues (multi-label)
        for issue_item in analysis_res.issues:
            db_issue = Issue(
                analysis_id=db_analysis.id,
                category=issue_item.category.value,
                detail=issue_item.detail,
                entities_json=issue_item.entities.model_dump(),
                evidence_span=issue_item.evidence_span,
                evidence_ok=issue_item.evidence_ok,
            )
            db.add(db_issue)

    else:
        # Safe Fallback (FR-28 / Aturan Wajib #5):
        # Kegagalan LLM TIDAK membatalkan pengiriman tiket keluhan mahasiswa!
        complaint.needs_human_review = True
        complaint.priority = "Sedang"
        complaint.status = "baru"

        fallback_cat = "LNN"
        if analysis_res and analysis_res.issues:
            fallback_cat = analysis_res.issues[0].category.value

        db_analysis = Analysis(
            complaint_id=complaint.id,
            provider="fallback",
            model_name="fallback-heuristic",
            prompt_version=settings.PROMPT_VERSION,
            result_json={},
            valid=False,
            confidence=0.0,
            emotion="netral",
            sarcasm=False,
            summary=text_masked[:120] if text_masked else "Aspirasi baru",
            priority_reason="Safe fallback: memerlukan verifikasi manual oleh admin.",
            latency_ms=0,
            error="LLM triage failed or timed out; safe fallback engaged.",
        )
        db.add(db_analysis)
        db.flush()

        # Pastikan tetap ada minimal 1 record Issue agar query agregasi dan relasi tidak kosong
        db_issue = Issue(
            analysis_id=db_analysis.id,
            category=fallback_cat,
            detail="Analisis otomatis belum terverifikasi; menunggu verifikasi manual oleh petugas.",
            entities_json={},
            evidence_span=text_masked[:80] if text_masked else "N/A",
            evidence_ok=True,
        )
        db.add(db_issue)

    # 6. Tahap Deteksi Keluhan Mirip & Klaster Semantik (Step 13 - docs/06 §6)
    # Gagal embedding/clustering tidak boleh membatalkan pipeline pengiriman tiket
    try:
        from app.services.duplicates import get_or_create_complaint_embedding, find_similar_complaints, assign_or_create_cluster
        emb = get_or_create_complaint_embedding(complaint.id, text_masked, db)
        similar_items = find_similar_complaints(complaint.id, emb.vector, db)
        if similar_items:
            assign_or_create_cluster(complaint, emb.vector, similar_items, db)
    except Exception as exc:
        logger.warning(f"Gagal saat proses ekstraksi embedding/cluster untuk tiket {ticket_code}: {exc}")

    db.commit()
    db.refresh(complaint)
    return complaint

