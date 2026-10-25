from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ComplaintCreateRequest(BaseModel):
    """
    Request body untuk pengiriman keluhan mahasiswa (POST /api/complaints).
    Sesuai docs/05 §2: teks 10-3000 karakter, anonim default True, kontak opsional.
    """
    text: str = Field(..., min_length=10, max_length=3000, description="Teks aspirasi/keluhan mahasiswa")
    is_anonymous: bool = Field(default=True, description="Apakah identitas disamarkan/anonim")
    contact: Optional[str] = Field(default=None, max_length=255, description="Nomor WA/Email opsional")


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
