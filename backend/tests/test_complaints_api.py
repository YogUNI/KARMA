import json
import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_db
from app.db.models import Complaint, Analysis, Issue
from app.schemas.complaint import ComplaintCreateRequest
from app.services.complaint_service import create_and_process_complaint
from app.services.llm_provider import MockProvider


@pytest.fixture
def mock_db_session():
    """
    Mock Session SQLAlchemy untuk menguji logika service dan API
    tanpa tergantung engine DDL spesifik PostgreSQL.
    """
    session = MagicMock()
    # Mocking query scalar untuk generate ticket code (return None agar tiket unik pertama langsung lolos)
    session.execute.return_value.scalar_one_or_none.return_value = None
    return session


@pytest.fixture
def client(mock_db_session):
    def override_get_db():
        try:
            yield mock_db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_post_complaint_validation_error_too_short(client):
    # Teks keluhan < 10 karakter harus ditolak oleh Pydantic (422)
    response = client.post(
        "/api/complaints",
        json={"text": "pendek", "is_anonymous": True},
    )
    assert response.status_code == 422


def test_post_complaint_validation_error_empty(client):
    # Payload kosong harus ditolak (422)
    response = client.post("/api/complaints", json={})
    assert response.status_code == 422


def test_get_complaint_status_not_found(client, mock_db_session):
    # Simulasi tiket tidak ditemukan di DB
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = None
    response = client.get("/api/complaints/NOTFOUND/status")
    assert response.status_code == 404
    assert "tidak ditemukan" in response.json()["detail"]


@pytest.mark.asyncio
async def test_create_and_process_complaint_service_logic(mock_db_session):
    # Test service pipeline dengan MockProvider
    mock_payload = {
        "issues": [
            {
                "category": "FAS",
                "detail": "AC ruang kelas tidak dingin",
                "entities": {"dosen": None, "mata_kuliah": None, "unit": "Fasilitas", "waktu": None},
                "evidence_span": "AC ruang B301 panas",
            }
        ],
        "emotion": "kecewa",
        "sarcasm": False,
        "priority": "Sedang",
        "priority_reason": "Mengganggu perkuliahan",
        "sensitive": False,
        "summary": "AC ruang B301 panas saat perkuliahan.",
        "missing_info": [],
        "confidence": 0.90,
        "needs_human_review": False,
    }
    mock = MockProvider(mock_response_content=json.dumps(mock_payload))

    req = ComplaintCreateRequest(
        text="Nama saya Budi NIM 41521010045 lapor AC ruang B301 panas banget tolong dibetulkan.",
        is_anonymous=True,
    )

    complaint = await create_and_process_complaint(req, mock_db_session, provider_override=mock)

    assert len(complaint.ticket_code) == 8
    # Pastikan nama & NIM disamarkan di text_masked
    assert "[NAMA]" in complaint.text_masked
    assert "[NIM]" in complaint.text_masked
    assert "Budi" not in complaint.text_masked
    assert "41521010045" not in complaint.text_masked

    # Pastikan data tersimpan via db.add & commit dipanggil
    assert mock_db_session.add.call_count >= 3  # complaint, analysis, issue
    assert mock_db_session.commit.called is True


@pytest.mark.asyncio
async def test_create_and_process_complaint_v2_routing(mock_db_session):
    v2_payload = {
        "issues": [
            {
                "category": "AKD",
                "target_biro": "BAP",
                "core_subject": "Kendala kuota kelas mata kuliah KRS penuh",
                "detail": "KRS mata kuliah Pemrograman Web kelas paralel penuh",
                "entities": {"dosen": None, "mata_kuliah": "Pemrograman Web", "unit": "BAP", "waktu": None},
                "evidence_span": "kuota kelas Pemrograman Web penuh",
            }
        ],
        "target_biro": "BAP",
        "core_subject": "Kendala kuota kelas mata kuliah KRS penuh",
        "emotion": "cemas",
        "sarcasm": False,
        "priority": "Tinggi",
        "priority_reason": "Batas pengisian KRS tinggal 1 hari",
        "sensitive": False,
        "summary": "Mahasiswa mengeluhkan kuota kelas KRS Pemrograman Web penuh.",
        "missing_info": [],
        "confidence": 0.98,
        "needs_human_review": False,
    }
    mock = MockProvider(mock_response_content=json.dumps(v2_payload))

    req = ComplaintCreateRequest(
        text="Halo min kuota kelas Pemrograman Web penuh padahal besok batas akhir KRS tolong buka kelas tambahan.",
        is_anonymous=True,
    )

    complaint = await create_and_process_complaint(req, mock_db_session, provider_override=mock)

    assert complaint.priority == "Tinggi"
    assert complaint.sensitive is False
    assert complaint.needs_human_review is False
    assert mock_db_session.add.call_count >= 3

