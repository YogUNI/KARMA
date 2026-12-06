import logging
import secrets
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Analysis, Complaint, Issue
from app.schemas.analysis import AnalysisResult, BiroEnum, CategoryEnum, PriorityEnum
from app.schemas.complaint import ComplaintCreateRequest
from app.services.analyzer import analyze_complaint
from app.services.sla import compute_sla_due
from app.services.ksj_guard import detect_ksj
from app.services.masking import mask_complaint
from app.services.normalizer import normalisasi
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
        existing = db.execute(
            select(Complaint.id).where(Complaint.ticket_code == code)
        ).scalar_one_or_none()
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

    # 2. Normalisasi Slang & Deteksi Sensitif Awal via Kamus Leksikon Lukman (Step 2)
    norm_res = normalisasi(text_masked)
    text_normalized = norm_res.get("normal") or text_masked
    pre_sensitive = bool(norm_res.get("perlu_review_manusia")) or bool(
        norm_res.get("sensitif", {}).get("hit")
    )
    sensitive_level = norm_res.get("sensitif", {}).get("tingkat")

    # 2b. Guard KSJ deterministik (E-04): laporan kekerasan/pelecehan tidak boleh
    #     bergantung pada keputusan probabilistik LLM atau model lokal.
    ksj = (
        detect_ksj(text_masked)
        if bool(getattr(settings, "KSJ_GUARD_ENABLED", True))
        else None
    )
    if ksj and ksj.hit:
        logger.info(
            f"KSJ guard menandai keluhan sebagai sensitif "
            f"(tier={ksj.tier}, istilah={ksj.matched[:3]}, severity={ksj.severity})"
        )
        pre_sensitive = True

    # 3. Generate unique ticket
    ticket_code = generate_ticket_code(db)

    # 4. Enkripsi kontak opsional secara simetris (T-67)
    encrypted_contact = None
    if payload.contact:
        encrypted_contact = encrypt_contact(payload.contact)

    # 5. Buat entitas Complaint
    initial_priority = None
    if pre_sensitive:
        ksj_severity = ksj.severity if (ksj and ksj.hit) else None
        initial_priority = (
            "Tinggi"
            if ksj_severity in ("tinggi", "sangat tinggi")
            or sensitive_level in ("tinggi", "sangat tinggi")
            else "Sedang"
        )

    complaint = Complaint(
        ticket_code=ticket_code,
        text_masked=text_masked,
        is_anonymous=payload.is_anonymous,
        contact_encrypted=encrypted_contact,
        status="baru",
        needs_human_review=pre_sensitive,
        priority=initial_priority,
        sensitive=pre_sensitive,
        sla_due_at=compute_sla_due(None, initial_priority),
    )
    db.add(complaint)
    db.flush()  # Dapatkan complaint.id

    # 6. Analisis AI Triase Otomatis (menggunakan teks ternormalisasi leksikon)
    analysis_res: Optional[AnalysisResult] = None
    try:
        analysis_res = await analyze_complaint(
            text_masked=text_masked,
            provider=provider_override,
            use_cache=True,
            text_normalized=text_normalized,
        )
    except Exception as exc:
        logger.error(f"Gagal saat proses analisis LLM untuk tiket {ticket_code}: {exc}")

    # 7. Persistensi Hasil Analisis & Isu
    if analysis_res and analysis_res.valid:
        complaint.priority = analysis_res.priority.value
        complaint.sla_due_at = compute_sla_due(complaint.created_at, complaint.priority)
        # Proteksi kasus sensitif: tidak boleh dioverride menjadi False jika leksikon mendeteksi sensitif
        if pre_sensitive:
            complaint.sensitive = True
            complaint.needs_human_review = True
            if not complaint.priority or complaint.priority == "Rendah":
                complaint.priority = (
                    "Tinggi" if sensitive_level in ("tinggi", "sangat tinggi") else "Sedang"
                )
            analysis_res.sensitive = True
            analysis_res.needs_human_review = True

            # E-04: guard KSJ deterministik — disposisi dipaksa ke Satgas PPKS dan
            # tidak boleh diturunkan oleh LLM/model lokal.
            if ksj and ksj.hit:
                analysis_res.target_biro = BiroEnum.PPKS
                analysis_res.priority = PriorityEnum.TINGGI
                analysis_res.sensitive = True
                analysis_res.needs_human_review = True
                if analysis_res.issues:
                    analysis_res.issues[0].category = CategoryEnum.KSJ
                    analysis_res.issues[0].target_biro = BiroEnum.PPKS
                complaint.priority = "Tinggi"
        else:
            complaint.sensitive = analysis_res.sensitive
            complaint.needs_human_review = analysis_res.needs_human_review

        # Simpan payload hasil normalisasi leksikon Lukman ke result_json
        result_payload = analysis_res.model_dump()
        result_payload["lexicon_normalization"] = {
            "text_normalized": text_normalized,
            "entities": norm_res.get("entitas", []),
            "ambiguous": norm_res.get("ambigu", []),
            "emotions": norm_res.get("fitur", {}),
            "sensitive": norm_res.get("sensitif", {}),
            "pre_sensitive": pre_sensitive,
        }
        # E-04: jejak audit guard KSJ (istilah pemicu, tier, severity)
        result_payload["ksj_guard"] = ksj.to_dict() if ksj else None

        # Simpan record Analysis
        db_analysis = Analysis(
            complaint_id=complaint.id,
            provider=settings.LLM_PROVIDER,
            model_name=settings.LLM_MODEL,
            prompt_version=settings.PROMPT_VERSION,
            result_json=result_payload,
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
            issue_cat = issue_item.category.value
            # Selaraskan ke KSJ jika terindikasi kekerasan seksual/pelecehan dari leksikon
            if pre_sensitive and any(
                "kekerasan_seksual" in str(h.get("kategori", ""))
                for h in norm_res.get("sensitif", {}).get("hit", [])
            ):
                issue_cat = "KSJ"
            db_issue = Issue(
                analysis_id=db_analysis.id,
                category=issue_cat,
                target_biro=issue_item.target_biro.value if issue_item.target_biro else None,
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
        complaint.sensitive = pre_sensitive or complaint.sensitive
        complaint.priority = (
            "Tinggi"
            if (complaint.sensitive or sensitive_level in ("tinggi", "sangat tinggi"))
            else "Sedang"
        )
        complaint.status = "baru"

        fallback_cat = "KSJ" if (complaint.sensitive or (ksj and ksj.hit)) else "LNN"
        if analysis_res and analysis_res.issues and not (ksj and ksj.hit):
            fallback_cat = analysis_res.issues[0].category.value

        fallback_result = {
            "lexicon_normalization": {
                "text_normalized": text_normalized,
                "entities": norm_res.get("entitas", []),
                "ambiguous": norm_res.get("ambigu", []),
                "emotions": norm_res.get("fitur", {}),
                "sensitive": norm_res.get("sensitif", {}),
                "pre_sensitive": pre_sensitive,
            },
            "ksj_guard": ksj.to_dict() if ksj else None,
            "ml_predictions": analysis_res.ml_predictions if analysis_res else None,
        }

        db_analysis = Analysis(
            complaint_id=complaint.id,
            provider="fallback",
            model_name="fallback-heuristic",
            prompt_version=settings.PROMPT_VERSION,
            result_json=fallback_result,
            valid=False,
            confidence=0.0,
            emotion="netral",
            sarcasm=False,
            summary=text_normalized[:120] if text_normalized else "Aspirasi baru",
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
            target_biro=analysis_res.target_biro.value if analysis_res and analysis_res.target_biro else None,
            detail="Analisis otomatis belum terverifikasi; menunggu verifikasi manual oleh petugas.",
            entities_json={},
            evidence_span=text_masked[:80] if text_masked else "N/A",
            evidence_ok=True,
        )
        db.add(db_issue)

    # 6. Tahap Deteksi Keluhan Mirip & Klaster Semantik (Step 13 - docs/06 §6)
    # Gagal embedding/clustering tidak boleh membatalkan pipeline pengiriman tiket
    try:
        from app.services.duplicates import (
            get_or_create_complaint_embedding,
            find_similar_complaints,
            assign_or_create_cluster,
        )

        emb = get_or_create_complaint_embedding(complaint.id, text_masked, db)
        similar_items = find_similar_complaints(complaint.id, emb.vector, db)
        if similar_items:
            assign_or_create_cluster(complaint, emb.vector, similar_items, db)
    except Exception as exc:
        logger.warning(
            f"Gagal saat proses ekstraksi embedding/cluster untuk tiket {ticket_code}: {exc}"
        )

    # 7. Outbox notifikasi (E-20): ditulis SEBELUM commit agar satu transaksi,
    #    tetapi pengiriman dilakukan worker — request tidak menunggu SMTP.
    #    Payload HANYA metadata; teks keluhan tidak pernah ikut.
    if bool(getattr(settings, "NOTIFICATION_ENABLED", False)):
        try:
            from app.db.models import NotificationOutbox
            from app.services.notification import bangun_notifikasi, kanal

            kategori = "-"
            if analysis_res and analysis_res.issues:
                kategori = analysis_res.issues[0].category.value
            notif = bangun_notifikasi(complaint, kategori=kategori)
            db.add(
                NotificationOutbox(
                    complaint_id=complaint.id,
                    ticket_code=complaint.ticket_code,
                    kanal=kanal(),
                    payload={
                        "ticket_code": notif.ticket_code,
                        "biro": notif.biro,
                        "kategori": notif.kategori,
                        "prioritas": notif.prioritas,
                        "sla_due_at": notif.sla_due_at.isoformat() if notif.sla_due_at else None,
                    },
                    status="pending",
                )
            )
        except Exception as exc:  # notifikasi tidak boleh menggagalkan tiket
            logger.warning(f"Gagal menulis outbox notifikasi tiket {ticket_code}: {exc}")

    db.commit()
    db.refresh(complaint)
    return complaint
