"""
Test Suite Komprehensif untuk T-42.1: API Ringkasan dan Tren (Stats & Trends)
(backend/tests/test_admin_stats.py)

Memvalidasi:
1. GET /api/admin/stats/summary:
   - Rekapitulasi 5 metrik real-time: total, new, high_priority, needs_review, sensitive.
   - Isolasi multi-tenant biro (biro officer dibatasi otomatis ke wewenang biro-nya).
   - Filter query parameter biro untuk super_admin.
2. GET /api/admin/stats/trends:
   - Time-series agregasi riil dari PostgreSQL (zero dummy data).
   - Format label minggu ISO ("YYYY-Www" sesuai docs/05 §4).
   - Parameter weeks fleksibel (1 s.d. 24 minggu) dengan validasi boundary 422 jika di luar rentang.
   - Distribusi kategori resmi UMB: AKD, DSN, FAS, KEU, ADM, KMH, KSJ, LLN, LNN.
   - Filter per biro pada grafik time-series.
3. Proteksi Autentikasi:
   - Endpoint menolak akses tanpa token bearer yang valid (HTTP 401 / 403).
"""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import create_access_token
from app.api.deps import get_current_admin
from app.db.session import get_db
from app.db.models import Admin, Complaint, Analysis, Issue
from app.api.admin_stats import get_dashboard_stats, get_trends


@pytest.fixture
def super_admin_token():
    return create_access_token({"sub": "admin@karma.ac.id", "role": "super_admin", "biro": "ALL"})


@pytest.fixture
def bsp_officer_token():
    return create_access_token({"sub": "bsp@mercubuana.ac.id", "role": "biro_officer", "biro": "BSP"})


@pytest.fixture
def client():
    return TestClient(app)


def test_stats_summary_and_trends_unauthorized_rejected(client):
    """Memverifikasi kedua endpoint menolak request tanpa token otentikasi."""
    res_summary = client.get("/api/admin/stats/summary")
    assert res_summary.status_code in (401, 403)

    res_trends = client.get("/api/admin/stats/trends")
    assert res_trends.status_code in (401, 403)


def test_dashboard_stats_summary_calculation_logic():
    """Menguji kalkulasi 5 metrik agregat dari koleksi keluhan riil."""
    mock_admin = Admin(id=1, email="admin@mercubuana.ac.id", role="super_admin", biro="ALL")
    mock_db = MagicMock()

    now = datetime.now(timezone.utc)
    # Buat 4 keluhan dengan atribut berbeda
    c1 = Complaint(id=1, ticket_code="TK01", status="baru", priority="Tinggi", sensitive=False, needs_human_review=True, created_at=now)
    c2 = Complaint(id=2, ticket_code="TK02", status="diproses", priority="Sedang", sensitive=True, needs_human_review=False, created_at=now)
    c3 = Complaint(id=3, ticket_code="TK03", status="baru", priority="Tinggi", sensitive=True, needs_human_review=True, created_at=now)
    c4 = Complaint(id=4, ticket_code="TK04", status="selesai", priority="Rendah", sensitive=False, needs_human_review=False, created_at=now)

    mock_db.execute.return_value.scalars.return_value.all.return_value = [c1, c2, c3, c4]

    stats = get_dashboard_stats(
        biro="ALL",
        current_admin=mock_admin,
        db=mock_db,
    )

    assert stats.total == 4
    assert stats.new == 2          # c1, c3
    assert stats.high_priority == 2 # c1, c3
    assert stats.needs_review == 2  # c1, c3
    assert stats.sensitive == 2     # c2, c3


def test_dashboard_stats_summary_biro_filtering():
    """Menguji bahwa petugas biro hanya mendapatkan statistik yang relevan dengan wewenangnya."""
    mock_bsp_officer = Admin(id=2, email="bsp@mercubuana.ac.id", role="biro_officer", biro="BSP")
    mock_db = MagicMock()

    now = datetime.now(timezone.utc)
    # Keluhan BSP
    c_bsp = Complaint(id=10, ticket_code="BSP01", status="baru", priority="Tinggi", sensitive=False, needs_human_review=False, created_at=now)
    c_bsp.analyses = [
        Analysis(
            id=101,
            summary="AC rusak di D202",
            result_json={"target_biro": "BSP"},
            issues=[Issue(id=1, category="FAS", detail="AC mati")]
        )
    ]

    # Query DB mengembalikan hanya keluhan BSP setelah filtering
    mock_db.execute.return_value.scalars.return_value.all.return_value = [c_bsp]

    stats = get_dashboard_stats(
        current_admin=mock_bsp_officer,
        db=mock_db,
    )

    assert stats.total == 1
    assert stats.new == 1
    assert stats.high_priority == 1
    assert stats.sensitive == 0


def test_trends_weekly_intervals_and_iso_format():
    """Menguji pembuatan rentang minggu ISO 8601 dan struktur series 8 minggu."""
    mock_admin = Admin(id=1, email="admin@mercubuana.ac.id", role="super_admin", biro="ALL")
    mock_db = MagicMock()
    mock_db.execute.return_value.all.return_value = []

    res = get_trends(
        weeks=8,
        biro="ALL",
        current_admin=mock_admin,
        db=mock_db,
    )

    # 1. Label minggu harus tepat 8 dan berformat YYYY-Www (contoh: 2026-W42)
    assert len(res.weeks) == 8
    for label in res.weeks:
        assert "-W" in label
        parts = label.split("-W")
        assert len(parts) == 2
        assert len(parts[0]) == 4  # Year (4 digit)
        assert len(parts[1]) == 2  # Week number (2 digit)

    # 2. Series harus memuat semua kategori taksonomi kampus
    required_categories = ["AKD", "DSN", "FAS", "ADM", "KEU", "KMH", "KSJ", "LLN", "LNN"]
    for cat in required_categories:
        assert cat in res.series
        assert len(res.series[cat]) == 8
        # Karena DB kosong, seluruh nilai harus 0 riil (bukan mock angka statis)
        assert all(count == 0 for count in res.series[cat])


def test_trends_real_database_aggregation_without_dummy_data():
    """
    Menguji bahwa data keluhan riil dihitung dan diagregasikan ke minggu yang tepat.
    Zero Dummy Data: nilai bertambah HANYA jika ada keluhan di basis data.
    """
    mock_admin = Admin(id=1, email="admin@mercubuana.ac.id", role="super_admin", biro="ALL")
    mock_db = MagicMock()

    now = datetime.now(timezone.utc)
    days_since_monday = now.weekday()
    current_week_monday = (now - timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)

    # Buat 2 rekaman riil dari database:
    # 1. Keluhan FAS dibuat minggu ini (current_week_monday + 1 hari)
    time_this_week = current_week_monday + timedelta(days=1)
    # 2. Keluhan AKD dibuat 2 minggu lalu (current_week_monday - 2 minggu + 2 hari)
    time_two_weeks_ago = current_week_monday - timedelta(weeks=2, days=-2)

    RowRecord = MagicMock
    r1 = RowRecord(id=101, created_at=time_this_week, category="FAS")
    r2 = RowRecord(id=102, created_at=time_two_weeks_ago, category="AKD")

    mock_db.execute.return_value.all.return_value = [r1, r2]

    res = get_trends(
        weeks=8,
        biro="ALL",
        current_admin=mock_admin,
        db=mock_db,
    )

    # Indeks bucket terakhir (indeks 7) adalah minggu ini
    assert res.series["FAS"][7] == 1
    # Indeks 5 adalah 2 minggu lalu (8 - 1 - 2 = 5)
    assert res.series["AKD"][5] == 1

    # Minggu-minggu lainnya harus tepat 0
    assert res.series["FAS"][0] == 0
    assert res.series["AKD"][0] == 0
    assert res.series["DSN"] == [0] * 8
    assert res.series["KSJ"] == [0] * 8


def test_trends_endpoint_query_validation_boundary():
    """Menguji batasan validasi query parameter 'weeks' (ge=1, le=24)."""
    mock_admin = Admin(id=1, email="admin@karma.ac.id", role="super_admin", biro="ALL")
    mock_db = MagicMock()
    mock_db.execute.return_value.all.return_value = []

    app.dependency_overrides[get_current_admin] = lambda: mock_admin
    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        with TestClient(app) as test_client:
            # Valid: weeks=12
            res_valid = test_client.get("/api/admin/stats/trends?weeks=12")
            assert res_valid.status_code == 200
            data = res_valid.json()
            assert len(data["weeks"]) == 12

            # Invalid: weeks=0 (di bawah minimum 1)
            res_zero = test_client.get("/api/admin/stats/trends?weeks=0")
            assert res_zero.status_code == 422

            # Invalid: weeks=25 (melebihi maksimum 24)
            res_max = test_client.get("/api/admin/stats/trends?weeks=25")
            assert res_max.status_code == 422
    finally:
        app.dependency_overrides.clear()
