from datetime import datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field, field_validator
from app.core.sanitizer import sanitize_input_text


# --- Auth Schemas ---
class LoginRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255, pattern=r"^[\w\.\-]+@[\w\.\-]+\.\w+$", description="Email akun resmi biro UMB")
    password: str = Field(..., min_length=6, description="Kata sandi akun")


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600
    admin: Dict[str, Any]


class AdminProfileResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    biro: str


# --- Admin Complaints Schemas ---
class ComplaintListItem(BaseModel):
    id: int
    ticket_code: str
    status: str
    priority: Optional[str] = None
    sensitive: bool
    needs_human_review: bool
    categories: List[str]
    target_biro: Optional[str] = Field(default=None, description="Biro penanggung jawab utama (BSP, BAP, ULT, BTI, BAK, BPM, DITMAWA, PPKS, HUMAS, PERPUS, BKP)")
    core_subject: Optional[str] = Field(default=None, description="Inti pokok masalah 1 kalimat padat")
    summary: Optional[str] = None
    created_at: datetime
    sla_due_at: Optional[datetime] = Field(default=None, description="Tenggat SLA (E-19)")
    sla_status: str = Field(default="tanpa_tenggat", description="aman | mendesak | terlambat | tanpa_tenggat")
    similar_count: int = 0


class ComplaintListResponse(BaseModel):
    items: List[ComplaintListItem]
    page: int
    page_size: int
    total: int


class IssueDetailItem(BaseModel):
    id: int
    category: str
    target_biro: Optional[str] = Field(default=None, description="Biro penanggung jawab spesifik isu (BSP, BAP, ULT, BTI, BAK, BPM, DITMAWA, PPKS, HUMAS, PERPUS, BKP)")
    core_subject: Optional[str] = Field(default=None, description="Inti pokok masalah spesifik isu")
    detail: str
    entities: Optional[Dict[str, Any]] = None
    evidence_span: str
    evidence_ok: bool


class AnalysisDetailResponse(BaseModel):
    provider: str
    model_name: str
    prompt_version: str
    target_biro: Optional[str] = Field(default=None, description="Biro penanggung jawab utama")
    core_subject: Optional[str] = Field(default=None, description="Inti pokok masalah 1 kalimat padat")
    confidence: Optional[float] = None
    emotion: Optional[str] = None
    sarcasm: Optional[bool] = None
    priority_reason: Optional[str] = None
    summary: Optional[str] = None
    issues: List[IssueDetailItem]
    missing_info: List[str] = []
    review_reasons: List[str] = Field(
        default=[], description="Alasan tiket masuk tinjauan manusia (E-08)"
    )
    target_biros: List[str] = Field(
        default_factory=list,
        description="Semua unit tujuan tiket (E-11, multi-intent): unit utama + unit isu lain",
    )


class ComplaintDetailResponse(BaseModel):
    id: int
    ticket_code: str
    text_masked: str
    status: str
    priority: Optional[str] = None
    sensitive: bool
    needs_human_review: bool
    is_anonymous: bool
    contact: Optional[str] = None
    created_at: datetime
    sla_due_at: Optional[datetime] = Field(default=None, description="Tenggat SLA (E-19)")
    sla_status: str = Field(default="tanpa_tenggat", description="aman | mendesak | terlambat | tanpa_tenggat")
    analysis: Optional[AnalysisDetailResponse] = None
    reply: Optional[Dict[str, Any]] = None
    overrides: List[Dict[str, Any]] = []
    similar_complaints: List[Dict[str, Any]] = []
    similar: List[Dict[str, Any]] = []


class ComplaintUpdateRequest(BaseModel):
    status: Optional[str] = Field(None, description="baru | ditinjau | diproses | selesai | ditolak")
    priority: Optional[str] = Field(None, description="Rendah | Sedang | Tinggi")
    sensitive: Optional[bool] = None
    categories: Optional[List[str]] = None
    # E-21: alasan wajib saat mengubah status/prioritas/sensitivitas (audit).
    reason: Optional[str] = Field(None, max_length=500, description="Alasan perubahan (wajib, min. 5 karakter)")


class BulkUpdateRequest(BaseModel):
    """Aksi massal tiket (E-22). Maksimal 100 tiket per permintaan."""

    ids: List[int] = Field(..., min_length=1, max_length=100, description="ID tiket (maks. 100)")
    status: Optional[str] = Field(None, description="baru | ditinjau | diproses | selesai | ditolak")
    priority: Optional[str] = Field(None, description="Rendah | Sedang | Tinggi")
    reason: str = Field(..., min_length=5, max_length=500, description="Alasan wajib (audit)")


class BulkUpdateResponse(BaseModel):
    diubah: int
    dilewati: int
    alasan: str


# --- Reply & Approval Schemas ---
class ReplyDraftResponse(BaseModel):
    complaint_id: int
    draft_text: str
    is_sensitive: bool = False
    retrieved_sop: Optional[List[Dict[str, Any]]] = None
    warning: Optional[str] = None


class RAGReplyResponse(BaseModel):
    complaint_id: int
    draft_text: str
    target_biro: str
    is_sensitive: bool = False
    retrieved_sop: List[Dict[str, Any]] = []
    warning: Optional[str] = None



class ReplyApprovalRequest(BaseModel):
    final_text: str = Field(..., min_length=10, description="Teks balasan final resmi yang disetujui admin manusia")

    @field_validator("final_text", mode="before")
    @classmethod
    def sanitize_final_text(cls, v: str) -> str:
        if isinstance(v, str):
            v = sanitize_input_text(v)
        return v


class ReplyApprovalResponse(BaseModel):
    complaint_id: int
    status: str
    approved_by: int
    approved_at: datetime
    final_text: str

