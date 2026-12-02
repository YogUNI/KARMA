"""Kendali akses berbasis unit (E-11/E-12).

Satu tiket dapat ditujukan ke lebih dari satu unit (multi-intent), sehingga
"milik siapa tiket ini" tidak bisa ditentukan dari satu kolom saja. Modul ini
menjadi SATU sumber aturan isolasi antar-biro agar daftar, detail, statistik,
klaster, dan balasan memakai definisi yang sama.

Aturan:
- `super_admin` melihat semuanya.
- Petugas biro hanya melihat tiket yang: (a) biro utama analisisnya sama,
  (b) salah satu isunya ber-biro sama (E-11), atau (c) isu lama tanpa biro
  (`target_biro IS NULL`) yang kategorinya termasuk wewenang unitnya.
- Selain itu: 403.
"""
from typing import List, Optional, Sequence

from fastapi import HTTPException, status
from sqlalchemy import and_, or_

from app.db.models import Analysis, Complaint, Issue

# Peta wewenang unit -> kategori isu. Satu sumber untuk API & kendali akses.
BIRO_TO_CATEGORY = {
    "BAP": ["AKD"],
    "BPM": ["DSN"],
    "BSP": ["FAS"],
    "BTI": ["ADM"],
    "BAK": ["KEU"],
    "DITMAWA": ["KMH"],
    "BIMA": ["KMH"],  # Alias kemahasiswaan
    "PPKS": ["KSJ"],
    "ULT": ["ADM"],  # Unit Layanan Terpadu Gedung D
    "PERPUS": ["ADM"],  # Perpustakaan Menara Tower
    "HUMAS": ["LNN"],  # Humas & Customer Care
    "BKP": ["LNN"],  # Biro Kepuasan Pengguna / Rektorat
}


def biro_scope_condition(target_biro: str, allowed_cats: Sequence[str]):
    """Kondisi SQL: analisis ini milik `target_biro` (dipakai di dalam `Analyses.any`)."""
    cats = list(allowed_cats or [])
    clauses = [
        Analysis.result_json["target_biro"].astext == target_biro,
        Analysis.issues.any(Issue.target_biro == target_biro),
    ]
    if cats:
        # Kompatibilitas baris lama: kategori hanya dipakai bila analisis TIDAK punya
        # biro sama sekali. Kalau ada biro, kategori diabaikan supaya tiket tidak
        # muncul di tiga unit sekaligus (ADM -> BTI, ULT, PERPUS).
        clauses.append(
            and_(
                Analysis.result_json["target_biro"].astext.is_(None),
                Analysis.issues.any(and_(Issue.target_biro.is_(None), Issue.category.in_(cats))),
            )
        )
    return or_(*clauses)


def complaint_scope_condition(target_biro: str, allowed_cats: Sequence[str]):
    """Kondisi SQL untuk memfilter `Complaint` berdasarkan unit.

    Tiket yang BELUM punya analisis sama sekali tetap ditampilkan di semua inbox:
    tiket tanpa analisis belum punya pemilik, dan menyembunyikannya berarti tiket
    hilang dari semua unit (lebih berbahaya daripada terlihat oleh semua).
    """
    return or_(
        Complaint.analyses.any(biro_scope_condition(target_biro, allowed_cats)),
        ~Complaint.analyses.any(),
    )


def can_access_complaint(admin, complaint) -> bool:
    """True bila admin berhak melihat/mengubah tiket ini (objek ORM, bukan SQL)."""
    if getattr(admin, "role", None) == "super_admin":
        return True

    biro = getattr(admin, "biro", None)
    if not biro:
        return False

    allowed_cats = set(BIRO_TO_CATEGORY.get(biro, []))

    analyses = getattr(complaint, "analyses", None) or []
    if not analyses:
        # Belum dianalisis -> belum ada pemilik, tampil untuk semua unit (perlu triase).
        return True

    for analysis in analyses:
        payload = getattr(analysis, "result_json", None)
        analysis_biro = payload.get("target_biro") if isinstance(payload, dict) else None
        if analysis_biro == biro:
            return True
        for issue in getattr(analysis, "issues", []) or []:
            if getattr(issue, "target_biro", None) == biro:
                return True
        # Hanya bila analisis tidak punya biro sama sekali: pakai kategori.
        if not analysis_biro:
            for issue in getattr(analysis, "issues", []) or []:
                if getattr(issue, "target_biro", None) is None and issue.category in allowed_cats:
                    return True
    return False


def assert_can_access(admin, complaint) -> None:
    """Lempar 403 bila tiket bukan wewenang unit admin."""
    if not can_access_complaint(admin, complaint):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tiket ini bukan wewenang unit Anda.",
        )


def visible_biros(complaint) -> List[str]:
    """Daftar unit yang berhak melihat tiket (untuk audit/log)."""
    seen: List[str] = []
    analyses = getattr(complaint, "analyses", None) or []
    if not analyses:
        # Belum dianalisis -> belum ada pemilik, tampil untuk semua unit (perlu triase).
        return True

    for analysis in analyses:
        payload = getattr(analysis, "result_json", None)
        candidates: List[Optional[str]] = []
        if isinstance(payload, dict):
            candidates.append(payload.get("target_biro"))
        candidates.extend(getattr(issue, "target_biro", None) for issue in getattr(analysis, "issues", []) or [])
        for biro in candidates:
            if biro and biro not in seen:
                seen.append(biro)
    return seen
