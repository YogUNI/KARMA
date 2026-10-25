"""
Unit Test Suite untuk T-67: Enkripsi Kontak Opsional Mahasiswa (Fernet / AES)
(backend/tests/test_encryption.py)

Memvalidasi:
1. Siklus enkripsi dan dekripsi simetris (Fernet)
2. Penanganan nilai kosong / None
3. Aturan Wajib: Tanpa CONTACT_ENCRYPTION_KEY sistem menolak menyimpan kontak (raise RuntimeError)
4. Keamanan tampered / ciphertext korup ditangani secara graceful
5. Nilai tersimpan di database PostgreSQL adalah ciphertext, bukan plaintext
6. Endpoint status publik (GET /api/complaints/{ticket}/status) TIDAK PERNAH membocorkan kontak
7. Endpoint detail admin (GET /api/admin/complaints/{id}) mengembalikan kontak terdekripsi untuk non-anonim
"""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.core.encryption import (
    encrypt_contact,
    decrypt_contact,
    generate_encryption_key,
    get_fernet_instance,
)
from app.services.complaint_service import create_and_process_complaint
from app.schemas.complaint import ComplaintCreateRequest
from app.db.models import Complaint, Admin
from app.services.llm_provider import MockProvider
from app.db.session import get_db
from app.api.deps import get_current_admin


@pytest.fixture
def mock_db_session():
    """Mock session database SQLAlchemy."""
    session = MagicMock()
    session.execute.return_value.scalar_one_or_none.return_value = None
    return session


@pytest.fixture
def client(mock_db_session):
    def override_get_db():
        yield mock_db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_fernet_encryption_decryption_cycle():
    """Menguji enkripsi dan dekripsi kontak nomor telepon dan email."""
    phone = "081298765432"
    email = "mahasiswa.mercu@gmail.com"

    # Enkripsi
    enc_phone = encrypt_contact(phone)
    enc_email = encrypt_contact(email)

    assert enc_phone is not None
    assert enc_email is not None
    assert phone not in enc_phone
    assert email not in enc_email
    assert enc_phone.startswith("gAAAAA")  # Fernet token header

    # Dekripsi
    dec_phone = decrypt_contact(enc_phone)
    dec_email = decrypt_contact(enc_email)

    assert dec_phone == phone
    assert dec_email == email


def test_encrypt_none_and_empty():
    """Menguji penanganan input kosong atau None."""
    assert encrypt_contact(None) is None
    assert encrypt_contact("") is None
    assert encrypt_contact("   ") is None

    assert decrypt_contact(None) is None
    assert decrypt_contact("") is None
    assert decrypt_contact("   ") is None


def test_without_key_refuses_to_save_contact():
    """
    Kriteria Selesai DoD T-67:
    Tanpa CONTACT_ENCRYPTION_KEY aplikasi menolak menyimpan kontak (raise RuntimeError).
    """
    with pytest.raises(RuntimeError) as exc_info:
        encrypt_contact("081234567890", key_override="")
    assert "CONTACT_ENCRYPTION_KEY belum dikonfigurasi" in str(exc_info.value)

    with pytest.raises(RuntimeError) as exc_info2:
        with patch.object(settings, "CONTACT_ENCRYPTION_KEY", None):
            encrypt_contact("081234567890")
    assert "CONTACT_ENCRYPTION_KEY belum dikonfigurasi" in str(exc_info2.value)


def test_tampered_ciphertext_returns_none():
    """Menguji bahwa ciphertext yang dirusak/tampered aman dan mengembalikan None."""
    ciphertext = encrypt_contact("081234567890")
    assert ciphertext is not None

    # Rusak beberapa karakter di tengah token
    corrupted = ciphertext[:15] + "XXXX" + ciphertext[19:]
    decrypted = decrypt_contact(corrupted)
    assert decrypted is None


def test_key_mismatch_returns_none():
    """Menguji dekripsi dengan kunci yang berbeda mengembalikan None."""
    key1 = generate_encryption_key()
    key2 = generate_encryption_key()

    ciphertext = encrypt_contact("081234567890", key_override=key1)
    decrypted = decrypt_contact(ciphertext, key_override=key2)
    assert decrypted is None


@pytest.mark.asyncio
async def test_complaint_service_encrypts_contact_in_database(mock_db_session):
    """Memverifikasi bahwa database PostgreSQL menyimpan ciphertext, bukan plaintext."""
    raw_contact = "081234567890"
    payload = ComplaintCreateRequest(
        text="AC di ruang kuliah D-202 mati total dan sangat panas tolong diperbaiki",
        is_anonymous=False,
        contact=raw_contact,
    )

    mock_p = MockProvider()
    complaint = await create_and_process_complaint(payload, mock_db_session, provider_override=mock_p)

    # 1. Pastikan kolom contact_encrypted terisi ciphertext
    assert complaint.contact_encrypted is not None
    assert complaint.contact_encrypted != raw_contact
    assert raw_contact not in complaint.contact_encrypted
    assert complaint.contact_encrypted.startswith("gAAAAA")

    # 2. Dekripsi menghasilkan plaintext asli
    decrypted = decrypt_contact(complaint.contact_encrypted)
    assert decrypted == raw_contact


def test_public_status_endpoint_never_leaks_contact(client, mock_db_session):
    """
    Aturan Wajib Privasi (docs/10 §2 & T-67):
    Endpoint status publik tidak boleh membocorkan informasi kontak.
    """
    raw_contact = "089912345678"
    enc_contact = encrypt_contact(raw_contact)

    from datetime import datetime, timezone
    mock_complaint = Complaint(
        id=99,
        ticket_code="TESTSEC1",
        text_masked="AC di ruang kelas mati",
        is_anonymous=False,
        contact_encrypted=enc_contact,
        status="baru",
        needs_human_review=False,
        sensitive=False,
        created_at=datetime.now(timezone.utc),
    )
    mock_complaint.analyses = []
    mock_complaint.reply = None
    mock_complaint.overrides = []
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = mock_complaint

    res = client.get("/api/complaints/TESTSEC1/status")
    assert res.status_code == 200
    data = res.json()

    # Validasi tidak ada field contact atau contact_encrypted
    assert "contact" not in data
    assert "contact_encrypted" not in data
    assert raw_contact not in str(data)


def test_admin_detail_endpoint_returns_decrypted_contact(client, mock_db_session):
    """Memverifikasi admin biro dapat melihat kontak terdekripsi untuk keluhan non-anonim."""
    from datetime import datetime, timezone
    mock_admin = Admin(id=1, email="admin@karma.ac.id", name="Admin UMB", role="super_admin", biro="ALL")
    app.dependency_overrides[get_current_admin] = lambda: mock_admin

    raw_contact = "081299887766"
    enc_contact = encrypt_contact(raw_contact)

    mock_complaint = Complaint(
        id=42,
        ticket_code="K7M3QX2P",
        text_masked="AC di Gedung D lantai 2 mati total",
        is_anonymous=False,
        contact_encrypted=enc_contact,
        status="baru",
        needs_human_review=False,
        sensitive=False,
        priority="Tinggi",
        created_at=datetime.now(timezone.utc),
    )
    mock_complaint.analyses = []
    mock_complaint.reply = None
    mock_complaint.overrides = []
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = mock_complaint

    res = client.get("/api/admin/complaints/42")
    assert res.status_code == 200
    data = res.json()
    assert data["contact"] == raw_contact
    assert data["is_anonymous"] is False
