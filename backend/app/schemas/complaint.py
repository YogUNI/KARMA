from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from app.core.sanitizer import sanitize_input_text


class ComplaintCreateRequest(BaseModel):
    """
    Request body untuk pengiriman keluhan mahasiswa (POST /api/complaints).
    Sesuai docs/05 §2: teks 10-3000 karakter, anonim default True, kontak opsional.
    Dilengkapi pembersihan karakter kontrol & netralisasi XSS (docs/10 §2 & docs/14 T-43.2).
    """
    text: str = Field(..., min_length=10, max_length=3000, description="Teks aspirasi/keluhan mahasiswa")
    is_anonymous: bool = Field(default=True, description="Apakah identitas disamarkan/anonim")
    contact: Optional[str] = Field(default=None, max_length=255, description="Nomor WA/Email opsional")

    @field_validator("text", mode="before")
    @classmethod
    def sanitize_text_field(cls, v: str) -> str:
        if isinstance(v, str):
            v = sanitize_input_text(v)
        return v

    @field_validator("contact", mode="before")
    @classmethod
    def sanitize_contact_field(cls, v: Optional[str]) -> Optional[str]:
        if isinstance(v, str):
            v = sanitize_input_text(v)
        return v


class ComplaintCreateResponse(BaseModel):
    """
    Response 201 setelah keluhan berhasil diterima dan tiket terbit.
    """
    ticket_code: str = Field(..., min_length=8, max_length=8, description="Kode tiket 8 karakter unik")


class ComplaintStatusResponse(BaseModel):
    """
    Response 200 untuk pelacakan status aspirasi mahasiswa (GET /api/complaints/{ticket_code}/status).
    """
    ticket_code: str
    status: str
    created_at: datetime
    reply: Optional[str] = Field(default=None, description="Balasan resmi yang telah disetujui admin")
    assigned_biro: Optional[str] = Field(default=None, description="Biro penanggung jawab penanganan")
    core_subject: Optional[str] = Field(default=None, description="Inti pokok masalah hasil analisis AI")
    approved_at: Optional[datetime] = Field(default=None, description="Waktu persetujuan tanggapan resmi")
