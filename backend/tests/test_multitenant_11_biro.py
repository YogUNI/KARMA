"""
Unit test komprehensif untuk Arsitektur Multi-Tenant 10 Biro Resmi UMB + Satgas PPKS (Total 11 Unit).
Memvalidasi:
1. Kelengkapan dan integritas BiroEnum (11 unit)
2. Backward compatibility normalisasi BIMA -> DITMAWA
3. Pemetaan BIRO_TO_CATEGORY pada API admin complaints
4. Disposisi heuristik pada analyzer untuk unit baru (ULT, HUMAS, PERPUS, DITMAWA)
5. Kredensial akun resmi UMB pada scripts/create_admin.py
"""

import pytest
from fastapi import HTTPException
from app.schemas.analysis import BiroEnum, CategoryEnum, AnalysisResult, IssueItem
from app.api.admin_complaints import BIRO_TO_CATEGORY, check_biro_access
from app.db.models import Admin, Complaint, Analysis, Issue
from app.services.analyzer import heuristic_triage_fallback
from scripts.create_admin import UMB_ADMIN_ACCOUNTS


def test_biro_enum_contains_all_11_units():
    """Seluruh 10 unit biro resmi UMB + Satgas PPKS terdaftar pada BiroEnum."""
    expected_units = {
        "BSP", "BAP", "ULT", "BTI", "BAK", "BPM",
        "DITMAWA", "PPKS", "HUMAS", "PERPUS", "BKP"
    }
    actual_units = {b.value for b in BiroEnum}
    for unit in expected_units:
        assert unit in actual_units, f"Unit {unit} harus ada di BiroEnum"


def test_bima_alias_normalized_to_ditmawa():
    """Input legacy BIMA harus dinormalisasi secara otomatis menjadi DITMAWA."""
    analysis = AnalysisResult(
        issues=[
            IssueItem(
                category=CategoryEnum.KMH,
                target_biro=BiroEnum.BIMA,
                detail="Pengajuan proposal dana BEM tertunda di biro",
                evidence_span="proposal dana BEM tertunda",
            )
        ],
        target_biro=BiroEnum.BIMA,
        priority_reason="Urgensi kegiatan kemahasiswaan",
        summary="Ringkasan kendala ormawa",
    )
    assert analysis.target_biro == BiroEnum.DITMAWA
    assert analysis.issues[0].target_biro == BiroEnum.DITMAWA


def test_biro_to_category_mapping_covers_all_tenants():
    """Setiap biro memiliki pemetaan kategori yang valid dan terisolasi."""
    required_biros = ["BSP", "BAP", "ULT", "BTI", "BAK", "BPM", "DITMAWA", "PPKS", "HUMAS", "PERPUS"]
    for b in required_biros:
        assert b in BIRO_TO_CATEGORY, f"Biro {b} harus terdaftar di BIRO_TO_CATEGORY"
        assert len(BIRO_TO_CATEGORY[b]) >= 1, f"Biro {b} harus memiliki minimal 1 kategori izin"

    assert "ADM" in BIRO_TO_CATEGORY["ULT"]
    assert "ADM" in BIRO_TO_CATEGORY["PERPUS"]
    assert "LNN" in BIRO_TO_CATEGORY["HUMAS"]
    assert "KMH" in BIRO_TO_CATEGORY["DITMAWA"]


def test_heuristic_analyzer_routes_to_new_units():
    """Analyzer heuristik mengenali kata kunci spesifik ULT, PERPUS, HUMAS, DITMAWA."""
    # Test ULT (Loket Gd. D Meruya)
    res_ult = heuristic_triage_fallback("halo loket ult gedung d mau minta legalisir ijazah cap basah antreannya panjang bgt")
    assert res_ult.target_biro == BiroEnum.ULT
    assert res_ult.issues[0].category == CategoryEnum.ADM

    # Test PERPUS (Turnitin / E-Journal)
    res_perpus = heuristic_triage_fallback("min akun turnitin perpustakaan menara tower eror ga bisa cek plagiarisme skripsi")
    assert res_perpus.target_biro == BiroEnum.PERPUS
    assert res_perpus.issues[0].category == CategoryEnum.ADM

    # Test DITMAWA (SKP / Beasiswa / Ormawa)
    res_ditmawa = heuristic_triage_fallback("admin ditmawa tolong sertifikat lomba saya di reject pas upload skp beasiswa")
    assert res_ditmawa.target_biro == BiroEnum.DITMAWA
    assert res_ditmawa.issues[0].category == CategoryEnum.KMH

    # Test HUMAS (Customer Care)
    res_humas = heuristic_triage_fallback("saya mau menyampaikan keluhan umum dan masukan via customer care biro humas umb")
    assert res_humas.target_biro == BiroEnum.HUMAS
    assert res_humas.issues[0].category == CategoryEnum.LNN


def test_seed_admin_accounts_integrity():
    """Daftar akun admin pada scripts/create_admin.py memuat 11 akun unik lengkap."""
    assert len(UMB_ADMIN_ACCOUNTS) == 11

    emails = [acc["email"] for acc in UMB_ADMIN_ACCOUNTS]
    assert len(emails) == len(set(emails)), "Email akun admin harus unik"

    biros = [acc["biro"] for acc in UMB_ADMIN_ACCOUNTS]
    assert "ULT" in biros
    assert "HUMAS" in biros
    assert "PERPUS" in biros
    assert "DITMAWA" in biros
    assert "ALL" in biros  # Super Admin


# ==============================================================
# RBAC MULTI-TENANT ISOLATION TESTS (STEP 1)
# ==============================================================

def test_check_biro_access_super_admin_full_access():
    """Super Admin (role=super_admin atau biro=ALL) selalu lolos akses membaca dan menulis."""
    super_admin = Admin(id=1, email="admin@karma.ac.id", role="super_admin", biro="ALL")
    complaint_bsp = Complaint(id=10, ticket_code="BSP001", sensitive=False, text_masked="AC panas")
    complaint_sensitive = Complaint(id=11, ticket_code="KSJ001", sensitive=True, text_masked="Kasus sensitif")

    # Tidak melempar HTTPException
    check_biro_access(super_admin, complaint_bsp, require_write=True)
    check_biro_access(super_admin, complaint_sensitive, require_write=True)


def test_check_biro_access_sensitive_protection():
    """Kasus sensitif PPKS hanya boleh diakses oleh Satgas PPKS, biro lain ditolak 403."""
    ppks_admin = Admin(id=2, email="satgas.ppks@mercubuana.ac.id", role="biro_officer", biro="PPKS")
    bsp_admin = Admin(id=3, email="biro.sarana@mercubuana.ac.id", role="biro_officer", biro="BSP")
    complaint_sensitive = Complaint(id=12, ticket_code="KSJ002", sensitive=True, text_masked="Kasus pelecehan")

    # PPKS Admin boleh akses
    check_biro_access(ppks_admin, complaint_sensitive, require_write=False)
    check_biro_access(ppks_admin, complaint_sensitive, require_write=True)

    # BSP Admin DITOLAK dengan status 403
    with pytest.raises(HTTPException) as exc_info:
        check_biro_access(bsp_admin, complaint_sensitive, require_write=False)
    assert exc_info.value.status_code == 403
    assert "sensitif (PPKS)" in exc_info.value.detail


def test_check_biro_access_same_biro_authorized():
    """Petugas biro diizinkan mengakses keluhan yang dialokasikan ke bironya."""
    bsp_admin = Admin(id=3, email="biro.sarana@mercubuana.ac.id", role="biro_officer", biro="BSP")
    complaint = Complaint(id=13, ticket_code="BSP002", sensitive=False, text_masked="Lampu ruang kelas mati")
    
    # Pasang analisis yang mengarah ke BSP
    analysis = Analysis(
        id=1,
        complaint_id=13,
        provider="gemini",
        model_name="gemini-2.5-flash",
        result_json={"target_biro": "BSP", "issues": [{"category": "FAS", "detail": "Lampu mati"}]},
        valid=True,
    )
    issue = Issue(id=1, analysis_id=1, category="FAS", detail="Lampu mati", evidence_span="Lampu mati")
    analysis.issues = [issue]
    complaint.analyses = [analysis]

    # Akses membaca dan menulis harus lolos tanpa exception
    check_biro_access(bsp_admin, complaint, require_write=False)
    check_biro_access(bsp_admin, complaint, require_write=True)


def test_check_biro_access_cross_biro_forbidden():
    """Petugas biro (misal BSP) DITOLAK 403 saat mencoba mengakses/mengedit keluhan biro lain (misal BAP)."""
    bsp_admin = Admin(id=3, email="biro.sarana@mercubuana.ac.id", role="biro_officer", biro="BSP")
    complaint_bap = Complaint(id=14, ticket_code="BAP001", sensitive=False, text_masked="Jadwal bentrok KRS")
    
    analysis_bap = Analysis(
        id=2,
        complaint_id=14,
        provider="gemini",
        model_name="gemini-2.5-flash",
        result_json={"target_biro": "BAP", "issues": [{"category": "AKD", "detail": "KRS error"}]},
        valid=True,
    )
    issue_bap = Issue(id=2, analysis_id=2, category="AKD", detail="KRS error", evidence_span="KRS error")
    analysis_bap.issues = [issue_bap]
    complaint_bap.analyses = [analysis_bap]

    # Akses membaca DITOLAK 403
    with pytest.raises(HTTPException) as exc_read:
        check_biro_access(bsp_admin, complaint_bap, require_write=False)
    assert exc_read.value.status_code == 403
    assert "petugas unit BSP" in exc_read.value.detail
    assert "mengakses" in exc_read.value.detail

    # Akses menulis/membalas DITOLAK 403
    with pytest.raises(HTTPException) as exc_write:
        check_biro_access(bsp_admin, complaint_bap, require_write=True)
    assert exc_write.value.status_code == 403
    assert "petugas unit BSP" in exc_write.value.detail
    assert "memproses, menyunting, atau membalas" in exc_write.value.detail

