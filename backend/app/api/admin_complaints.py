import logging
from typing import Optional, List
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select, func, desc, asc, case
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.services.sla import compute_sla_due, sla_status
from app.services.access_control import (
    BIRO_TO_CATEGORY,
    assert_can_access,
    complaint_scope_condition,
)
from app.db.models import Admin, Complaint, Analysis, Issue, Override, AuditLog, Reply
from app.api.deps import get_current_admin
from app.schemas.admin import (
    ComplaintListItem,
    ComplaintListResponse,
    ComplaintDetailResponse,
    AnalysisDetailResponse,
    IssueDetailItem,
    ComplaintUpdateRequest,
    BulkUpdateRequest,
    BulkUpdateResponse,
    ReplyDraftResponse,
    RAGReplyResponse,
    ReplyApprovalRequest,
    ReplyApprovalResponse,
)

logger = logging.getLogger(__name__)

def _unique_biros(primary: Optional[str], issues: List[object]) -> List[str]:
    """Daftar unit tujuan unik: unit utama lebih dulu, lalu unit isu lain (E-11).

    Dipakai agar UI dapat menampilkan bahwa satu tiket juga masuk ke unit lain
    pada keluhan multi-intent (mis. "AC mati + wifi lemot" -> BSP dan BTI).
    """
    out: List[str] = []
    for biro in [primary] + [getattr(issue, "target_biro", None) for issue in issues]:
        if biro and biro not in out:
            out.append(biro)
    return out


router = APIRouter(prefix="/admin/complaints", tags=["Admin Complaints"])

# Pemetaan Biro Resmi UMB ke Kode Kategori Isu AI
# BIRO_TO_CATEGORY diimpor dari services.access_control (satu sumber aturan)


def check_biro_access(
    current_admin: Admin,
    complaint: Complaint,
    require_write: bool = False,
) -> None:
    """
    Memvalidasi hak akses RBAC multi-tenant petugas biro UMB:
    1. Super Admin (role == 'super_admin' atau biro == 'ALL'): Memiliki akses penuh (read & write) ke seluruh 11 biro.
    2. Kasus Sensitif (sensitive == True atau kategori KSJ):
       HANYA boleh diakses oleh Satgas PPKS (biro == 'PPKS') atau Super Admin Kampus.
       Petugas biro lain ditolak dengan HTTP 403 Forbidden.
    3. Multi-Tenant Biro Non-Sensitif:
       Jika current_admin adalah petugas biro (misal: BSP, BAP, BTI, dll):
       - Jika berkas memiliki analisis terdaftar, target_biro atau kategori isu HARUS
         sesuai dengan kewenangan biro petugas (atau jika salah satu isu dinaungi oleh bironya).
       - Jika berkas telah dialokasikan ke biro lain secara definitif, tolak dengan HTTP 403 Forbidden.
    """
    # 1. Super Admin selalu memiliki akses penuh ke seluruh biro
    if getattr(current_admin, "role", None) == "super_admin" or getattr(current_admin, "biro", None) == "ALL":
        return

    # 2. Proteksi Privasi Kasus Sensitif PPKS (Aturan Wajib #5 & docs/10)
    if complaint.sensitive:
        if getattr(current_admin, "biro", None) != "PPKS":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Akses ditolak: Berkas ini berkategori sensitif (PPKS) dan hanya dapat diakses oleh Satgas PPKS atau Super Admin Kampus.",
            )
        return

    admin_biro = getattr(current_admin, "biro", None)
    if not admin_biro:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Akun Anda tidak memiliki unit biro yang sah.",
        )

    # 3. Ekstraksi biro dan kategori yang terafiliasi dengan keluhan
    complaint_biros = set()
    complaint_cats = set()
    if complaint.analyses:
        latest = complaint.analyses[-1]
        if latest.result_json and isinstance(latest.result_json, dict):
            tb = latest.result_json.get("target_biro")
            if tb:
                complaint_biros.add(tb)
        for issue in latest.issues:
            complaint_cats.add(issue.category)

    # Jika keluhan memiliki metadata disposisi (sudah dianalisis):
    if complaint_biros or complaint_cats:
        allowed_cats = set(BIRO_TO_CATEGORY.get(admin_biro, []))
        # Sah jika biro petugas cocok dengan target_biro ATAU memiliki irisan kategori izin
        is_matched = (admin_biro in complaint_biros) or bool(allowed_cats.intersection(complaint_cats))
        if not is_matched:
            action_desc = "memproses, menyunting, atau membalas" if require_write else "mengakses"
            dest_biro = ", ".join(sorted(complaint_biros)) if complaint_biros else "unit lain"
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Akses ditolak: Anda terdaftar sebagai petugas unit {admin_biro} dan tidak berwenang {action_desc} berkas pengaduan yang dialokasikan untuk {dest_biro}.",
            )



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
    biro: Optional[str] = Query(None, description="Filter biro spesifik: BSP, BAP, BPM, BTI, BAK, BIMA, PPKS"),
    sort: str = Query("created_desc", description="priority_desc | created_desc | created_asc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = select(Complaint).options(
        selectinload(Complaint.analyses).selectinload(Analysis.issues),
    )

    # 1. Multi-Tenant Biro Isolation & Filtering:
    # Jika petugas biro, wajib dibatasi ke bironya.
    # Jika super admin, dapat memfilter per biro jika query param diberikan (dan != 'ALL').
    target_biro = None
    if current_admin.role != "super_admin" and current_admin.biro in BIRO_TO_CATEGORY:
        target_biro = current_admin.biro
    elif current_admin.role == "super_admin" and biro and biro != "ALL" and biro in BIRO_TO_CATEGORY:
        target_biro = biro

    if target_biro:
        # Satu definisi isolasi untuk daftar, detail, statistik, klaster (E-12).
        query = query.filter(
            complaint_scope_condition(target_biro, BIRO_TO_CATEGORY[target_biro])
        )

    # 2. Filter Kategori Query Param (jika diberikan)
    if category:
        cat_clean = category.strip().upper()
        query = query.filter(
            Complaint.analyses.any(
                Analysis.issues.any(Issue.category == cat_clean)
            )
        )

    # 3. Filter Status, Prioritas, Sensitif, Review
    if status:
        query = query.filter(Complaint.status == status)
    if priority:
        query = query.filter(Complaint.priority == priority)
    if sensitive is not None:
        query = query.filter(Complaint.sensitive == sensitive)
    if needs_review is not None:
        query = query.filter(Complaint.needs_human_review == needs_review)

    # Proteksi Kasus Sensitif pada List (Aturan Wajib #5):
    # Petugas non-PPKS dan non-Super Admin dilarang melihat berkas sensitif pada inbox keluhan
    if current_admin.role != "super_admin" and current_admin.biro != "PPKS":
        query = query.filter(Complaint.sensitive.is_(False))

    # 4. Pencarian Teks Tersamar (ILIKE)
    if q:
        query = query.filter(Complaint.text_masked.ilike(f"%{q.strip()}%"))

    # Hitung total items
    count_stmt = select(func.count()).select_from(query.order_by(None).subquery())
    total = db.execute(count_stmt).scalar() or 0

    # 5. Sorting
    if sort == "created_asc":
        query = query.order_by(asc(Complaint.created_at))
    elif sort == "priority_desc":
        # Urutan prioritas: Tinggi > Sedang > Rendah
        priority_case = case(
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
    query = query.offset(offset).limit(page_size)
    complaints = db.execute(query).scalars().all()

    # Format hasil item response
    items: List[ComplaintListItem] = []
    for c in complaints:
        cats: List[str] = []
        summary_text: Optional[str] = None
        target_biro_val: Optional[str] = None
        core_subject_val: Optional[str] = None
        if c.analyses:
            latest_analysis = c.analyses[-1]
            summary_text = latest_analysis.summary
            if latest_analysis.result_json and isinstance(latest_analysis.result_json, dict):
                target_biro_val = latest_analysis.result_json.get("target_biro")
                core_subject_val = latest_analysis.result_json.get("core_subject")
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
                target_biro=target_biro_val,
                core_subject=core_subject_val,
                summary=summary_text,
                created_at=c.created_at,
                sla_due_at=c.sla_due_at,
                sla_status=sla_status(c.sla_due_at),
                similar_count=0,
            )
        )

    return ComplaintListResponse(
        items=items,
        page=page,
        page_size=page_size,
        total=total,
    )


def _build_detail_response(complaint: Complaint, db: Session) -> ComplaintDetailResponse:
    """Bangun payload detail TANPA memeriksa wewenang.

    Dipakai endpoint detail (setelah guard) dan PATCH (agar perubahan yang berhasil
    tetap dikembalikan walau tiket berubah menjadi sensitif dan aktor kehilangan hak baca).
    """
    # Format analisis detail
    analysis_resp: Optional[AnalysisDetailResponse] = None
    if complaint.analyses:
        latest = complaint.analyses[-1]
        raw_target_biro = None
        raw_core_subject = None
        if latest.result_json and isinstance(latest.result_json, dict):
            raw_target_biro = latest.result_json.get("target_biro")
            raw_core_subject = latest.result_json.get("core_subject")

        issue_items = []
        for idx, iss in enumerate(latest.issues):
            iss_target_biro = iss.target_biro  # E-11: kolom DB jadi sumber utama
            iss_core_subject = None
            if (
                latest.result_json
                and isinstance(latest.result_json, dict)
                and "issues" in latest.result_json
                and isinstance(latest.result_json["issues"], list)
                and idx < len(latest.result_json["issues"])
            ):
                if not iss_target_biro:
                    iss_target_biro = latest.result_json["issues"][idx].get("target_biro")
                iss_core_subject = latest.result_json["issues"][idx].get("core_subject")

            issue_items.append(
                IssueDetailItem(
                    id=iss.id,
                    category=iss.category,
                    target_biro=iss_target_biro,
                    core_subject=iss_core_subject,
                    detail=iss.detail,
                    entities=iss.entities_json,
                    evidence_span=iss.evidence_span,
                    evidence_ok=iss.evidence_ok,
                )
            )

        analysis_resp = AnalysisDetailResponse(
            provider=latest.provider,
            model_name=latest.model_name,
            prompt_version=latest.prompt_version,
            target_biro=raw_target_biro,
            core_subject=raw_core_subject,
            confidence=latest.confidence,
            emotion=latest.emotion,
            sarcasm=latest.sarcasm,
            priority_reason=latest.priority_reason,
            summary=latest.summary,
            issues=issue_items,
            missing_info=[],
            review_reasons=list((latest.result_json or {}).get("review_reasons") or []),
            target_biros=_unique_biros(raw_target_biro, issue_items),
        )

    reply_data = None
    if complaint.reply:
        reply_data = {
            "draft_text": complaint.reply.draft_text,
            "final_text": complaint.reply.final_text,
            "approved_at": complaint.reply.approved_at,
        }

    overrides_data = [
        {
            "id": ov.id,
            "field": ov.field,
            "old_value": ov.old_value,
            "new_value": ov.new_value,
            "reason": ov.reason if hasattr(ov, "reason") else None,
            "created_at": ov.created_at,
        }
        for ov in complaint.overrides
    ]

    # Ambil keluhan mirip (Step 13 - Deteksi Duplikat)
    similar_list = []
    try:
        from app.services.duplicates import get_or_create_complaint_embedding, find_similar_complaints
        emb = get_or_create_complaint_embedding(complaint.id, complaint.text_masked, db)
        similar_list = find_similar_complaints(complaint.id, emb.vector, db, limit=5)
    except Exception as exc:
        logger.warning(f"Gagal mengambil similar complaints untuk ID {complaint.id}: {exc}")

    # Dekripsi kontak opsional jika mahasiswa tidak memilih anonim (T-67)
    decrypted_contact = None
    if not complaint.is_anonymous and complaint.contact_encrypted:
        from app.core.encryption import decrypt_contact
        decrypted_contact = decrypt_contact(complaint.contact_encrypted)

    return ComplaintDetailResponse(
        id=complaint.id,
        ticket_code=complaint.ticket_code,
        text_masked=complaint.text_masked,
        status=complaint.status,
        priority=complaint.priority,
        sensitive=complaint.sensitive,
        needs_human_review=complaint.needs_human_review,
        is_anonymous=complaint.is_anonymous,
        contact=decrypted_contact,
        created_at=complaint.created_at,
        sla_due_at=complaint.sla_due_at,
        sla_status=sla_status(complaint.sla_due_at),
        analysis=analysis_resp,
        reply=reply_data,
        overrides=overrides_data,
        similar_complaints=similar_list,
        similar=similar_list,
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

    # E-12: isolasi antar-biro — tiket hanya boleh dibuka unit yang berwenang.
    assert_can_access(current_admin, complaint)

    # Validasi Otorisasi Multi-Tenant RBAC & Proteksi Kasus Sensitif (docs/10 & Step 1)
    check_biro_access(current_admin, complaint, require_write=False)

    return _build_detail_response(complaint, db)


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

    # E-12: isolasi antar-biro — tiket hanya boleh dibuka unit yang berwenang.
    assert_can_access(current_admin, complaint)

    # Validasi Otorisasi Multi-Tenant RBAC & Proteksi Kasus Sensitif (docs/10 & Step 1)
    check_biro_access(current_admin, complaint, require_write=True)

    # E-21: setiap perubahan kebijakan wajib beralasan dan terekam siapa/kapan.
    changes = []
    if payload.status and payload.status != complaint.status:
        changes.append(("status", complaint.status or "None", payload.status))
    if payload.priority and payload.priority != complaint.priority:
        changes.append(("priority", complaint.priority or "None", payload.priority))
    if payload.sensitive is not None and bool(payload.sensitive) != bool(complaint.sensitive):
        changes.append(("sensitive", str(bool(complaint.sensitive)).lower(), str(bool(payload.sensitive)).lower()))

    reason = (payload.reason or "").strip()
    if changes and len(reason) < 5:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "Alasan perubahan wajib diisi minimal 5 karakter untuk field: "
                + ", ".join(c[0] for c in changes)
            ),
        )

    # Sensitivitas hanya boleh diturunkan (true -> false) oleh super_admin.
    if (
        payload.sensitive is False
        and complaint.sensitive is True
        and current_admin.role != "super_admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Menurunkan status sensitif hanya boleh dilakukan super_admin. "
                "Hubungi super admin bila tiket ini memang bukan kasus sensitif."
            ),
        )

    for field, old_value, new_value in changes:
        db.add(
            Override(
                complaint_id=complaint.id,
                admin_id=current_admin.id,
                field=field,
                old_value=old_value,
                new_value=new_value,
                reason=reason,
            )
        )

    if payload.status and payload.status != complaint.status:
        complaint.status = payload.status
        db.add(
            AuditLog(
                admin_id=current_admin.id,
                action="UPDATE_STATUS",
                payload={
                    "complaint_id": complaint.id,
                    "status": payload.status,
                    "reason": reason,
                },
            )
        )

    if payload.priority and payload.priority != complaint.priority:
        complaint.priority = payload.priority
        # E-19: tenggat mengikuti prioritas baru, dihitung dari waktu masuk tiket
        # (bukan dari sekarang) supaya SLA mengukur umur tiket secara jujur.
        complaint.sla_due_at = compute_sla_due(complaint.created_at, complaint.priority)

    if payload.sensitive is not None and bool(payload.sensitive) != bool(complaint.sensitive):
        complaint.sensitive = bool(payload.sensitive)
        db.add(
            AuditLog(
                admin_id=current_admin.id,
                action="UPDATE_SENSITIVE",
                payload={
                    "complaint_id": complaint.id,
                    "sensitive": bool(payload.sensitive),
                    "reason": reason,
                },
            )
        )

    db.commit()
    db.refresh(complaint)
    return _build_detail_response(complaint, db)


@router.post(
    "/{id}/reply-draft",
    response_model=ReplyDraftResponse,
    summary="Generate Draf Balasan LLM untuk Keluhan",
    description="Menghasilkan draf rekomendasi balasan resmi menggunakan model LLM dengan validasi anti over-promise dan proteksi kasus sensitif.",
)
async def generate_complaint_reply_draft(
    id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Complaint)
        .options(
            selectinload(Complaint.analyses).selectinload(Analysis.issues),
            selectinload(Complaint.reply),
        )
        .where(Complaint.id == id)
    )
    complaint = db.execute(stmt).scalar_one_or_none()

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Keluhan dengan ID {id} tidak ditemukan.",
        )

    # E-12: isolasi antar-biro — tiket hanya boleh dibuka unit yang berwenang.
    assert_can_access(current_admin, complaint)

    # Aturan Wajib #5: Kasus Sensitif DILARANG dibuatkan balasan otomatis
    if complaint.sensitive:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "SENSITIVE_NO_AUTOREPLY",
                "message": "Keluhan berkategori sensitif (KSJ) tidak boleh dibuatkan balasan otomatis. Harus ditangani manual secara etis oleh Satgas PPKS.",
            },
        )

    # Validasi Otorisasi Multi-Tenant RBAC (docs/10 & Step 1)
    check_biro_access(current_admin, complaint, require_write=True)

    # Ekstraksi konteks analisis terkini
    summary = ""
    issues_detail = []
    target_biro = "ALL"
    if complaint.analyses:
        latest = complaint.analyses[-1]
        summary = latest.summary or ""
        issues_detail = [f"{iss.category}: {iss.detail}" for iss in latest.issues]
        if latest.result_json and isinstance(latest.result_json, dict):
            target_biro = latest.result_json.get("target_biro") or "ALL"

    from app.services.reply import generate_rag_reply_draft

    draft_text, error, retrieved_sop = await generate_rag_reply_draft(
        complaint_text=complaint.text_masked,
        target_biro=target_biro,
        summary=summary or complaint.text_masked[:200],
        issues_detail=issues_detail,
        is_sensitive=complaint.sensitive,
    )

    if error or not draft_text:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error or "Gagal membuat draf balasan resmi.",
        )

    # Simpan atau update ke tabel replies
    if not complaint.reply:
        reply_obj = Reply(
            complaint_id=complaint.id,
            draft_text=draft_text,
        )
        db.add(reply_obj)
    else:
        complaint.reply.draft_text = draft_text

    db.commit()

    return ReplyDraftResponse(
        complaint_id=complaint.id,
        draft_text=draft_text,
        is_sensitive=False,
        retrieved_sop=retrieved_sop,
    )


@router.post(
    "/{id}/generate-rag-reply",
    response_model=RAGReplyResponse,
    summary="Generate Draf Balasan Resmi Berbasis RAG SOP Kampus",
    description="Menghasilkan draf rekomendasi balasan resmi yang diperkuat kutipan pasal/SOP resmi unit UMB terkait.",
)
async def generate_rag_reply_endpoint(
    id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Complaint)
        .options(
            selectinload(Complaint.analyses).selectinload(Analysis.issues),
            selectinload(Complaint.reply),
        )
        .where(Complaint.id == id)
    )
    complaint = db.execute(stmt).scalar_one_or_none()

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Keluhan dengan ID {id} tidak ditemukan.",
        )

    # E-12: isolasi antar-biro — tiket hanya boleh dibuka unit yang berwenang.
    assert_can_access(current_admin, complaint)

    # Aturan Wajib #5: Kasus Sensitif DILARANG dibuatkan balasan otomatis
    if complaint.sensitive:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "SENSITIVE_NO_AUTOREPLY",
                "message": "Keluhan berkategori sensitif (KSJ) tidak boleh dibuatkan balasan otomatis. Harus ditangani manual secara etis oleh Satgas PPKS.",
            },
        )

    # Validasi Otorisasi Multi-Tenant RBAC (docs/10 & Step 1)
    check_biro_access(current_admin, complaint, require_write=True)

    # Ekstraksi konteks analisis terkini
    summary = ""
    issues_detail = []
    target_biro = current_admin.biro if current_admin.biro not in ("ALL", "BKP") else "ALL"
    if complaint.analyses:
        latest = complaint.analyses[-1]
        summary = latest.summary or ""
        issues_detail = [f"{iss.category}: {iss.detail}" for iss in latest.issues]
        if latest.result_json and isinstance(latest.result_json, dict) and target_biro == "ALL":
            target_biro = latest.result_json.get("target_biro") or "ALL"

    from app.services.reply import generate_rag_reply_draft

    draft_text, error, retrieved_sop = await generate_rag_reply_draft(
        complaint_text=complaint.text_masked,
        target_biro=target_biro,
        summary=summary or complaint.text_masked[:200],
        issues_detail=issues_detail,
        is_sensitive=complaint.sensitive,
    )

    if error or not draft_text:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error or "Gagal membuat draf balasan RAG.",
        )

    # Simpan atau update ke tabel replies
    if not complaint.reply:
        reply_obj = Reply(
            complaint_id=complaint.id,
            draft_text=draft_text,
        )
        db.add(reply_obj)
    else:
        complaint.reply.draft_text = draft_text

    db.commit()

    return RAGReplyResponse(
        complaint_id=complaint.id,
        draft_text=draft_text,
        target_biro=target_biro,
        is_sensitive=False,
        retrieved_sop=retrieved_sop,
    )



@router.post(
    "/{id}/reply",
    response_model=ReplyApprovalResponse,
    summary="Approve dan Kirim Balasan Resmi Admin",
    description="Admin biro menyetujui teks tanggapan final untuk mahasiswa, merubah status keluhan menjadi 'selesai', dan mencatat audit log.",
)
def approve_and_send_reply(
    id: int,
    payload: ReplyApprovalRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Complaint)
        .options(
            selectinload(Complaint.reply),
        )
        .where(Complaint.id == id)
    )
    complaint = db.execute(stmt).scalar_one_or_none()

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Keluhan dengan ID {id} tidak ditemukan.",
        )

    # E-12: isolasi antar-biro — tiket hanya boleh dibuka unit yang berwenang.
    assert_can_access(current_admin, complaint)

    # Validasi Otorisasi Multi-Tenant RBAC & Proteksi Kasus Sensitif (docs/10 & Step 1)
    check_biro_access(current_admin, complaint, require_write=True)

    from app.db.models import utc_now

    now = utc_now()

    # Simpan atau update tabel replies
    if not complaint.reply:
        reply_obj = Reply(
            complaint_id=complaint.id,
            final_text=payload.final_text,
            approved_by=current_admin.id,
            approved_at=now,
        )
        db.add(reply_obj)
    else:
        complaint.reply.final_text = payload.final_text
        complaint.reply.approved_by = current_admin.id
        complaint.reply.approved_at = now

    # Ubah status keluhan menjadi 'selesai'
    complaint.status = "selesai"

    # Catat audit log persetujuan balasan
    audit = AuditLog(
        admin_id=current_admin.id,
        action="APPROVE_REPLY",
        payload={
            "complaint_id": complaint.id,
            "admin_email": current_admin.email,
            # E-21: perubahan status juga tercatat di sini agar jejaknya konsisten
            "status": "selesai",
            "reason": "Persetujuan balasan resmi oleh pejabat biro",
            "final_text_preview": payload.final_text[:100],
        },
    )
    db.add(audit)

    db.commit()

    return ReplyApprovalResponse(
        complaint_id=complaint.id,
        status="selesai",
        approved_by=current_admin.id,
        approved_at=now,
        final_text=payload.final_text,
    )


# ==============================================================================
# ALAT KERJA BIRO (E-22): ekspor CSV & aksi massal
# ==============================================================================


@router.get(
    "/export.csv",
    summary="Ekspor tiket ke CSV (teks tersamar saja)",
    description=(
        "Mengekspor tiket sesuai wewenang biro aktor. Hanya `text_masked` yang "
        "disertakan; kontak pengadu tidak pernah diekspor (hanya boolean `ada_kontak`). "
        "Nilai yang berpotensi menjadi formula Excel diberi prefiks agar tidak dieksekusi."
    ),
)
def export_complaints_csv(
    biro: Optional[str] = Query(None, description="Filter biro (super_admin)"),
    status: Optional[str] = Query(None, description="Filter status"),
    limit: int = Query(5000, ge=1, le=20000),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    from app.services.admin_tools import ambil_tiket_untuk_ekspor, buat_csv

    tiket = ambil_tiket_untuk_ekspor(db, current_admin, biro=biro, status=status, limit=limit)
    isi = buat_csv(tiket)
    hari = datetime.now(timezone.utc).strftime("%Y%m%d")
    return Response(
        content=isi,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="karma-tiket-{hari}.csv"',
            "X-Jumlah-Tiket": str(len(tiket)),
        },
    )


@router.post(
    "/bulk",
    response_model=BulkUpdateResponse,
    summary="Aksi massal ubah status/prioritas",
    description=(
        "Mengubah status/prioritas banyak tiket sekaligus. Alasan wajib (audit). "
        "Maksimal 100 tiket. Tiket sensitif di luar wewenang PPKS dilewati."
    ),
)
def bulk_update_complaints(
    payload: BulkUpdateRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    from app.services.admin_tools import aksi_massal

    hasil = aksi_massal(
        db,
        current_admin,
        ids=payload.ids,
        status=payload.status,
        priority=payload.priority,
        reason=payload.reason,
    )
    if hasil["alasan"] not in ("ok",):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=hasil["alasan"])
    return BulkUpdateResponse(**hasil)
