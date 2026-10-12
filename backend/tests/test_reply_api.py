import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.db.models import Admin, Complaint, Reply, Analysis, Issue
from app.api.deps import get_current_admin
from app.db.session import get_db
from app.services.reply import (
    generate_reply_draft,
    check_forbidden_phrases,
    sanitize_reply_draft,
)
from app.services.llm_provider import MockProvider

client = TestClient(app)


# --- 1. Unit Tests for reply.py service ---
def test_check_forbidden_phrases():
    bad_text = "Keluhan Anda pasti selesai dan kami jamin besok beres."
    found = check_forbidden_phrases(bad_text)
    assert "pasti" in found
    assert "pasti selesai" in found or "kami jamin" in found

    good_text = "Terima kasih atas laporannya, sedang kami koordinasikan dengan tim terkait."
    assert len(check_forbidden_phrases(good_text)) == 0


def test_sanitize_reply_draft():
    raw = "Berikut adalah draf balasan untuk mahasiswa: \"Halo mahasiswa, laporan Anda kami terima.\" "
    cleaned = sanitize_reply_draft(raw)
    assert not cleaned.startswith("Berikut adalah")
    assert "Halo mahasiswa, laporan Anda kami terima." in cleaned


@pytest.mark.asyncio
async def test_generate_reply_draft_rejects_sensitive():
    # Aturan Wajib #5: Sensitive kasus KSJ dilarang keras buat draf otomatis
    draft, err = await generate_reply_draft(
        summary="Dugaan pelecehan seksual di kampus",
        issues_detail=["KSJ: Pelecehan verbal"],
        is_sensitive=True,
    )
    assert draft is None
    assert "Keluhan berkategori sensitif" in err


@pytest.mark.asyncio
async def test_generate_reply_draft_with_mock_provider():
    mock = MockProvider()
    draft, err = await generate_reply_draft(
        summary="AC ruang B-201 mati total",
        issues_detail=["FAS: AC rusak di gedung B"],
        is_sensitive=False,
        provider=mock,
    )
    assert err is None
    assert draft is not None
    assert len(draft) > 10


# --- 2. API Endpoint Tests for Reply Draft & Approval ---
def test_reply_draft_endpoint_rejects_sensitive_409():
    # Mock admin login
    mock_admin = Admin(id=1, email="admin.bsp@mercubuana.ac.id", role="admin_biro", biro="BSP")
    mock_complaint = Complaint(
        id=99,
        ticket_code="SENS1234",
        text_masked="Laporan sensitif pelecehan",
        sensitive=True,
        needs_human_review=True,
        status="baru",
    )

    class MockQuery:
        def scalar_one_or_none(self):
            return mock_complaint

    class MockDBSession:
        def execute(self, stmt):
            return MockQuery()

    app.dependency_overrides[get_current_admin] = lambda: mock_admin
    app.dependency_overrides[get_db] = lambda: MockDBSession()

    try:
        response = client.post("/api/admin/complaints/99/reply-draft")
        assert response.status_code == 409
        assert response.json()["detail"]["code"] == "SENSITIVE_NO_AUTOREPLY"
    finally:
        app.dependency_overrides.clear()


def test_reply_draft_endpoint_success():
    mock_admin = Admin(id=1, email="admin.bsp@mercubuana.ac.id", role="admin_biro", biro="BSP")
    mock_complaint = Complaint(
        id=100,
        ticket_code="AC123456",
        text_masked="AC di ruang kelas panas dan mati",
        sensitive=False,
        needs_human_review=False,
        status="baru",
    )
    mock_complaint.analyses = []
    mock_complaint.reply = None

    class MockQuery:
        def scalar_one_or_none(self):
            return mock_complaint

    class MockDBSession:
        def execute(self, stmt):
            return MockQuery()

        def add(self, obj):
            pass

        def commit(self):
            pass

    app.dependency_overrides[get_current_admin] = lambda: mock_admin
    app.dependency_overrides[get_db] = lambda: MockDBSession()

    with patch("app.services.reply.get_llm_provider", return_value=MockProvider()):
        try:
            response = client.post("/api/admin/complaints/100/reply-draft")
            assert response.status_code == 200
            data = response.json()
            assert data["complaint_id"] == 100
            assert data["is_sensitive"] is False
            assert "draft_text" in data
            assert len(data["draft_text"]) > 10
        finally:
            app.dependency_overrides.clear()


def test_reply_approval_endpoint_success():
    mock_admin = Admin(id=1, email="admin.bsp@mercubuana.ac.id", role="admin_biro", biro="BSP")
    mock_complaint = Complaint(
        id=100,
        ticket_code="AC123456",
        text_masked="AC di ruang kelas panas dan mati",
        sensitive=False,
        needs_human_review=False,
        status="diproses",
    )
    mock_complaint.reply = None

    added_objects = []

    class MockQuery:
        def scalar_one_or_none(self):
            return mock_complaint

    class MockDBSession:
        def execute(self, stmt):
            return MockQuery()

        def add(self, obj):
            added_objects.append(obj)

        def commit(self):
            pass

    app.dependency_overrides[get_current_admin] = lambda: mock_admin
    app.dependency_overrides[get_db] = lambda: MockDBSession()

    try:
        payload = {
            "final_text": "Terima kasih atas informasinya. Tim Biro Sarana dan Prasarana telah memeriksa dan memperbaiki AC di ruang tersebut."
        }
        response = client.post("/api/admin/complaints/100/reply", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["complaint_id"] == 100
        assert data["status"] == "selesai"
        assert data["approved_by"] == 1
        assert "Tim Biro Sarana" in data["final_text"]
        assert mock_complaint.status == "selesai"
    finally:
        app.dependency_overrides.clear()
