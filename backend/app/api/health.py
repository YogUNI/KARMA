from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from app.schemas.health import (
    HealthResponse,
    LocalModelStatus,
    MaintenanceStatusResponse,
    MaintenanceUpdateRequest,
    SecurityConfigStatus,
)
from app.core.config import settings
from app.api.deps import get_current_admin
from app.db.models import Admin
from app.services.analyzer import get_local_model_status

router = APIRouter()

# In-Memory State untuk Maintenance Mode Terpusat
# Dapat diakses secara instan oleh seluruh browser, perangkat, dan mahasiswa
_maintenance_state = {
    "is_active": False,
    "title": "Pemeliharaan Terjadwal Sistem Kampus",
    "reason": "Penyelarasan Klaster Model AI & Peningkatan Infrastruktur Triase Biro UMB",
    "estimated_end": "30 Menit Kedepan",
    "emergency_contact": {
        "label": "Satgas PPKS UMB (Kasus Darurat/Sensitif)",
        "phone": "+62 811-9876-5432",
        "email": "ppks@mercubuana.ac.id"
    },
    "activated_at": None,
    "activated_by": None,
    "updated_at": None,
}


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def get_health():
    """
    Endpoint pemantauan kesehatan layanan backend KARMA (FR / DevOps).
    """
    # E-28: kunci kontak wajib untuk fitur kontak pengadu. Bila kosong kita
    # laporkan "degraded" — jangan pura-pura sehat.
    kunci_kontak_ada = bool((settings.CONTACT_ENCRYPTION_KEY or "").strip())
    return HealthResponse(
        status="ok" if kunci_kontak_ada else "degraded",
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        models=LocalModelStatus(**get_local_model_status()),
        security=SecurityConfigStatus(
            jwt_secret_configured=bool((settings.JWT_SECRET or "").strip()),
            jwt_secret_rotated_from_default=(
                (settings.JWT_SECRET or "").strip() not in settings.KUNCI_TERLARANG
            ),
            contact_encryption_configured=kunci_kontak_ada,
        ),
    )


@router.get("/system/maintenance", response_model=MaintenanceStatusResponse, tags=["System"])
def get_system_maintenance_status():
    """
    Endpoint publik untuk membaca status pemeliharaan sistem terpusat.
    Digunakan oleh seluruh browser mahasiswa untuk sinkronisasi seketika.
    """
    return MaintenanceStatusResponse(**_maintenance_state)


@router.post("/admin/maintenance", response_model=MaintenanceStatusResponse, tags=["System"])
def update_system_maintenance_status(
    payload: MaintenanceUpdateRequest,
    admin: Admin = Depends(get_current_admin)
):
    """
    Endpoint pengendali Kill-Switch server oleh Admin / Tim KARMA.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    _maintenance_state["is_active"] = payload.is_active
    _maintenance_state["updated_at"] = now_iso

    if payload.is_active:
        _maintenance_state["activated_at"] = now_iso
        _maintenance_state["activated_by"] = admin.email
        if payload.reason:
            _maintenance_state["reason"] = payload.reason
        if payload.estimated_end:
            _maintenance_state["estimated_end"] = payload.estimated_end
    else:
        _maintenance_state["activated_at"] = None
        _maintenance_state["activated_by"] = None

    if payload.emergency_phone:
        _maintenance_state["emergency_contact"]["phone"] = payload.emergency_phone
    if payload.emergency_email:
        _maintenance_state["emergency_contact"]["email"] = payload.emergency_email

    return MaintenanceStatusResponse(**_maintenance_state)
