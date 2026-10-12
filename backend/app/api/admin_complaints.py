import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, desc, asc
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.db.models import Admin, Complaint, Analysis, Issue, Override, AuditLog
from app.api.deps import get_current_admin
from app.schemas.admin import (
    ComplaintListItem,
    ComplaintListResponse,
    ComplaintDetailResponse,
    AnalysisDetailResponse,
    IssueDetailItem,
    ComplaintUpdateRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/complaints", tags=["Admin Complaints"])

# Pemetaan Biro Resmi UMB ke Kode Kategori Isu AI
BIRO_TO_CATEGORY = {
    "BAP": ["AKD"],
    "BPM": ["DSN"],
    "BSP": ["FAS"],
    "BTI": ["ADM"],
    "BAK": ["KEU"],
    "BIMA": ["KMH"],
    "PPKS": ["KSJ"],
}


@router.get(
    "",
    response_model=ComplaintListResponse,
    summary="Daftar Inbox Keluhan Admin Biro (Multi-Tenant Terisolasi)",
    description="Mengambil daftar keluhan dengan filtering otomatis berdasarkan biro admin yang login, status, prioritas, dan pencarian.",
)
def list_complaints(
    status: Optional[str] = Query(None, description="baru | ditinjau | diproses | selesai | ditolak"),
    category: Optional[str] = Query(None, description="Filter kategori spesifik AKD, FAS, dll"),
    priority: Optional[str] = Query(None, description="Rendah | Sedang | Tinggi"),
    sensitive: Optional[bool] = Query(None, description="Filter kasus sensitif"),
    needs_review: Optional[bool] = Query(None, description="Filter keluhan butuh tinjauan manusia"),
    q: Optional[str] = Query(None, description="Pencarian kata kunci pada teks keluhan"),
    sort: str = Query("created_desc", description="priority_desc | created_desc | created_asc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = select(Complaint).options(
        selectinload(Complaint.analyses).selectinload(Analysis.issues),
    )

    # 1. Multi-Tenant Biro Isolation:
    # Jika bukan super_admin ('ALL'), batasi hanya keluhan yang memiliki isu terkait biro tersebut
    if current_admin.role != "super_admin" and current_admin.biro in BIRO_TO_CATEGORY:
        allowed_cats = BIRO_TO_CATEGORY[current_admin.biro]
        query = query.join(Complaint.analyses).join(Analysis.issues).filter(Issue.category.in_(allowed_cats))

    # 2. Filter Kategori Query Param (jika diberikan)
    if category:
        cat_clean = category.strip().upper()
        if "issues" not in [t.name for t in query.froms if hasattr(t, "name")]:
            query = query.join(Complaint.analyses).join(Analysis.issues)
        query = query.filter(Issue.category == cat_clean)

    # 3. Filter Status, Prioritas, Sensitif, Review
    if status:
        query = query.filter(Complaint.status == status)
    if priority:
        query = query.filter(Complaint.priority == priority)
    if sensitive is not None:
        query = query.filter(Complaint.sensitive == sensitive)
    if needs_review is not None:
        query = query.filter(Complaint.needs_human_review == needs_review)

    # 4. Pencarian Teks Tersamar (ILIKE)
    if q:
        query = query.filter(Complaint.text_masked.ilike(f"%{q.strip()}%"))

    # Hitung total items
    count_stmt = select(func.count()).select_from(query.distinct().subquery())
    total = db.execute(count_stmt).scalar() or 0

    # 5. Sorting
    if sort == "created_asc":
        query = query.order_by(asc(Complaint.created_at))
    elif sort == "priority_desc":
        # Urutan prioritas: Tinggi > Sedang > Rendah
        priority_case = func.case(
            (Complaint.priority == "Tinggi", 1),
            (Complaint.priority == "Sedang", 2),
            (Complaint.priority == "Rendah", 3),
            else_=4,
        )
        query = query.order_by(priority_case, desc(Complaint.created_at))
    else:  # default created_desc
        query = query.order_by(desc(Complaint.created_at))

    # 6. Paginasi
    offset = (page - 1) * page_size
    query = query.distinct().offset(offset).limit(page_size)
    complaints = db.execute(query).scalars().all()

    # Format hasil item response
    items: List[ComplaintListItem] = []
    for c in complaints:
        cats: List[str] = []
        summary_text: Optional[str] = None
        if c.analyses:
            latest_analysis = c.analyses[-1]
            summary_text = latest_analysis.summary
            for issue in latest_analysis.issues:
                if issue.category not in cats:
                    cats.append(issue.category)

        items.append(
            ComplaintListItem(
                id=c.id,
                ticket_code=c.ticket_code,
                status=c.status,
                priority=c.priority,
                sensitive=c.sensitive,
                needs_human_review=c.needs_human_review,
                categories=cats,
                summary=summary_text,
                created_at=c.created_at,
                similar_count=0,
            )
        )

    return ComplaintListResponse(
        items=items,
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get(
    "/{id}",
    response_model=ComplaintDetailResponse,
    summary="Detail Lengkap Aspirasi Mahasiswa",
    description="Mengembalikan detail lengkap aspirasi termasuk analisis AI, isu-isu teridentifikasi, dan balasan resmi.",
)
def get_complaint_detail(
    id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Complaint)
        .options(
            selectinload(Complaint.analyses).selectinload(Analysis.issues),
            selectinload(Complaint.reply),
            selectinload(Complaint.overrides),
        )
        .where(Complaint.id == id)
    )
    complaint = db.execute(stmt).scalar_one_or_none()

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Keluhan dengan ID {id} tidak ditemukan.",
        )

    # Format analisis detail
    analysis_resp: Optional[AnalysisDetailResponse] = None
    if complaint.analyses:
        latest = complaint.analyses[-1]
        issue_items = [
            IssueDetailItem(
                id=iss.id,
                category=iss.category,
                detail=iss.detail,
                entities=iss.entities_json,
                evidence_span=iss.evidence_span,
                evidence_ok=iss.evidence_ok,
            )
            for iss in latest.issues
        ]

        analysis_resp = AnalysisDetailResponse(
            provider=latest.provider,
            model_name=latest.model_name,
            prompt_version=latest.prompt_version,
            confidence=latest.confidence,
            emotion=latest.emotion,
            sarcasm=latest.sarcasm,
            priority_reason=latest.priority_reason,
            summary=latest.summary,
            issues=issue_items,
            missing_info=[],
        )

    reply_data = None
    if complaint.reply:
        reply_data = {
            "draft_text": complaint.reply.draft_text,
            "final_text": complaint.reply.final_text,
            "approved_at": complaint.reply.approved_at,
        }

    return ComplaintDetailResponse(
        id=complaint.id,
        ticket_code=complaint.ticket_code,
        text_masked=complaint.text_masked,
        status=complaint.status,
        priority=complaint.priority,
        sensitive=complaint.sensitive,
        needs_human_review=complaint.needs_human_review,
        is_anonymous=complaint.is_anonymous,
        created_at=complaint.created_at,
        analysis=analysis_resp,
        reply=reply_data,
        overrides=[],
    )


@router.patch(
    "/{id}",
    response_model=ComplaintDetailResponse,
    summary="Update Status / Disposisi Keluhan",
    description="Memperbarui status, prioritas, atau sensitivitas tiket serta mencatat jejak audit.",
)
def update_complaint(
    id: int,
    payload: ComplaintUpdateRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Complaint)
        .options(
            selectinload(Complaint.analyses).selectinload(Analysis.issues),
            selectinload(Complaint.reply),
            selectinload(Complaint.overrides),
        )
        .where(Complaint.id == id)
    )
    complaint = db.execute(stmt).scalar_one_or_none()

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Keluhan dengan ID {id} tidak ditemukan.",
        )

    # Catat audit log & overrides jika ada perubahan
    if payload.status and payload.status != complaint.status:
        complaint.status = payload.status
        audit = AuditLog(
            admin_id=current_admin.id,
            action="UPDATE_STATUS",
            target_type="complaint",
            target_id=complaint.id,
            details=f"Status diubah menjadi {payload.status}",
        )
        db.add(audit)

    if payload.priority and payload.priority != complaint.priority:
        override = Override(
            complaint_id=complaint.id,
            admin_id=current_admin.id,
            field="priority",
            old_value=complaint.priority or "None",
            new_value=payload.priority,
            reason="Koreksi manual oleh admin biro",
        )
        db.add(override)
        complaint.priority = payload.priority

    if payload.sensitive is not None:
        complaint.sensitive = payload.sensitive

    db.commit()
    db.refresh(complaint)
    return get_complaint_detail(id, current_admin, db)
