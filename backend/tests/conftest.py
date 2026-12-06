"""Konfigurasi global tes KARMA (E-28 + E-31).

Isi:
1. **Isolasi rahasia.** Sejak E-28 tidak ada default `JWT_SECRET` /
   `CONTACT_ENCRYPTION_KEY` di kode dan `Settings` menolak kunci yang pernah
   bocor. Tes tidak boleh bergantung pada `.env` mesin developer, jadi di sini
   dipasang kunci **khusus tes** lewat environment.
2. **Guard database.** Tes tidak boleh menyentuh database `karma` (produksi).
   Bila `DATABASE_URL` tidak berakhiran `_test`, seluruh sesi pytest dihentikan
   dengan pesan jelas sebelum satu query pun berjalan.
3. **MockProvider bersama.** Satu provider LLM palsu untuk semua tes, sehingga
   tidak ada tes yang diam-diam memanggil API sungguhan (AGENTS.md aturan 10).
4. **Fixture DB transaksional.** Bila `DATABASE_URL` menunjuk `*_test` dan
   database dapat dijangkau, tes integrasi mendapat sesi nyata yang **di-rollback**
   setelah selesai. Bila DB tidak tersedia, fixture dilewati (skip) — bukan gagal —
   agar tes unit tetap bisa dijalankan di mesin mana pun.
"""
import os

import pytest

# ---------------------------------------------------------------- 1. Rahasia tes
# Nilai di bawah HANYA dipakai proses tes; bukan kunci produksi, tidak dipakai
# menyimpan data apa pun yang nyata.
os.environ.setdefault("JWT_SECRET", "tes-karma-jwt-secret-" + "x" * 24)
os.environ.setdefault(
    "CONTACT_ENCRYPTION_KEY", "gqoY65wv3f56R4raCHhbekoVTfz9go0g2s_xS8Jzb54="
)
os.environ.setdefault("ENVIRONMENT", "test")

# Placeholder LLM: tes dilarang memanggil API sungguhan (AGENTS.md aturan 10).
os.environ.setdefault("LLM_PROVIDER", "mock")
os.environ.setdefault("LLM_FALLBACK_PROVIDER", "mock")
os.environ.pop("GEMINI_API_KEY", None)
os.environ.pop("OPENAI_API_KEY", None)
os.environ.pop("DEEPSEEK_API_KEY", None)

# ---------------------------------------------------------------- 2. Guard DB
_DB_URL = os.environ.get("DATABASE_URL", "")


def _pastikan_db_tes(db_url: str) -> None:
    """Tolak menjalankan tes terhadap database non-`_test`."""
    if not db_url:
        return  # tes unit tanpa DB tetap boleh (memakai MagicMock)
    nama = db_url.rsplit("/", 1)[-1].split("?", 1)[0]
    if not nama.endswith("_test"):
        raise RuntimeError(
            "TES DIBATALKAN: DATABASE_URL menunjuk database "
            f"'{nama}', bukan database tes. Tes KARMA hanya boleh berjalan pada "
            "database berakhiran '_test' (mis. karma_test). Perbaiki DATABASE_URL "
            "sebelum menjalankan pytest."
        )


_pastikan_db_tes(_DB_URL)


# ------------------------------------------------------- 3. MockProvider bersama
class MockLLMProvider:
    """Provider LLM palsu: deterministik, mencatat prompt, tanpa jaringan.

    Dipakai lintas tes agar tidak ada tes yang diam-diam memanggil Gemini/OpenAI.
    """

    def __init__(self, content: str | None = None):
        self.content = content or (
            '{"summary": "AC ruang kelas mati", "target_biro": "BSP", '
            '"priority": "Sedang", "sensitive": false, "confidence": 0.9, '
            '"issues": [{"category": "FAS", "detail": "AC mati", '
            '"evidence_span": "AC mati", "target_biro": "BSP"}]}'
        )
        self.calls = 0
        self.last_prompt: str | None = None
        self.last_system: str | None = None

    def generate(self, prompt: str, system_instruction: str = "", **kwargs):
        self.calls += 1
        self.last_prompt = prompt
        self.last_system = system_instruction
        from app.services.llm_provider import LLMResponse

        return LLMResponse(
            content=self.content,
            provider="mock",
            model_name="mock-model",
            latency_ms=1,
            tokens_in=len(prompt) // 4,
            tokens_out=len(self.content) // 4,
        )

    async def agenerate(self, prompt: str, system_instruction: str = "", **kwargs):
        return self.generate(prompt, system_instruction, **kwargs)


@pytest.fixture
def mock_llm_provider():
    """Fixture provider LLM palsu yang bisa diperiksa isi prompt-nya."""
    return MockLLMProvider()


# ------------------------------------------------- 4. Fixture DB transaksional
def _db_tersedia() -> bool:
    """True bila `DATABASE_URL` menunjuk `*_test` DAN benar-benar bisa dihubungi."""
    if not _DB_URL:
        return False
    nama = _DB_URL.rsplit("/", 1)[-1].split("?", 1)[0]
    if not nama.endswith("_test"):
        return False
    try:
        from sqlalchemy import create_engine, text

        eng = create_engine(_DB_URL, connect_args={"connect_timeout": 3})
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        eng.dispose()
        return True
    except Exception:
        return False


@pytest.fixture(scope="session")
def db_tersedia() -> bool:
    """True bila database `*_test` benar-benar dapat dijangkau."""
    return _db_tersedia()


@pytest.fixture
def db_transaksional(db_tersedia):
    """Sesi DB nyata yang selalu di-rollback (tes integrasi tidak mengotori DB).

    Dilewati bila database tes tidak tersedia — tes unit tetap berjalan.
    """
    if not db_tersedia:
        pytest.skip("Database *_test tidak tersedia; tes integrasi DB dilewati.")

    from app.db.session import SessionLocal

    sesi = SessionLocal()
    try:
        yield sesi
    finally:
        sesi.rollback()
        sesi.close()
