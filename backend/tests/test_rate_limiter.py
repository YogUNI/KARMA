"""
Unit Test Suite untuk T-43.1: Rate Limiting & Pengendali Anggaran LLM Harian
(backend/tests/test_rate_limiter.py)

Memvalidasi:
1. InMemoryRateLimiter sliding window kuota dan header X-RateLimit
2. HTTP 429 Too Many Requests dengan header Retry-After
3. Proteksi endpoint POST /api/complaints (Maks 10 req/menit)
4. Proteksi endpoint GET /api/complaints/{ticket}/status (Maks 30 req/menit)
5. Proteksi endpoint POST /api/auth/login (Maks 5 req/menit - anti brute-force)
6. Resolusi alamat IP dari header proxy (X-Forwarded-For & X-Real-IP)
7. Penegakan batas pemanggilan LLM harian (LLM_DAILY_LIMIT)
"""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.core.rate_limiter import (
    InMemoryRateLimiter,
    get_client_ip,
    llm_budget_tracker,
    rate_limit_complaints,
    rate_limit_status,
    rate_limit_login,
)
from app.services.llm_provider import GeminiProvider


@pytest.fixture(autouse=True)
def reset_all_limiters():
    """Mengosongkan seluruh limiter sebelum dan setelah setiap tes."""
    rate_limit_complaints.reset()
    rate_limit_status.reset()
    rate_limit_login.reset()
    llm_budget_tracker.reset()
    yield
    rate_limit_complaints.reset()
    rate_limit_status.reset()
    rate_limit_login.reset()
    llm_budget_tracker.reset()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_in_memory_rate_limiter_logic():
    """Menguji logika internal InMemoryRateLimiter secara deterministik."""
    limiter = InMemoryRateLimiter(name="TestLimiter", max_requests=3, window_seconds=60)
    client_ip = "192.168.1.100"

    # Request 1
    allowed, remaining, retry_after = limiter.check(client_ip)
    assert allowed is True
    assert remaining == 2
    assert retry_after == 0

    # Request 2
    allowed, remaining, retry_after = limiter.check(client_ip)
    assert allowed is True
    assert remaining == 1
    assert retry_after == 0

    # Request 3
    allowed, remaining, retry_after = limiter.check(client_ip)
    assert allowed is True
    assert remaining == 0
    assert retry_after == 0

    # Request 4 (Melebihi batas)
    allowed, remaining, retry_after = limiter.check(client_ip)
    assert allowed is False
    assert remaining == 0
    assert retry_after > 0


def test_get_client_ip_proxy_resolution(monkeypatch):
    """E-29: header proxy hanya dipercaya dari proxy yang dikonfigurasi.

    Tes lama (sebelum E-29) mengunci perilaku RENTAN: entri pertama
    `X-Forwarded-For` dipakai mentah-mentah, sehingga penyerang bisa memecah
    kuota dengan header berbeda tiap permintaan. Aturan baru:
      - `TRUSTED_PROXIES` kosong (default) -> header diabaikan sepenuhnya
      - peer = proxy tepercaya -> entri paling KANAN yang dipakai
    """
    from app.core.config import settings

    # 1. Tanpa proxy tepercaya, XFF multi-IP diabaikan -> pakai IP peer
    monkeypatch.setattr(settings, "TRUSTED_PROXIES", [])
    mock_request = MagicMock()
    mock_request.headers = {"X-Forwarded-For": "203.0.113.195, 70.41.3.18, 150.172.238.178"}
    mock_request.client.host = "10.0.0.5"
    assert get_client_ip(mock_request) == "10.0.0.5"

    # 2. Peer adalah proxy tepercaya -> entri paling kanan (yang ditambahkan proxy)
    monkeypatch.setattr(settings, "TRUSTED_PROXIES", ["10.0.0.5"])
    monkeypatch.setattr(settings, "TRUSTED_PROXY_HOPS", 1)
    mock_request = MagicMock()
    mock_request.headers = {"X-Forwarded-For": "203.0.113.195, 70.41.3.18, 150.172.238.178"}
    mock_request.client.host = "10.0.0.5"
    assert get_client_ip(mock_request) == "150.172.238.178"

    # 3. X-Real-IP hanya dari proxy tepercaya
    mock_request = MagicMock()
    mock_request.headers = {"X-Real-IP": "198.51.100.42"}
    mock_request.client.host = "10.0.0.5"
    assert get_client_ip(mock_request) == "198.51.100.42"

    # 4. Direct client host dipakai bila tidak ada header
    monkeypatch.setattr(settings, "TRUSTED_PROXIES", [])
    mock_request = MagicMock()
    mock_request.headers = {}
    mock_request.client.host = "10.0.0.5"
    assert get_client_ip(mock_request) == "10.0.0.5"


def test_rate_limit_complaints_endpoint(client):
    """Menguji endpoint POST /api/complaints memblokir request ke-11 dengan HTTP 429."""
    client_headers = {"X-Forwarded-For": "114.122.50.1"}

    with patch("app.api.complaints.create_and_process_complaint") as mock_create:
        mock_complaint = MagicMock()
        mock_complaint.ticket_code = "ABC12345"
        mock_create.return_value = mock_complaint

        # 10 Request pertama harus berhasil (201 Created)
        for i in range(10):
            res = client.post(
                "/api/complaints",
                json={"text": "AC di Gedung D rusak parah tolong diperbaiki", "is_anonymous": True},
                headers=client_headers,
            )
            assert res.status_code == 201
            assert res.headers["X-RateLimit-Limit"] == "10"
            assert int(res.headers["X-RateLimit-Remaining"]) == (9 - i)

        # Request ke-11 harus ditolak dengan 429 Too Many Requests
        res_blocked = client.post(
            "/api/complaints",
            json={"text": "AC di Gedung D rusak parah tolong diperbaiki", "is_anonymous": True},
            headers=client_headers,
        )
        assert res_blocked.status_code == 429
        assert "Retry-After" in res_blocked.headers
        assert res_blocked.headers["X-RateLimit-Remaining"] == "0"
        data = res_blocked.json()
        assert "Terlalu banyak permintaan" in data["detail"] or "Pengiriman aspirasi terlalu sering" in data["detail"]


def test_rate_limit_status_endpoint(client):
    """Menguji endpoint GET /api/complaints/{ticket}/status memblokir request ke-31 dengan HTTP 429."""
    client_headers = {"X-Forwarded-For": "180.252.10.99"}

    # 30 request pertama harus diproses
    for i in range(30):
        res = client.get("/api/complaints/K7M3QX2P/status", headers=client_headers)
        # Boleh 200 (jika ada tiket) atau 404 (jika tidak ada), yang penting BUKAN 429
        assert res.status_code in (200, 404)
        assert res.headers["X-RateLimit-Limit"] == "30"

    # Request ke-31 harus menghasilkan 429
    res_blocked = client.get("/api/complaints/K7M3QX2P/status", headers=client_headers)
    assert res_blocked.status_code == 429
    assert "Retry-After" in res_blocked.headers
    assert res_blocked.headers["X-RateLimit-Remaining"] == "0"


def test_rate_limit_login_endpoint(client):
    """Menguji proteksi brute-force POST /api/auth/login (Maks 5 percobaan per menit)."""
    client_headers = {"X-Forwarded-For": "202.158.40.7"}

    # 5 Percobaan salah berturut-turut menghasilkan 401 Unauthorized
    for i in range(5):
        res = client.post(
            "/api/auth/login",
            json={"email": "wrong@karma.ac.id", "password": "wrongpassword"},
            headers=client_headers,
        )
        assert res.status_code == 401

    # Percobaan ke-6 langsung diblokir di pintu depan dengan 429 Too Many Requests
    res_blocked = client.post(
        "/api/auth/login",
        json={"email": "wrong@karma.ac.id", "password": "wrongpassword"},
        headers=client_headers,
    )
    assert res_blocked.status_code == 429
    assert "Retry-After" in res_blocked.headers
    assert res_blocked.headers["X-RateLimit-Limit"] == "5"
    assert res_blocked.headers["X-RateLimit-Remaining"] == "0"
    assert "Terlalu banyak percobaan masuk" in res_blocked.json()["detail"]


def test_llm_budget_tracker_enforcement():
    """Menguji penegakan kuota pemanggilan LLM harian (LLM_DAILY_LIMIT)."""
    # Buat tracker buatan dengan limit kecil
    tracker = llm_budget_tracker
    tracker.limit = 3

    assert tracker.can_call() is True
    assert tracker.record_call() == 1
    assert tracker.can_call() is True
    assert tracker.record_call() == 2
    assert tracker.can_call() is True
    assert tracker.record_call() == 3

    # Kuota harian sudah habis
    assert tracker.can_call() is False

    usage = tracker.get_usage()
    assert usage["used"] == 3
    assert usage["limit"] == 3
    assert usage["remaining"] == 0


@pytest.mark.asyncio
async def test_llm_provider_stops_when_daily_limit_reached():
    """Menguji bahwa provider Gemini otomatis menghentikan panggilan jaringan saat limit habis."""
    provider = GeminiProvider(api_key="fake-test-key", model_name="gemini-3.8-flash")

    # Set tracker limit habis
    llm_budget_tracker.limit = 2
    llm_budget_tracker.record_call()
    llm_budget_tracker.record_call()
    assert llm_budget_tracker.can_call() is False

    # Panggil generate tanpa use_cache
    resp = await provider.generate(
        prompt="Analisis teks ini",
        text_masked="AC di Gedung D rusak",
        use_cache=False,
    )

    assert resp.error is not None
    assert "LLM_DAILY_LIMIT_EXCEEDED" in resp.error
    assert resp.content == ""
