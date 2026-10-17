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
from app.schemas.analysis import BiroEnum, CategoryEnum, AnalysisResult, IssueItem
from app.api.admin_complaints import BIRO_TO_CATEGORY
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
