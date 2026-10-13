from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(default="ok", description="Status operasional layanan API")
    version: str = Field(default="1.0.0", description="Versi build API")
    environment: str = Field(default="development", description="Lingkungan runtime")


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
