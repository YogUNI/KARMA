"""Tes E-12: isolasi antar-biro (tiket tidak boleh bocor lintas unit).

Audit menemukan petugas biro bisa membuka tiket unit lain hanya dengan menebak
ID, dan daftar/statistik memakai filter `target_biro OR kategori` sehingga satu
tiket bertipe ADM muncul di BTI, ULT, dan PERPUS sekaligus.
"""
import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from app.api.deps import get_current_admin
from app.db.models import Analysis, Complaint, Issue
from app.db.session import get_db
from app.main import app
from app.services.access_control import (
    assert_can_access,
    can_access_complaint,
    complaint_scope_condition,
)


def _admin(biro: str, role: str = "petugas_biro"):
    return SimpleNamespace(id=1, email=f"{biro.lower()}@karma.ac.id", role=role, biro=biro)


def _complaint(analysis_biro: str, issue_biros):
    """Bangun objek ORM (belum disimpan) dengan isu ber-biro tertentu."""
    analysis = Analysis(
        provider="mock",
        model_name="mock",
        prompt_version="v2",
        result_json={"target_biro": analysis_biro},
        issues=[
            Issue(category=cat, target_biro=biro, detail="detail isu", evidence_span="bukti", evidence_ok=True)
            for cat, biro in issue_biros
        ],
    )
    from datetime import datetime, timezone

    complaint = Complaint(
        ticket_code="ABCD1234",
        text_masked="teks",
        status="baru",
        priority="Sedang",
        sensitive=False,
        needs_human_review=False,
        is_anonymous=True,
        created_at=datetime.now(timezone.utc),
        analyses=[analysis],
    )
    # id diberikan manual karena objek tidak disimpan ke DB
    complaint.id = 1
    analysis.id = 1
    for idx, issue in enumerate(analysis.issues, start=1):
        issue.id = idx
    return complaint


def test_super_admin_melihat_semua():
    c = _complaint("ULT", [("ADM", "ULT")])
    assert can_access_complaint(_admin("BSP", role="super_admin"), c) is True


def test_petugas_unit_yang_dituju_boleh_akses():
    c = _complaint("BSP", [("FAS", "BSP")])
    assert can_access_complaint(_admin("BSP"), c) is True


def test_unit_lain_tidak_boleh_akses():
    c = _complaint("BSP", [("FAS", "BSP")])
    assert can_access_complaint(_admin("BTI"), c) is False


def test_unit_kedua_pada_keluhan_multi_intent_boleh_akses():
    """'AC mati + wifi lemot' -> BSP (utama) dan BTI (isu kedua)."""
    c = _complaint("BSP", [("FAS", "BSP"), ("ADM", "BTI")])
    assert can_access_complaint(_admin("BSP"), c) is True
    assert can_access_complaint(_admin("BTI"), c) is True
    assert can_access_complaint(_admin("ULT"), c) is False


def test_baris_lama_tanpa_biro_isu_memakai_kategori():
    # Analisis tanpa biro sama sekali -> kategori jadi penentu terakhir
    c = _complaint(None, [("ADM", None)])
    assert can_access_complaint(_admin("BTI"), c) is True

    # Analisis sudah punya biro (ULT) -> kategori ADM TIDAK boleh membocorkan ke BTI
    c2 = _complaint("ULT", [("ADM", None)])
    assert can_access_complaint(_admin("ULT"), c2) is True
    assert can_access_complaint(_admin("BTI"), c2) is False


def test_tiket_belum_dianalisis_terlihat_semua_unit():
    """Tiket tanpa analisis belum punya pemilik; menyembunyikannya = tiket hilang."""
    c = Complaint(ticket_code="NOANALYS", text_masked="teks", status="baru")
    c.id = 9
    c.analyses = []
    assert can_access_complaint(_admin("BTI"), c) is True
    assert can_access_complaint(_admin("PPKS"), c) is True


def test_assert_menolak_dengan_403():
    from fastapi import HTTPException

    c = _complaint("BSP", [("FAS", "BSP")])
    with pytest.raises(HTTPException) as exc:
        assert_can_access(_admin("PPKS"), c)
    assert exc.value.status_code == 403


def test_kondisi_sql_memakai_biro_per_isu():
    cond = complaint_scope_condition("BTI", ["ADM"])
    stmt = select(Complaint.id).where(cond)
    sql = str(stmt.compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}))
    assert "issues.target_biro" in sql
    assert "issues.category" in sql  # fallback baris lama tetap ada


@pytest.fixture
def client_with_complaint():
    """Client dengan DB palsu yang selalu mengembalikan satu tiket BSP."""
    complaint = _complaint("BSP", [("FAS", "BSP")])
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = complaint

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    try:
        yield complaint
    finally:
        app.dependency_overrides.clear()


def test_api_detail_menolak_unit_lain(client_with_complaint):
    app.dependency_overrides[get_current_admin] = lambda: _admin("BTI")
    with TestClient(app) as c:
        r = c.get("/api/admin/complaints/1", headers={"Authorization": "Bearer test"})
    assert r.status_code == 403, f"Unit lain berhasil membuka tiket: {r.status_code}"
    assert "bukan wewenang" in r.json()["detail"]


def test_api_detail_mengizinkan_unit_pemilik(client_with_complaint):
    app.dependency_overrides[get_current_admin] = lambda: _admin("BSP")
    with TestClient(app) as c:
        r = c.get("/api/admin/complaints/1", headers={"Authorization": "Bearer test"})
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assert body["analysis"]["target_biro"] == "BSP"
    assert body["analysis"]["target_biros"] == ["BSP"]