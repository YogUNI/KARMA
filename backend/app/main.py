from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.core.config import settings
from app.api.health import router as health_router
from app.api.complaints import router as complaints_router
from app.api.auth import router as auth_router
from app.api.admin_complaints import router as admin_complaints_router
from app.api.admin_stats import router as admin_stats_router
from app.api.chat import router as chat_router

# Setup logging terstruktur tanpa membocorkan PII (docs/10)
logging.basicConfig(
    level=logging.INFO,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "name": "%(name)s", "message": "%(message)s"}'
)
logger = logging.getLogger("karma.backend")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend API Sistem Triase Cerdas Aspirasi Mahasiswa (KARMA) Universitas Mercu Buana",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

from app.core.security_headers import SecurityHeadersMiddleware, RequestBodyLimitMiddleware

# 1. Middleware Batas Ukuran Body Request (Anti-DoS Payload Bombing - docs/14 T-43.2)
app.add_middleware(RequestBodyLimitMiddleware, max_body_size=settings.MAX_REQUEST_BODY_BYTES)

# 2. Middleware OWASP Security Headers (nosniff, DENY frame, XSS protection, HSTS, CSP - docs/10 §2)
if settings.SECURITY_HEADERS_ENABLED:
    app.add_middleware(SecurityHeadersMiddleware)

# 3. Middleware CORS Ketat (Hanya ALLOWED_ORIGINS terverifikasi tanpa wildcard - docs/10 §2 & T-43.2)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=[
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
        "Retry-After",
        "X-Content-Type-Options",
        "X-Frame-Options",
    ],
)


# Global Exception Handler untuk menjaga format error seragam (docs/05)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled server error on {request.method} {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Terjadi kendala pada pemrosesan server. Silakan hubungi administrator kampus.",
                "details": None
            }
        }
    )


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
