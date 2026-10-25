from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
from app.core.sanitizer import sanitize_input_text


class ChatRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class UserTone(str, Enum):
    SANTAI = "santai"
    FORMAL = "formal"
    PANIK_MARAH = "panik_marah"
    SARKAS = "sarkas"
    NETRAL = "netral"


class QuickActionType(str, Enum):
    CREATE_COMPLAINT = "create_complaint"
    TRACK_TICKET = "track_ticket"
    CONTACT_PPKS = "contact_ppks"
    EXTERNAL_LINK = "external_link"


class ChatMessage(BaseModel):
    """Satu entri pesan dalam riwayat percakapan."""
    role: str = Field(..., description="'user', 'assistant', atau 'system'")
    content: str = Field(..., min_length=1, max_length=4000, description="Isi pesan percakapan")
    timestamp: Optional[datetime] = Field(default_factory=lambda: datetime.now(timezone.utc), description="Waktu pengiriman pesan")

    @field_validator("content", mode="before")
    @classmethod
    def sanitize_content(cls, v: str) -> str:
        if isinstance(v, str):
            v = sanitize_input_text(v)
        return v


class ChatQuickAction(BaseModel):
    """Aksi cepat yang ditawarkan asisten dalam bentuk tombol interaktif."""
    type: str = Field(..., description="Tipe aksi: create_complaint, track_ticket, contact_ppks, dll.")
    label: str = Field(..., description="Teks tombol label (misal: 'Lapor ke BSP Sekarang')")
    target_url: str = Field(..., description="Tautan internal (/kirim?biro=BSP, /status) atau eksternal")


class ChatRequest(BaseModel):
    """
    Request payload untuk interaksi pesan chat (POST /api/chat).
    """
    session_id: str = Field(..., min_length=1, max_length=128, description="UUID atau ID sesi klien di browser")
    message: str = Field(..., min_length=1, max_length=1000, description="Pesan pertanyaan dari mahasiswa")
    history: List[ChatMessage] = Field(default_factory=list, description="Daftar percakapan sebelumnya untuk konteks multi-turn")

    @field_validator("message", mode="before")
    @classmethod
    def sanitize_message(cls, v: str) -> str:
        if isinstance(v, str):
            v = sanitize_input_text(v)
        return v


class ChatResponse(BaseModel):
    """
    Response payload balasan cerdas dari KARMA AI Assistant.
    """
    reply: str = Field(..., description="Teks balasan ramah dalam format Markdown")
    detected_biro: Optional[str] = Field(default=None, description="Kode biro resmi UMB (BSP, BAP, BPM, BTI, BAK, BIMA, PPKS) atau null")
    user_tone: Optional[str] = Field(default="santai", description="Gaya bicara mahasiswa yang terdeteksi (santai, formal, panik_marah, sarkas)")
    suggested_followups: List[str] = Field(default_factory=list, description="2-3 rekomendasi pertanyaan cepat lanjutan")
    quick_action: Optional[ChatQuickAction] = Field(default=None, description="Tombol aksi interaktif jika diperlukan navigasi cepat")
    session_id: str = Field(..., description="ID sesi percakapan yang sama")
    latency_ms: int = Field(default=0, description="Waktu pemrosesan pesan oleh backend/LLM dalam milidetik")


class ChatFeedbackRequest(BaseModel):
    """
    Request rating balasan AI untuk telemetri kepuasan pengguna (POST /api/chat/feedback).
    """
    session_id: str = Field(..., min_length=1, max_length=128, description="ID sesi percakapan")
    message_index: int = Field(..., ge=0, description="Indeks urutan pesan yang dinilai")
    rating: int = Field(..., ge=-1, le=1, description="+1 untuk jempol atas (puas), -1 untuk jempol bawah (tidak puas)")
    comment: Optional[str] = Field(default=None, max_length=500, description="Umpan balik opsional dari pengguna")


class StarterQuestion(BaseModel):
    id: str
    label: str
    query: str
    category: str


class ChatStartersResponse(BaseModel):
    """
    Daftar pertanyaan pemantik (starter chips) untuk landing page.
    """
    starters: List[StarterQuestion] = Field(default_factory=list, description="Daftar pertanyaan siap klik untuk pemula")
