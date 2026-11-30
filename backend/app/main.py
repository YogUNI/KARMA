"""Entry point backend KARMA.

CATATAN PENTING (E-01):
Backend dijalankan dengan `uvicorn app.main:app` dari direktori `backend/`
(lihat docs/13_ENV_AND_SETUP.md). Pada posisi itu, root repositori TIDAK ada di
sys.path, sehingga paket `ml/` (IndoBERT + baseline TF-IDF) tidak dapat diimpor
oleh `app/services/analyzer.py` dan model terlatih tidak pernah termuat.

Blok di bawah menambahkan root repo secara idempoten agar predictor lokal dapat
dimuat. Jangan dihapus tanpa mengganti mekanismenya (mis. paket `ml` terinstal).
"""

# E-01: bootstrap tunggal (dipakai juga oleh app/services/analyzer.py) — jangan diduplikasi.
from app._bootstrap import ensure_repo_root_on_path  # noqa: F401  (efek samping: sys.path)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.api.health import router as health_router
from app.api.complaints import router as complaints_router
from app.api.auth import router as auth_router
from app.api.admin_complaints import router as admin_complaints_router
from app.api.admin_stats import router as admin_stats_router
from app.api.chat import router as chat_router

from app.core.security_headers import SecurityHeadersMiddleware, RequestBodyLimitMiddleware
from app.core.logging import (
    RequestIdMiddleware,
    StructuredLoggingMiddleware,
    setup_logging,
)
from app.core.error_handlers import register_error_handlers

# Inisialisasi logging terstruktur enterprise & filter privasi otomatis (docs/10 & T-64)
setup_logging(log_level="INFO", json_format=True)
logger = logging.getLogger("karma.backend")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend API Sistem Triase Cerdas Aspirasi Mahasiswa (KARMA) Universitas Mercu Buana",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 1. Middleware Batas Ukuran Body Request (Anti-DoS Payload Bombing - docs/14 T-43.2)
app.add_middleware(RequestBodyLimitMiddleware, max_body_size=settings.MAX_REQUEST_BODY_BYTES)

# 2. Middleware OWASP Security Headers (nosniff, DENY frame, XSS protection, HSTS, CSP - docs/10 §2)
if settings.SECURITY_HEADERS_ENABLED:
    app.add_middleware(SecurityHeadersMiddleware)

# 3. Middleware Pencatatan Akses Terstruktur (docs/14 T-64 & docs/12)
app.add_middleware(StructuredLoggingMiddleware)

# 4. Middleware Request ID Tracing Otomatis (X-Request-ID - docs/05 & T-64)
app.add_middleware(RequestIdMiddleware)

# 5. Middleware CORS Ketat (Hanya ALLOWED_ORIGINS terverifikasi tanpa wildcard - docs/10 §2 & T-43.2)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=[
        "X-Request-ID",
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
        "Retry-After",
        "X-Content-Type-Options",
        "X-Frame-Options",
    ],
)

# Registrasi Global Exception Handler Seragam (404, 422, 500, dll - docs/05 §5 & T-64)
register_error_handlers(app)


# Registrasi Endpoint Routers
app.include_router(health_router, prefix=settings.API_V1_STR)
app.include_router(complaints_router, prefix=settings.API_V1_STR)
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(admin_complaints_router, prefix=settings.API_V1_STR)
app.include_router(admin_stats_router, prefix=settings.API_V1_STR)
app.include_router(chat_router, prefix=settings.API_V1_STR)


@app.get("/")
def root():
    return {
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
        "health": f"{settings.API_V1_STR}/health"
    }
