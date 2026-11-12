"""
Modul Penanganan Error Global Seragam KARMA (ADR-010 / T-64 / docs/05 §5):
- Struktur respon error seragam: { "error": { "code", "message", "details", "request_id" }, "detail": ... }
- Penanganan RequestValidationError (422), HTTPException (400, 401, 403, 404, 409, 413, 429), dan Exception (500)
- Backward compatibility penuh dengan klien yang membaca field 'detail'
- Pelacakan request_id otomatis di semua pesan error
"""

import logging
from typing import Any, Dict, List

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_request_id

logger = logging.getLogger("karma.errors")

# Pemetaan status HTTP ke kode error terstandarisasi (docs/05)
STATUS_CODE_TO_ERROR_CODE: Dict[int, str] = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    413: "PAYLOAD_TOO_LARGE",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMITED",
    500: "INTERNAL_SERVER_ERROR",
    502: "BAD_GATEWAY",
    503: "SERVICE_UNAVAILABLE",
    504: "GATEWAY_TIMEOUT",
}


def format_validation_errors(errors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Mengonversi detail validasi Pydantic menjadi format yang bersih dan terstruktur."""
    formatted = []
    for err in errors:
        loc = ".".join(str(item) for item in err.get("loc", []))
        formatted.append({
            "field": loc if loc else "body",
            "message": err.get("msg", "Nilai tidak valid"),
            "type": err.get("type", "validation_error"),
        })
    return formatted


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handler untuk error validasi input Pydantic / FastAPI (HTTP 422).
    Mengembalikan format error seragam docs/05 sekaligus mempertahankan field 'detail'.
    """
    req_id = getattr(request.state, "request_id", None) or get_request_id() or "-"
    formatted_details = format_validation_errors(exc.errors())

    response_content = {
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Validasi input data gagal. Mohon periksa kembali kolom isian Anda.",
            "details": formatted_details,
            "request_id": req_id,
        },
        "detail": exc.errors(),
    }

    headers = {"X-Request-ID": req_id}
    if hasattr(request.state, "rate_limit_headers") and isinstance(request.state.rate_limit_headers, dict):
        for k, v in request.state.rate_limit_headers.items():
            if k not in headers:
                headers[k] = v

    return JSONResponse(
        status_code=422,
        content=response_content,
        headers=headers,
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """
    Handler untuk seluruh HTTPException (FastAPI maupun Starlette).
    Menjamin format { "error": { "code", "message", "details", "request_id" }, "detail": ... }.
    """
    req_id = getattr(request.state, "request_id", None) or get_request_id() or "-"

    # Periksa apakah detail berupa dictionary dengan kode khusus (misal: SENSITIVE_NO_AUTOREPLY)
    if isinstance(exc.detail, dict):
        error_code = exc.detail.get("code") or STATUS_CODE_TO_ERROR_CODE.get(exc.status_code, "HTTP_ERROR")
        message = exc.detail.get("message") or exc.detail.get("detail") or "Terjadi kesalahan pada permintaan."
        details = exc.detail.get("details")
    else:
        error_code = STATUS_CODE_TO_ERROR_CODE.get(exc.status_code, "HTTP_ERROR")
        message = str(exc.detail)
        details = None

    response_content = {
        "error": {
            "code": error_code,
            "message": message,
            "details": details,
            "request_id": req_id,
        },
        "detail": exc.detail,
    }

    # Teruskan header kustom (misal: Retry-After pada rate limiting atau WWW-Authenticate)
    headers = dict(exc.headers) if exc.headers else {}
    if hasattr(request.state, "rate_limit_headers") and isinstance(request.state.rate_limit_headers, dict):
        for k, v in request.state.rate_limit_headers.items():
            if k not in headers:
                headers[k] = v
    headers["X-Request-ID"] = req_id

    return JSONResponse(
        status_code=exc.status_code,
        content=response_content,
        headers=headers,
    )


def db_operational_exception_handler(request: Request, exc: OperationalError) -> JSONResponse:
    """
    Handler khusus kegagalan koneksi database PostgreSQL (HTTP 503 Service Unavailable).
    Memberikan panduan operasional jelas ke administrator/pengembang tanpa mengekspos kredensial rahasia.
    """
    req_id = getattr(request.state, "request_id", None) or get_request_id() or "-"

    logger.error(
        f"Database OperationalError pada {request.method} {request.url.path}: {str(exc)}",
        extra={
            "request_id": req_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": 503,
            "error_type": type(exc).__name__,
        },
    )

    safe_message = (
        "Layanan database PostgreSQL belum aktif atau koneksi terputus. "
        "Pastikan container database berjalan dengan perintah: docker compose up -d db"
    )

    response_content = {
        "error": {
            "code": "DATABASE_UNAVAILABLE",
            "message": safe_message,
            "details": {
                "hint": "Jalankan 'docker compose up -d db' pada terminal proyek.",
                "error_type": type(exc).__name__,
            },
            "request_id": req_id,
        },
        "detail": safe_message,
    }

    headers = {"X-Request-ID": req_id}
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=response_content,
        headers=headers,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handler fallback tingkat tertinggi untuk exception server yang tidak tertangani (HTTP 500).
    Mencatat log internal dengan request_id tanpa mengekspos traceback ke klien.
    """
    req_id = getattr(request.state, "request_id", None) or get_request_id() or "-"

    logger.error(
        f"Unhandled server error pada {request.method} {request.url.path}: {type(exc).__name__}: {str(exc)}",
        exc_info=True,
        extra={
            "request_id": req_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": 500,
        },
    )

    safe_message = "Terjadi kendala pada pemrosesan server. Silakan hubungi administrator kampus."
    response_content = {
        "error": {
            "code": "INTERNAL_SERVER_ERROR",
            "message": safe_message,
            "details": None,
            "request_id": req_id,
        },
        "detail": safe_message,
    }

    headers = {"X-Request-ID": req_id}
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response_content,
        headers=headers,
    )


def register_error_handlers(app: FastAPI) -> None:
    """Mendaftarkan seluruh global exception handler seragam ke aplikasi FastAPI."""
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(OperationalError, db_operational_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
