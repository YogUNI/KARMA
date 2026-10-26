import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.db.models import Complaint
from app.schemas.complaint import (
    ComplaintCreateRequest,
    ComplaintCreateResponse,
    ComplaintStatusResponse,
)
from app.services.complaint_service import create_and_process_complaint

from app.core.rate_limiter import rate_limit_complaints, rate_limit_status

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/complaints", tags=["Complaints"])


@router.post(
    "",
    response_model=ComplaintCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_complaints)],
    summary="Kirim aspirasi / keluhan mahasiswa baru",
    description="Menerima teks keluhan mentah, melakukan penyamaran identitas PII, menjalankan triase AI, dan mengembalikan tiket unik 8 karakter.",
)
async def submit_complaint(
    payload: ComplaintCreateRequest,
    db: Session = Depends(get_db),
):
    try:
        complaint = await create_and_process_complaint(payload, db)
        return ComplaintCreateResponse(ticket_code=complaint.ticket_code)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Error saat submit keluhan: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Gagal memproses aspirasi mahasiswa. Silakan coba beberapa saat lagi.",
        )


@router.get(
    "/{ticket_code}/status",
    response_model=ComplaintStatusResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_status)],
    summary="Cek status tiket keluhan mahasiswa",
    description="Mengembalikan status penanganan keluhan dan draf balasan resmi (hanya yang telah disetujui admin).",
)
def get_complaint_status(
    ticket_code: str,
    db: Session = Depends(get_db),
):
    clean_code = ticket_code.strip().upper()

    stmt = (
        select(Complaint)
        .options(
            selectinload(Complaint.reply),
            selectinload(Complaint.analyses),
        )
        .where(Complaint.ticket_code == clean_code)
    )
    complaint = db.execute(stmt).scalar_one_or_none()

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tiket aspirasi dengan kode '{clean_code}' tidak ditemukan.",
        )

    # Hanya tampilkan teks balasan jika sudah disetujui (final_text) dan disetujui admin
    reply_text: Optional[str] = None
    approved_at: Optional[datetime] = None
    if complaint.reply and complaint.reply.approved_at and complaint.reply.final_text:
        reply_text = complaint.reply.final_text
        approved_at = complaint.reply.approved_at

    # Ambil inti masalah dan biro terkait dari analisis terakhir
    core_subj: Optional[str] = None
    target_biro: Optional[str] = getattr(complaint, "assigned_biro", None)
    if complaint.analyses:
        latest = complaint.analyses[-1]
        core_subj = latest.summary
        if not target_biro and latest.result_json and isinstance(latest.result_json, dict):
            target_biro = latest.result_json.get("target_biro")

    return ComplaintStatusResponse(
        ticket_code=complaint.ticket_code,
        status=complaint.status,
        created_at=complaint.created_at,
        reply=reply_text,
        assigned_biro=target_biro,
        core_subject=core_subj,
        approved_at=approved_at,
    )
