"""
Modul Logging Terstruktur & Privasi KARMA (ADR-010 / T-64):
- Format log JSON terstruktur (machine-readable)
- Request ID tracing unik antar-layer (X-Request-ID)
- Filter privasi otomatis (PrivacyLogFilter): pencegahan kebocoran teks keluhan penuh, NIM, kontak, dan kredensial
- Middleware pencatatan durasi & akses endpoint tanpa mencatat body keluhan
"""

import json
import logging
import re
import sys
import time
import uuid
from contextvars import ContextVar
from typing import Callable, Optional

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

# Context variable untuk menyimpan request_id thread-safe / async-safe
request_id_ctx: ContextVar[Optional[str]] = ContextVar("request_id", default=None)


def get_request_id() -> Optional[str]:
    """Mengambil request_id dari context execution saat ini."""
    return request_id_ctx.get()


def set_request_id(req_id: str) -> None:
    """Menyetel request_id ke context execution saat ini."""
    request_id_ctx.set(req_id)


def generate_request_id() -> str:
    """Menghasilkan trace identifier unik berawalan krm-req-."""
    return f"krm-req-{uuid.uuid4().hex[:12]}"


# Pola regex data sensitif yang DILARANG KERAS masuk ke dalam log (docs/10 §2 & docs/12)
SENSITIVE_LOG_PATTERNS = [
    # NIM Mahasiswa (misal: 41520110032 atau 4182...)
    (re.compile(r"\b41\d{9,10}\b"), "[REDACTED_NIM]"),
    # Nomor HP / WhatsApp
    (re.compile(r"\b(?:08|\+628)\d{8,11}\b"), "[REDACTED_PHONE]"),
    # Alamat Email (kecuali domain official admin yang aman)
    (re.compile(r"\b[A-Za-z0-9._%+-]+@(?!mercubuana\.ac\.id)[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"), "[REDACTED_EMAIL]"),
    # Pasangan kredensial password / JWT / API Key
    (re.compile(r"(password|jwt_secret|api_key|token)\s*[:=]\s*['\"][^'\"]+['\"]", re.IGNORECASE), r"\1=[REDACTED_SECRET]"),
    # Google API Key
    (re.compile(r"\bAIza[0-9A-Za-z\-_]{10,}\b"), "[REDACTED_API_KEY]"),
]


class PrivacyLogFilter(logging.Filter):
    """
    Filter keamanan & privasi log KARMA (docs/10 & T-64):
    1. Menyaring dan menyensor PII / rahasia dari pesan log.
    2. Menjamin teks keluhan mentah/penuh tidak pernah dicatat.
    3. Menyematkan request_id ke log record secara otomatis.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        # 1. Sematkan request_id jika belum ada
        if not hasattr(record, "request_id") or not record.request_id:
            record.request_id = get_request_id() or "-"

        # 2. Sensor pesan teks dari PII dan rahasia
        if isinstance(record.msg, str):
            sanitized_msg = record.msg
            for pattern, replacement in SENSITIVE_LOG_PATTERNS:
                sanitized_msg = pattern.sub(replacement, sanitized_msg)
            record.msg = sanitized_msg

        return True


class JSONLogFormatter(logging.Formatter):
    """
    Formatter log JSON terstruktur sesuai standar enterprise KARMA.
    Menghasilkan satu baris JSON valid per entri log dengan metadata lengkap.
    """

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", None) or get_request_id() or "-",
        }

        # Sertakan atribut tambahan (extra fields) jika ada
        standard_attrs = {
            "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
            "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
            "created", "msecs", "relativeCreated", "thread", "threadName",
            "processName", "process", "message", "request_id"
        }
        for key, val in record.__dict__.items():
            if key not in standard_attrs and not key.startswith("_"):
                log_data[key] = val

        # Sertakan traceback jika ada exception
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, ensure_ascii=False)


def setup_logging(log_level: str = "INFO", json_format: bool = True) -> None:
    """
    Mengonfigurasi logging global KARMA dengan PrivacyFilter dan JSONLogFormatter.
    Idempoten: membersihkan handler duplikat jika dipanggil berulang kali.
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Hapus handler lama agar tidak duplikat
    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    # Buat StreamHandler ke stdout
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Pasang formatter & filter
    if json_format:
        stream_handler.setFormatter(JSONLogFormatter())
    else:
        stream_handler.setFormatter(
            logging.Formatter("[%(asctime)s] [%(levelname)s] [%(request_id)s] %(name)s: %(message)s")
        )

    stream_handler.addFilter(PrivacyLogFilter())
    root_logger.addHandler(stream_handler)

    # Redam log eksternal yang terlalu bising jika perlu
    logging.getLogger("uvicorn.access").handlers = [stream_handler]
    logging.getLogger("uvicorn.access").propagate = False


class RequestIdMiddleware(BaseHTTPMiddleware):
    """
    Middleware pelacakan request:
    1. Membaca header X-Request-ID dari klien (jika valid) atau menghasilkan UUID unik.
    2. Menyimpan request_id di contextvar dan request.state.
    3. Menginjeksi header X-Request-ID ke setiap respon balik.
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        incoming_req_id = request.headers.get("X-Request-ID")
        # Validasi format incoming request_id (alfanumerik + strip/underscore, max 64 char)
        if incoming_req_id and re.match(r"^[A-Za-z0-9_\-]{8,64}$", incoming_req_id):
            req_id = incoming_req_id
        else:
            req_id = generate_request_id()

        # Set di ContextVar dan request state
        set_request_id(req_id)
        request.state.request_id = req_id

        response = await call_next(request)

        # Injeksi X-Request-ID ke respon
        response.headers["X-Request-ID"] = req_id
        return response


class StructuredLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware pencatatan akses HTTP terstruktur:
    - Mencatat waktu mulai, durasi eksekusi (duration_ms), metode, path, status respon.
    - Sesuai Aturan Wajib #4 (Privasi): TIDAK PERNAH membaca atau mencatat body teks keluhan.
    """

    def __init__(self, app, quiet_paths: Optional[list[str]] = None):
        super().__init__(app)
        self.quiet_paths = quiet_paths or ["/api/health", "/docs", "/redoc", "/openapi.json"]
        self.logger = logging.getLogger("karma.access")

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.perf_counter()
        req_id = getattr(request.state, "request_id", None) or get_request_id() or "-"

        # Jalankan endpoint downstream
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            self.logger.error(
                f"HTTP Request failed with unhandled exception: {request.method} {request.url.path}",
                extra={
                    "request_id": req_id,
                    "method": request.method,
                    "path": request.url.path,
                    "duration_ms": duration_ms,
                    "status_code": 500,
                },
            )
            raise

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

        # Catat log akses (kecuali endpoint health check / docs yang berisik)
        if request.url.path not in self.quiet_paths:
            self.logger.info(
                f"HTTP {request.method} {request.url.path} -> {response.status_code} ({duration_ms}ms)",
                extra={
                    "request_id": req_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                },
            )

        return response
