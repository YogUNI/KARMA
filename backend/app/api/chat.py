import logging
import time
from collections import defaultdict
from typing import Dict, List
from fastapi import APIRouter, HTTPException, Request, Response, status

from app.schemas.chat import (
    ChatFeedbackRequest,
    ChatRequest,
    ChatResponse,
    ChatStartersResponse,
)
from app.services.chat_service import chat_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chatbot AI Assistant"])

# ==============================================================================
# IN-MEMORY RATE LIMITER UNTUK MENCEGAH SPAM / ABUSE GEMINI API
# Maksimal 15 request per menit per alamat IP
# ==============================================================================
RATE_LIMIT_MAX_REQUESTS = 15
RATE_LIMIT_WINDOW_SECONDS = 60
_ip_request_timestamps: Dict[str, List[float]] = defaultdict(list)


def check_rate_limit(client_ip: str) -> None:
    """
    Memeriksa apakah IP klien melebihi kuota 15 request per menit.
    Membersihkan timestamp kadaluarsa (> 60 detik) untuk menjaga efisiensi memori.
    """
    now = time.time()
    cutoff = now - RATE_LIMIT_WINDOW_SECONDS

    # Bersihkan timestamp lama
    valid_timestamps = [t for t in _ip_request_timestamps[client_ip] if t > cutoff]
    _ip_request_timestamps[client_ip] = valid_timestamps

    if len(valid_timestamps) >= RATE_LIMIT_MAX_REQUESTS:
        oldest_request = valid_timestamps[0]
        retry_after = int(RATE_LIMIT_WINDOW_SECONDS - (now - oldest_request)) + 1
        logger.warning(
            f"Rate limit terlampaui untuk IP {client_ip}: {len(valid_timestamps)} requests/menit. Retry-After: {retry_after}s"
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Terlalu banyak pesan dalam waktu singkat. Demi kenyamanan bersama, silakan tunggu beberapa detik sebelum bertanya kembali.",
            headers={"Retry-After": str(max(1, retry_after))},
        )

    # Catat request baru
    _ip_request_timestamps[client_ip].append(now)


def get_client_ip(request: Request) -> str:
    """Mengekstrak IP klien dengan dukungan header X-Forwarded-For jika ada proxy."""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


# ==============================================================================
# ENDPOINT ROUTERS
# ==============================================================================

@router.post(
    "",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Interaksi Percakapan dengan KARMA AI Assistant",
    description="Menerima pesan pertanyaan mahasiswa, melakukan sensor PII otomatis, menginjeksi wewenang 7 biro UMB, memantulkan tone pengguna, dan mengembalikan jawaban Markdown terstruktur.",
)
async def send_chat_message(
    payload: ChatRequest,
    request: Request,
    response: Response,
) -> ChatResponse:
    client_ip = get_client_ip(request)

    # 1. Jalankan pemeriksaan Rate Limit
    check_rate_limit(client_ip)

    # 2. Sisipkan header status rate limit pada response
    remaining = max(0, RATE_LIMIT_MAX_REQUESTS - len(_ip_request_timestamps[client_ip]))
    response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT_MAX_REQUESTS)
    response.headers["X-RateLimit-Remaining"] = str(remaining)

    # 3. Proses pesan lewat ChatService
    try:
        chat_response = await chat_service.process_chat(payload)
        return chat_response
    except Exception as exc:
        logger.error(f"Gagal memproses pesan chat pada session {payload.session_id}: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Terjadi kendala pada pemrosesan asisten AI. Silakan coba beberapa saat lagi.",
        )


@router.get(
    "/starters",
    response_model=ChatStartersResponse,
    status_code=status.HTTP_200_OK,
    summary="Daftar Pertanyaan Pemantik (Starter Chips)",
    description="Mengembalikan 4 pertanyaan pemantik terpopuler untuk ditampilkan pada widget landing page.",
)
def get_chat_starters() -> ChatStartersResponse:
    return chat_service.get_starters()


@router.post(
    "/feedback",
    status_code=status.HTTP_200_OK,
    summary="Kirim Umpan Balik Jawaban Chatbot",
    description="Menerima rating kepuasan pengguna (+1 suka / -1 tidak suka) untuk evaluasi performa model tanpa menyimpan PII.",
)
def submit_chat_feedback(payload: ChatFeedbackRequest):
    # E-30: isi `comment` adalah teks bebas mahasiswa dan bisa memuat PII.
    # Cukup catat metadata: ada/tidaknya komentar + panjangnya.
    logger.info(
        "Chat Telemetry Feedback: session=%s index=%s rating=%s comment_present=%s comment_len=%s",
        payload.session_id,
        payload.message_index,
        payload.rating,
        bool(payload.comment),
        len(payload.comment or ""),
    )
    return {
        "status": "success",
        "message": "Terima kasih atas umpan balik Anda untuk peningkatan layanan KARMA AI.",
    }
