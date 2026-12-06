"""
Modul Rate Limiting & Pengendali Anggaran LLM Harian (app/core/rate_limiter.py)
Mengimplementasikan tugas T-43.1 (docs/14_ROADMAP_TASKS.md & docs/10_SECURITY_PRIVACY_ETHICS.md §2).

Fungsi Utama:
1. InMemoryRateLimiter: Sliding-window rate limiter per alamat IP berbasis in-memory thread-safe.
   - Endpoint Pengiriman Keluhan Mahasiswa (POST /api/complaints): Maks 10 req/menit
   - Endpoint Pelacakan Status Tiket (GET /api/complaints/{ticket}/status): Maks 30 req/menit
   - Endpoint Login Admin Biro (POST /api/auth/login): Maks 5 req/menit (Anti brute-force)
   - Endpoint Chatbot AI Assistant (POST /api/chat): Maks 15 req/menit
2. LLMBudgetTracker: Memantau dan membatasi total panggilan harian ke provider LLM (LLM_DAILY_LIMIT)
   demi mencegah pembengkakan biaya atau kehabisan kuota token secara tak terkendali.
"""

import logging
import threading
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from fastapi import HTTPException, Request, Response, status

from app.core.config import settings

logger = logging.getLogger(__name__)


def _ip_langsung(request: Request) -> str:
    """Alamat peer TCP sebenarnya (tanpa header apa pun)."""
    if request.client and request.client.host:
        return request.client.host
    return "127.0.0.1"


def _proxy_tepercaya(request: Request) -> bool:
    """True hanya bila peer TCP memang proxy yang dikonfigurasi."""
    proxy_tepercaya = getattr(settings, "TRUSTED_PROXIES", None) or []
    if not proxy_tepercaya:
        return False
    return _ip_langsung(request) in {p.strip() for p in proxy_tepercaya if p and p.strip()}


def get_client_ip(request: Request) -> str:
    """Mengekstrak IP klien yang TIDAK bisa dipalsukan.

    E-29 (temuan audit 2026-11-30): implementasi lama memakai entri **pertama**
    `X-Forwarded-For`, sehingga penyerang cukup mengirim header berbeda setiap
    permintaan untuk mendapatkan kuota baru tanpa batas (uji live: 8 login dengan
    XFF berbeda → semuanya 401, tidak satu pun kena 429).

    Aturan sekarang:
    1. Header `X-Forwarded-For` / `X-Real-IP` **diabaikan** bila peer TCP bukan
       proxy tepercaya (`TRUSTED_PROXIES` kosong = selalu diabaikan).
    2. Bila peer tepercaya, ambil entri dari **kanan** sejumlah `TRUSTED_PROXY_HOPS`.
       Entri paling kiri ditulis klien dan tidak pernah dipercaya.
    3. Nilai yang tidak berbentuk IP valid diabaikan (kembali ke IP peer).
    """
    ip_peer = _ip_langsung(request)

    if not _proxy_tepercaya(request):
        return ip_peer

    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        hops = max(1, int(getattr(settings, "TRUSTED_PROXY_HOPS", 1) or 1))
        bagian = [b.strip() for b in forwarded_for.split(",") if b.strip()]
        # -1 = entri paling kanan (ditambahkan proxy terdekat, paling dipercaya)
        idx = min(len(bagian), hops)  # jarak dari kanan
        if bagian:
            kandidat = bagian[-idx] if idx <= len(bagian) else bagian[0]
            if _ip_valid(kandidat):
                return kandidat

    real_ip = request.headers.get("X-Real-IP")
    if real_ip and _ip_valid(real_ip.strip()):
        return real_ip.strip()

    return ip_peer


def _ip_valid(nilai: str) -> bool:
    """Validasi bentuk IP (IPv4/IPv6) tanpa dependensi tambahan."""
    import ipaddress

    try:
        ipaddress.ip_address(nilai)
        return True
    except ValueError:
        return False


class InMemoryRateLimiter:
    """
    Sliding window in-memory rate limiter per alamat IP.
    Thread-safe menggunakan threading.Lock.
    """

    def __init__(
        self,
        name: str,
        max_requests: int,
        window_seconds: int = 60,
        error_message: Optional[str] = None,
    ):
        self.name = name
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.error_message = (
            error_message
            or f"Terlalu banyak permintaan pada layanan {name}. Silakan tunggu beberapa saat."
        )
        self._lock = threading.Lock()
        self._ip_timestamps: Dict[str, List[float]] = defaultdict(list)

    def check(self, client_ip: str) -> Tuple[bool, int, int]:
        """
        Memeriksa kuota request IP klien dalam sliding window.
        Mengembalikan: (is_allowed, remaining_requests, retry_after_seconds)
        """
        now = time.time()
        cutoff = now - self.window_seconds

        with self._lock:
            # Bersihkan timestamp kadaluarsa
            valid_timestamps = [t for t in self._ip_timestamps[client_ip] if t > cutoff]
            self._ip_timestamps[client_ip] = valid_timestamps

            if len(valid_timestamps) >= self.max_requests:
                oldest_request = valid_timestamps[0]
                retry_after = max(1, int(self.window_seconds - (now - oldest_request)) + 1)
                return False, 0, retry_after

            # Catat request baru
            valid_timestamps.append(now)
            remaining = max(0, self.max_requests - len(valid_timestamps))
            return True, remaining, 0

    def check_key(self, key: str) -> Tuple[bool, int, int]:
        """Kuota berbasis kunci bebas (mis. `login:<email>`) — melengkapi kuota per IP."""
        return self.check(key)

    def reset(self) -> None:
        """Mengosongkan riwayat request (digunakan untuk pengujian/reset)."""
        with self._lock:
            self._ip_timestamps.clear()

    async def __call__(self, request: Request, response: Response) -> None:
        """FastAPI Dependency callable."""
        client_ip = get_client_ip(request)
        allowed, remaining, retry_after = self.check(client_ip)

        # Selalu suntikkan header telemetri rate limit
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)

        # Simpan ke request.state agar diteruskan oleh error handlers jika endpoint melempar HTTPException
        if not hasattr(request.state, "rate_limit_headers"):
            request.state.rate_limit_headers = {}
        request.state.rate_limit_headers["X-RateLimit-Limit"] = str(self.max_requests)
        request.state.rate_limit_headers["X-RateLimit-Remaining"] = str(remaining)

        if not allowed:
            logger.warning(
                f"[RateLimit: {self.name}] IP {client_ip} melampaui kuota ({self.max_requests} req/{self.window_seconds}s). "
                f"Retry-After: {retry_after}s"
            )
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=self.error_message,
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(self.max_requests),
                    "X-RateLimit-Remaining": "0",
                },
            )


# ==============================================================================
# INSTANSI RATE LIMITER RESMI SISTEM KARMA
# ==============================================================================

# 1. Kirim Keluhan Mahasiswa (Maks 10 pengiriman per menit per IP)
rate_limit_complaints = InMemoryRateLimiter(
    name="Kirim Aspirasi Mahasiswa",
    max_requests=10,
    window_seconds=60,
    error_message="Pengiriman aspirasi terlalu sering dalam waktu singkat. Demi menjaga ketertiban sistem kampus, silakan tunggu 1 menit sebelum mengirim kembali.",
)

# 2. Pelacakan Status Tiket (Maks 30 pengecekan per menit per IP)
rate_limit_status = InMemoryRateLimiter(
    name="Pelacakan Status Tiket",
    max_requests=30,
    window_seconds=60,
    error_message="Pengecekan status tiket terlalu sering. Silakan tunggu beberapa detik.",
)

# 3. Login Petugas Biro (Maks 5 percobaan per menit per IP - Anti Brute-force)
rate_limit_login = InMemoryRateLimiter(
    name="Login Admin Biro",
    max_requests=5,
    window_seconds=60,
    error_message="Terlalu banyak percobaan masuk gagal dari perangkat Anda. Demi keamanan akun biro kampus, silakan tunggu 1 menit.",
)

# 3b. E-29: kuota login per AKUN, agar brute-force tidak cukup dengan berganti IP.
rate_limit_login_account = InMemoryRateLimiter(
    name="Login Admin Biro (akun)",
    max_requests=8,
    window_seconds=300,
    error_message="Akun ini menerima terlalu banyak percobaan masuk. Silakan tunggu 5 menit sebelum mencoba lagi.",
)

# 4. Chatbot AI Assistant (Maks 15 pesan per menit per IP)
rate_limit_chat = InMemoryRateLimiter(
    name="Chatbot AI Assistant",
    max_requests=15,
    window_seconds=60,
    error_message="Terlalu banyak pesan dalam waktu singkat. Demi kenyamanan bersama, silakan tunggu beberapa detik sebelum bertanya kembali.",
)


# ==============================================================================
# PEMBATAS PANGGILAN HARIAN LLM (LLM_DAILY_LIMIT)
# ==============================================================================

class LLMBudgetTracker:
    """
    Pelacak dan pembatas kuota harian pemanggilan LLM eksternal (settings.LLM_DAILY_LIMIT).
    Mencegah tagihan bengkak dan kebocoran kuota token jika sistem diserang request massal.
    """

    def __init__(self, limit: Optional[int] = None):
        self.limit = limit or getattr(settings, "LLM_DAILY_LIMIT", 500)
        self._lock = threading.Lock()
        self._counts: Dict[str, int] = defaultdict(int)

    def _get_today_key(self) -> str:
        """Mengembalikan kunci tanggal UTC hari ini: 'YYYY-MM-DD'."""
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def can_call(self) -> bool:
        """Memeriksa apakah pemanggilan LLM masih dalam batas kuota harian."""
        key = self._get_today_key()
        with self._lock:
            current_usage = self._counts[key]
            return current_usage < self.limit

    def record_call(self) -> int:
        """Mencatat 1 pemanggilan LLM nyata yang berhasil dilakukan."""
        key = self._get_today_key()
        with self._lock:
            self._counts[key] += 1
            usage = self._counts[key]
            if usage >= self.limit:
                logger.warning(
                    f"[LLMBudgetTracker] Kuota harian LLM tercapai ({usage}/{self.limit}) untuk tanggal {key}. "
                    "Pemanggilan LLM berikutnya akan dialihkan ke fallback lokal."
                )
            return usage

    def get_usage(self) -> Dict[str, int]:
        """Mengembalikan status penggunaan kuota hari ini."""
        key = self._get_today_key()
        with self._lock:
            usage = self._counts[key]
            return {
                "date": key,
                "used": usage,
                "limit": self.limit,
                "remaining": max(0, self.limit - usage),
            }

    def reset(self) -> None:
        """Mengosongkan riwayat panggilan (untuk keperluan testing)."""
        with self._lock:
            self._counts.clear()


llm_budget_tracker = LLMBudgetTracker()
