"""Ekspor CSV & aksi massal tiket (E-22).

Prinsip:
1. **Ekspor hanya teks TERSAMAR** — `text_masked`, bukan `text_raw`. Kontak pengadu
   tidak pernah diekspor (hanya boolean `ada_kontak`).
2. **Wewenang dihormati.** Ekspor memakai cakupan biro yang sama dengan daftar
   tiket: petugas hanya mendapat tiket unitnya; kasus sensitif hanya PPKS/super_admin.
3. **CSV aman dari formula injection.** Nilai yang dimulai `=`, `+`, `-`, `@`
   diberi prefiks `'` agar tidak dieksekusi Excel/Sheets (OWASP CSV injection).
4. **Aksi massal dibatasi.** Maks 100 tiket per permintaan, wajib alasan (audit E-21),
   dan penurunan `sensitive` tetap hanya super_admin.
"""
from __future__ import annotations

import csv
import io
from typing import Iterable, Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.models import Analysis, AuditLog, Complaint, Override
from app.services.access_control import BIRO_TO_CATEGORY, complaint_scope_condition
from app.services.sla import compute_sla_due

KOLOM_EKSPOR = [
    "ticket_code",
    "status",
    "priority",
    "sensitive",
    "needs_human_review",
    "biro",
    "kategori",
    "ringkasan",
    "text_masked",
    "sla_due_at",
    "created_at",
    "ada_kontak",
]

BAHAYA_FORMULA = ("=", "+", "-", "@", "\t", "\r")


def _aman_csv(nilai) -> str:
    """Cegah CSV/formula injection saat dibuka di Excel."""
    if nilai is None:
        return ""
    teks = str(nilai)
    if teks.startswith(BAHAYA_FORMULA):
        return "'" + teks
    return teks


def _biro_aktif(admin) -> str | None:
    """Biro yang menjadi cakupan aktor (None = semua, untuk super_admin ALL)."""
    if getattr(admin, "role", "") == "super_admin":
        return None
    biro = getattr(admin, "biro", None)
    return biro if biro in BIRO_TO_CATEGORY else None


def ambil_tiket_untuk_ekspor(
    db: Session,
    admin,
    biro: str | None = None,
    status: str | None = None,
    limit: int = 5000,
) -> list[Complaint]:
    """Ambil tiket sesuai wewenang aktor (tanpa kebocoran lintas biro)."""
    target = _biro_aktif(admin)
    if target is None and biro and biro in BIRO_TO_CATEGORY:
        target = biro

    stmt = select(Complaint).options(
        selectinload(Complaint.analyses).selectinload(Analysis.issues)
    )
    if target:
        stmt = stmt.where(complaint_scope_condition(target, BIRO_TO_CATEGORY.get(target, [])))
    if status:
        stmt = stmt.where(Complaint.status == status)
    stmt = stmt.order_by(Complaint.created_at.desc()).limit(min(limit, 20000))
    return list(db.execute(stmt).scalars().all())


def _ringkas(c: Complaint) -> tuple[str, str]:
    """(kategori, ringkasan) dari analisis terakhir — hanya teks tersamar."""
    if not c.analyses:
        return "-", (c.text_masked or "")[:120]
    a = c.analyses[-1]
    kategori = a.issues[0].category if a.issues else "-"
    ringkas = a.summary or (c.text_masked or "")[:120]
    return kategori or "-", ringkas


def tiket_ke_baris(c: Complaint) -> dict:
    kategori, ringkas = _ringkas(c)
    biro = None
    if c.analyses and c.analyses[-1].issues:
        biro = c.analyses[-1].issues[0].target_biro
    if not biro and c.analyses:
        biro = (c.analyses[-1].result_json or {}).get("target_biro")
    return {
        "ticket_code": c.ticket_code,
        "status": c.status,
        "priority": c.priority,
        "sensitive": bool(c.sensitive),
        "needs_human_review": bool(c.needs_human_review),
        "biro": biro or "-",
        "kategori": kategori,
        "ringkasan": ringkas,
        "text_masked": c.text_masked,
        "sla_due_at": c.sla_due_at.isoformat() if c.sla_due_at else "",
        "created_at": c.created_at.isoformat() if c.created_at else "",
        "ada_kontak": bool(getattr(c, "contact_encrypted", None)),
    }


def buat_csv(tiket: Iterable[Complaint]) -> str:
    """Hasilkan CSV (UTF-8, BOM untuk Excel) dari tiket — teks tersamar saja."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=KOLOM_EKSPOR, lineterminator="\n")
    writer.writeheader()
    for c in tiket:
        baris = tiket_ke_baris(c)
        writer.writerow({k: _aman_csv(baris[k]) for k in KOLOM_EKSPOR})
    return "\ufeff" + buf.getvalue()


def aksi_massal(
    db: Session,
    admin,
    ids: Sequence[int],
    status: str | None = None,
    priority: str | None = None,
    reason: str = "",
) -> dict:
    """Ubah status/prioritas banyak tiket sekaligus, dengan audit per tiket."""
    ids = list(dict.fromkeys(int(i) for i in ids))
    if not ids:
        return {"diubah": 0, "dilewati": 0, "alasan": "tidak ada id"}
    if len(ids) > 100:
        return {"diubah": 0, "dilewati": len(ids), "alasan": "maksimal 100 tiket per aksi"}
    if not status and not priority:
        return {"diubah": 0, "dilewati": len(ids), "alasan": "tidak ada perubahan diminta"}
    if len((reason or "").strip()) < 5:
        return {"diubah": 0, "dilewati": len(ids), "alasan": "alasan wajib (min. 5 karakter)"}

    target = _biro_aktif(admin)
    stmt = select(Complaint).where(Complaint.id.in_(ids))
    if target:
        stmt = stmt.where(complaint_scope_condition(target, BIRO_TO_CATEGORY.get(target, [])))
    tiket = list(db.execute(stmt).scalars().all())

    diubah = 0
    dilewati = len(ids) - len(tiket)
    for c in tiket:
        if c.sensitive and target is not None and target != "PPKS":
            dilewati += 1
            continue  # kasus sensitif bukan wewenang unit ini
        perubahan = []
        if status and status != c.status:
            perubahan.append(("status", c.status or "None", status))
            c.status = status
        if priority and priority != c.priority:
            perubahan.append(("priority", c.priority or "None", priority))
            c.priority = priority
            c.sla_due_at = compute_sla_due(c.created_at, c.priority)
        if not perubahan:
            dilewati += 1
            continue
        for field, old, new in perubahan:
            db.add(
                Override(
                    complaint_id=c.id,
                    admin_id=getattr(admin, "id", None),
                    field=field,
                    old_value=old,
                    new_value=new,
                    reason=f"[aksi massal] {reason.strip()}",
                )
            )
        db.add(
            AuditLog(
                admin_id=getattr(admin, "id", None),
                action="BULK_UPDATE",
                payload={
                    "complaint_id": c.id,
                    "changes": [f"{f}: {o}->{n}" for f, o, n in perubahan],
                    "reason": reason.strip(),
                },
            )
        )
        diubah += 1

    db.commit()
    return {"diubah": diubah, "dilewati": dilewati, "alasan": "ok"}
