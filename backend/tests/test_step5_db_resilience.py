import json
from starlette.requests import Request
from sqlalchemy.exc import OperationalError

from app.core.error_handlers import (
    STATUS_CODE_TO_ERROR_CODE,
    db_operational_exception_handler,
)


def test_db_operational_error_returns_503_and_clear_guidance():
    """
    Memverifikasi bahwa db_operational_exception_handler menghasilkan HTTP 503
    dengan kode terstandarisasi 'DATABASE_UNAVAILABLE' dan petunjuk docker compose.
    """
    request = Request(
        scope={
            "type": "http",
            "method": "GET",
            "path": "/api/admin/complaints",
            "headers": [(b"host", b"127.0.0.1:8001")],
        }
    )
    exc = OperationalError(
        statement="SELECT 1",
        params={},
        orig=Exception("could not connect to server: Connection refused (127.0.0.1:5432)"),
    )

    response = db_operational_exception_handler(request, exc)

    assert response.status_code == 503
    data = json.loads(response.body.decode("utf-8"))

    assert "error" in data
    assert data["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert "docker compose up -d db" in data["error"]["message"]
    assert "details" in data["error"]
    assert "hint" in data["error"]["details"]
    assert "docker compose up -d db" in data["error"]["details"]["hint"]
    assert "X-Request-ID" in response.headers


def test_db_timeout_error_resilience():
    """
    Memverifikasi penanganan timeout koneksi database (connect_timeout=5s).
    """
    request = Request(
        scope={
            "type": "http",
            "method": "POST",
            "path": "/api/auth/login",
            "headers": [(b"host", b"127.0.0.1:8001")],
        }
    )
    exc = OperationalError(
        statement="SELECT * FROM complaints",
        params={},
        orig=Exception("connection timeout expired (connect_timeout=5s)"),
    )

    response = db_operational_exception_handler(request, exc)

    assert response.status_code == 503
    data = json.loads(response.body.decode("utf-8"))
    assert data["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert data["detail"] == data["error"]["message"]


def test_status_code_mapping_completeness():
    """Memverifikasi pemetaan status HTTP standar termasuk 503, 502, 504."""
    assert STATUS_CODE_TO_ERROR_CODE[503] == "SERVICE_UNAVAILABLE"
    assert STATUS_CODE_TO_ERROR_CODE[502] == "BAD_GATEWAY"
    assert STATUS_CODE_TO_ERROR_CODE[504] == "GATEWAY_TIMEOUT"
