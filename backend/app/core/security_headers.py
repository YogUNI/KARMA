import logging
from typing import Optional
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse

from app.core.config import settings

logger = logging.getLogger("karma.security")


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware Injeksi OWASP Security Headers (docs/10 §2 & docs/14 T-43.2).
    Menjamin setiap respons HTTP dilengkapi header perlindungan pertahanan berlapis:
    1. X-Content-Type-Options: nosniff (Anti MIME sniffing)
    2. X-Frame-Options: DENY (Anti Clickjacking & Frame hijacking)
    3. X-XSS-Protection: 1; mode=block (Filter XSS legacy peramban)
    4. Strict-Transport-Security: max-age=31536000; includeSubDomains; preload (HSTS)
    5. Referrer-Policy: strict-origin-when-cross-origin (Proteksi kebocoran URL referer)
    6. Content-Security-Policy: default-src 'self' (Mitigasi injeksi skrip eksternal)
    7. Permissions-Policy: accelerometer=(), camera=(), ... (Isolasi API sensor perangkat)
    8. Penghapusan header Server / X-Powered-By untuk mencegah information disclosure / fingerprinting.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)

        # Injeksi header keamanan OWASP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "img-src 'self' data: https:; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "object-src 'none';"
        )
        response.headers["Permissions-Policy"] = (
            "accelerometer=(), camera=(), geolocation=(), gyroscope=(), "
            "magnetometer=(), microphone=(), payment=(), usb=()"
        )

        # Hapus informasi server banner demi mencegah fingerprinting
        if "server" in response.headers:
            del response.headers["server"]
        if "x-powered-by" in response.headers:
            del response.headers["x-powered-by"]

        return response


class RequestBodyLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware Pembatasan Ukuran Body Request (Anti-DoS / Payload Bombing).
    Mencegah penyerang mengirimkan payload raksasa yang dapat menghabiskan RAM server (docs/14 T-43.2).
    - Memeriksa header 'Content-Length' terlebih dahulu sebelum membaca payload.
    - Menolak request yang melebihi batas dengan HTTP 413 Payload Too Large.
    """

    def __init__(self, app, max_body_size: Optional[int] = None):
        super().__init__(app)
        self.max_body_size = max_body_size or getattr(settings, "MAX_REQUEST_BODY_BYTES", 1_048_576)

    async def _tolak_413(self, ukuran: int, request: Request | None = None) -> JSONResponse:
        logger.warning(
            "Blocked oversized payload: %s bytes from IP %s. Max allowed: %s bytes.",
            ukuran,
            self._ip(request) if request is not None else "unknown",
            self.max_body_size,
        )
        return JSONResponse(
            status_code=413,
            content={
                "error": {
                    "code": "PAYLOAD_TOO_LARGE",
                    "message": (
                        f"Ukuran payload permintaan ({ukuran} byte) melebihi batas "
                        f"maksimum server ({self.max_body_size} byte)."
                    ),
                    "details": None,
                }
            },
            headers={
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
            },
        )

    @staticmethod
    def _ip(request: Request) -> str:
        if request.client and request.client.host:
            return request.client.host
        return "unknown"

    async def dispatch(self, request: Request, call_next) -> Response:
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                cl = int(content_length)
                if cl > self.max_body_size:
                    return await self._tolak_413(cl, request)
            except ValueError:
                pass

        # E-30 (temuan audit): `Transfer-Encoding: chunked` tanpa `Content-Length`
        # melewati batas di atas, karena body tidak pernah dibaca/dihitung.
        # Solusi: baca body langsung (stream) dan hitung byte-nya di sini.
        if not content_length and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            total = 0
            memotong = False
            try:
                stream = getattr(request, "stream", None)
                if stream is not None:
                    async for chunk in stream():
                        total += len(chunk)
                        if total > self.max_body_size:
                            memotong = True
                            break
            except Exception:
                # Body busuk (mis. malformed chunked) -> biarkan downstream memproses
                # atau gagal secara alami; keselamatan tetap terjaga oleh batas baca.
                pass

            if memotong:
                return await self._tolak_413(total, request)

        return await call_next(request)
