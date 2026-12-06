"""Konfigurasi global tes KARMA (E-28 + awal E-31).

Dua tugas:
1. **Isolasi rahasia.** Sejak E-28 tidak ada lagi default `JWT_SECRET` /
   `CONTACT_ENCRYPTION_KEY` di kode, dan `Settings` menolak kunci yang pernah
   bocor. Tes tidak boleh bergantung pada isi `.env` mesin developer, jadi di
   sini dipasang kunci **khusus tes** lewat environment (prioritas env di atas
   `.env` pada pydantic-settings).
2. **Guard database.** Tes tidak boleh menyentuh database `karma` (produksi).
   Bila `DATABASE_URL` tidak berakhiran `_test`, tes dihentikan dengan pesan jelas
   sebelum satu query pun dijalankan.
"""
import os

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
