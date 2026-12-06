from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class LocalModelStatus(BaseModel):
    """Status model lokal (E-01). Tidak memicu pemuatan model."""

    ml_package_importable: bool = Field(
        default=False,
        description="Paket `ml` (IndoBERT + baseline) dapat diimpor dari konteks backend",
    )
    indobert_loaded: bool = Field(default=False, description="IndoBERT sudah dimuat di memori proses ini")
    baseline_loaded: bool = Field(default=False, description="Baseline TF-IDF sudah dimuat di memori proses ini")
    indobert_load_attempted: bool = Field(default=False, description="Pemuatan IndoBERT pernah dicoba")
    baseline_load_attempted: bool = Field(default=False, description="Pemuatan baseline pernah dicoba")


class SecurityConfigStatus(BaseModel):
    """E-28: status kelengkapan kunci rahasia — hanya boolean, TIDAK pernah nilainya."""

    jwt_secret_configured: bool = Field(default=False, description="JWT_SECRET terisi dari environment")
    jwt_secret_rotated_from_default: bool = Field(
        default=False, description="JWT_SECRET bukan nilai default yang pernah bocor di repo"
    )
    contact_encryption_configured: bool = Field(
        default=False, description="CONTACT_ENCRYPTION_KEY terisi (wajib untuk menyimpan kontak pengadu)"
    )


class HealthResponse(BaseModel):
    status: str = Field(default="ok", description="Status operasional layanan API")
    version: str = Field(default="1.0.0", description="Versi build API")
    environment: str = Field(default="development", description="Lingkungan runtime")
    models: Optional[LocalModelStatus] = Field(
        default=None, description="Status ketersediaan model NLP lokal (E-01)"
    )
    security: Optional[SecurityConfigStatus] = Field(
        default=None, description="Kelengkapan konfigurasi rahasia (E-28), tanpa membocorkan nilai"
    )


class MaintenanceStatusResponse(BaseModel):
    is_active: bool = Field(default=False, description="Status apakah server sedang dalam mode pemeliharaan")
    title: str = Field(default="Pemeliharaan Terjadwal Sistem Kampus")
    reason: str = Field(default="Penyelarasan Klaster Model AI & Peningkatan Infrastruktur Triase Biro UMB")
    estimated_end: str = Field(default="30 Menit Kedepan")
    emergency_contact: Dict[str, Any] = Field(default_factory=lambda: {
        "label": "Satgas PPKS UMB (Kasus Darurat/Sensitif)",
        "phone": "+62 811-9876-5432",
        "email": "ppks@mercubuana.ac.id"
    })
    activated_at: Optional[str] = None
    activated_by: Optional[str] = None
    updated_at: Optional[str] = None


class MaintenanceUpdateRequest(BaseModel):
    is_active: bool
    reason: Optional[str] = None
    estimated_end: Optional[str] = None
    emergency_phone: Optional[str] = None
    emergency_email: Optional[str] = None
