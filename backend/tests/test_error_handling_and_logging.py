"""
Unit & Integration Test Suite for KARMA Error Handling & Structured Logging (T-64 / ADR-010):
- Verifikasi respon error seragam (404, 422, 401, 500) sesuai docs/05 §5
- Verifikasi Request ID tracing (X-Request-ID) pada seluruh respon
- Verifikasi filter privasi log (PrivacyLogFilter): pencegahan kebocoran PII dan kredensial
- Verifikasi formatter log JSON terstruktur
"""

import json
import logging
import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.core.logging import (
    JSONLogFormatter,
    PrivacyLogFilter,
    generate_request_id,
    get_request_id,
    set_request_id,
)
from app.main import app

client = TestClient(app)


def test_404_not_found_uniform_error_format():
    """Menguji bahwa endpoint tidak dikenal menghasilkan status 404 dengan skema seragam docs/05."""
    res = client.get("/api/endpoint-yang-tidak-pernah-ada-404")
    assert res.status_code == 404

    # 1. Header X-Request-ID harus ada
    req_id = res.headers.get("X-Request-ID")
    assert req_id is not None
    assert req_id.startswith("krm-req-") or len(req_id) >= 8

    # 2. Skema error seragam
    data = res.json()
    assert "error" in data
    assert data["error"]["code"] == "NOT_FOUND"
    assert data["error"]["request_id"] == req_id
    assert "message" in data["error"]

    # 3. Kompatibilitas mundur dengan klien yang membaca field 'detail'
    assert "detail" in data


def test_422_validation_error_uniform_error_format():
    """Menguji bahwa kegagalan validasi payload (422) menghasilkan skema seragam dan rincian field."""
    # Kirim payload kosong ke /api/complaints
    res = client.post("/api/complaints", json={})
    assert res.status_code == 422

    req_id = res.headers.get("X-Request-ID")
    assert req_id is not None

    data = res.json()
    assert "error" in data
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert data["error"]["request_id"] == req_id
    assert isinstance(data["error"]["details"], list)
    assert len(data["error"]["details"]) > 0

    # Pastikan setiap item detail memiliki field, message, dan type
    first_error = data["error"]["details"][0]
    assert "field" in first_error
    assert "message" in first_error
    assert "type" in first_error

    # Kompatibilitas mundur field detail
    assert "detail" in data


def test_401_unauthorized_uniform_error_format():
    """Menguji bahwa akses tanpa token ke endpoint terproteksi menghasilkan 401 seragam."""
    res = client.get("/api/admin/complaints")
    assert res.status_code == 401

    req_id = res.headers.get("X-Request-ID")
    assert req_id is not None

    data = res.json()
    assert "error" in data
    assert data["error"]["code"] == "UNAUTHORIZED"
    assert data["error"]["request_id"] == req_id
    assert "detail" in data


def test_client_provided_request_id_is_preserved():
    """Menguji bahwa X-Request-ID yang dikirim oleh klien diteruskan dan dicatat secara konsisten."""
    custom_trace_id = "krm-client-trace-9876543210"
    res = client.get("/api/health", headers={"X-Request-ID": custom_trace_id})
    assert res.status_code == 200
    assert res.headers.get("X-Request-ID") == custom_trace_id

    # Periksa juga pada error endpoint
    res_err = client.get("/api/nonexistent-route", headers={"X-Request-ID": custom_trace_id})
    assert res_err.headers.get("X-Request-ID") == custom_trace_id
    assert res_err.json()["error"]["request_id"] == custom_trace_id


def test_500_unhandled_exception_uniform_format():
    """Menguji bahwa exception tak tertangani menghasilkan HTTP 500 seragam tanpa kebocoran traceback."""
    test_router = APIRouter()

    @test_router.get("/test-internal-crash")
    def trigger_crash():
        raise RuntimeError("Database connection suddenly dropped simulation")

    app.include_router(test_router, prefix="/api/test-sim")
    safe_client = TestClient(app, raise_server_exceptions=False)
    res = safe_client.get("/api/test-sim/test-internal-crash")
    assert res.status_code == 500

    req_id = res.headers.get("X-Request-ID")
    assert req_id is not None

    data = res.json()
    assert "error" in data
    assert data["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert data["error"]["request_id"] == req_id
    # Traceback internal TIDAK BOLEH bocor ke pengguna akhir
    assert "RuntimeError" not in data["error"]["message"]
    assert "Database connection suddenly dropped" not in data["error"]["message"]
    assert "kendala pada pemrosesan server" in data["error"]["message"]
    assert "detail" in data


def test_privacy_log_filter_redacts_pii_and_secrets():
    """
    Menguji bahwa PrivacyLogFilter secara otomatis meredaksi:
    - NIM Mahasiswa
    - Nomor HP
    - Email Mahasiswa
    - Kredensial / Password / API Key
    """
    log_filter = PrivacyLogFilter()

    # 1. Uji Redaksi NIM
    record_nim = logging.LogRecord(
        name="karma.test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="Mahasiswa dengan NIM 41520110032 mengajukan keluhan",
        args=(),
        exc_info=None,
    )
    log_filter.filter(record_nim)
    assert "41520110032" not in record_nim.msg
    assert "[REDACTED_NIM]" in record_nim.msg

    # 2. Uji Redaksi No HP
    record_phone = logging.LogRecord(
        name="karma.test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="Kontak darurat mahasiswa: 081298765432",
        args=(),
        exc_info=None,
    )
    log_filter.filter(record_phone)
    assert "081298765432" not in record_phone.msg
    assert "[REDACTED_PHONE]" in record_phone.msg

    # 3. Uji Redaksi Password & API Key
    record_cred = logging.LogRecord(
        name="karma.test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="Login admin gagal dengan password='supersecretpassword123' key=AIzaSyD1234567890abcdef",
        args=(),
        exc_info=None,
    )
    log_filter.filter(record_cred)
    assert "supersecretpassword123" not in record_cred.msg
    assert "[REDACTED_SECRET]" in record_cred.msg
    assert "[REDACTED_API_KEY]" in record_cred.msg


def test_json_log_formatter_output():
    """Menguji bahwa JSONLogFormatter menghasilkan output JSON valid dengan metadata wajib."""
    formatter = JSONLogFormatter()
    set_request_id("krm-req-formatter-test-123")

    record = logging.LogRecord(
        name="karma.triase",
        level=logging.INFO,
        pathname="services/complaint_service.py",
        lineno=42,
        msg="Triase keluhan berhasil",
        args=(),
        exc_info=None,
    )
    # Tambahkan atribut kustom
    record.complaint_id = 999
    record.ticket_code = "K9X2ABCD"
    record.duration_ms = 125.5

    formatted_json_str = formatter.format(record)
    parsed = json.loads(formatted_json_str)

    assert parsed["level"] == "INFO"
    assert parsed["name"] == "karma.triase"
    assert parsed["message"] == "Triase keluhan berhasil"
    assert parsed["request_id"] == "krm-req-formatter-test-123"
    assert parsed["complaint_id"] == 999
    assert parsed["ticket_code"] == "K9X2ABCD"
    assert parsed["duration_ms"] == 125.5
    assert "time" in parsed
