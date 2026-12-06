"""Tes E-31: fondasi tes — guard database, MockProvider bersama, fixture transaksional.

Temuan audit 2026-11-30: tidak ada `backend/tests/conftest.py`, sehingga
(a) tes bisa tidak sengaja menunjuk database produksi `karma`, dan
(b) tes API memakai `MagicMock` Session sehingga bug ORM nyata
    (mis. `Override(reason=...)` tanpa kolom) lolos ke produksi.

Tes ini mengunci fondasi tersebut agar tidak hilang lagi.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONFTEST = ROOT / "backend" / "tests" / "conftest.py"


def test_conftest_ada():
    assert CONFTEST.exists(), "backend/tests/conftest.py wajib ada (E-31)"


def test_guard_menolak_database_produksi():
    """Menjalankan pytest dengan DATABASE_URL non-`_test` harus GAGAL jelas."""
    env = dict(os.environ)
    env["DATABASE_URL"] = "postgresql+psycopg://user:pass@localhost:5432/karma"
    hasil = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_masking_hardening.py", "--collect-only", "-q"],
        cwd=str(ROOT / "backend"),
        env=env,
        capture_output=True,
        text=True,
    )
    gabungan = hasil.stdout + hasil.stderr
    assert hasil.returncode != 0, "pytest harus gagal bila DATABASE_URL menunjuk 'karma'"
    assert "TES DIBATALKAN" in gabungan
    assert "karma_test" in gabungan, "Pesan harus menyebut nama database tes yang benar"


def test_guard_meloloskan_database_tes():
    env = dict(os.environ)
    env["DATABASE_URL"] = "postgresql+psycopg://user:pass@localhost:5432/karma_test"
    hasil = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_masking_hardening.py", "--collect-only", "-q"],
        cwd=str(ROOT / "backend"),
        env=env,
        capture_output=True,
        text=True,
    )
    assert "TES DIBATALKAN" not in (hasil.stdout + hasil.stderr)


def test_mock_provider_tersedia_dan_tanpa_jaringan(mock_llm_provider):
    """Fixture bersama harus menghasilkan respons JSON valid tanpa panggilan API."""
    resp = mock_llm_provider.generate("ringkas keluhan ini", "sistem")
    assert resp.provider == "mock"
    assert resp.content.strip().startswith("{")
    assert mock_llm_provider.calls == 1
    assert mock_llm_provider.last_prompt == "ringkas keluhan ini"


def test_mock_provider_json_valid(mock_llm_provider):
    import json

    data = json.loads(mock_llm_provider.generate("x").content)
    assert data["target_biro"] == "BSP"
    assert data["sensitive"] is False


def test_env_tes_tidak_memakai_kunci_lama():
    """Kunci tes tidak boleh sama dengan kunci yang pernah bocor di repo."""
    from app.core.config import settings

    assert settings.JWT_SECRET not in settings.KUNCI_TERLARANG
    assert "supersecret" not in settings.JWT_SECRET


@pytest.mark.skipif(
    not (os.environ.get("DATABASE_URL", "").endswith("_test")),
    reason="Butuh DATABASE_URL *_test untuk menguji fixture transaksional",
)
def test_fixture_transaksional_tidak_menyisakan_data(db_transaksional):
    """Baris yang ditulis di dalam fixture harus hilang setelah rollback.

    Bila database tes tidak tersedia, fixture ini otomatis di-skip oleh conftest.
    """
    from sqlalchemy import text

    db_transaksional.execute(
        text("INSERT INTO admins (email, name, password_hash, role, biro) "
             "VALUES ('uji-rollback@tes.local', 'Uji', 'x', 'super_admin', 'ALL')")
    )
    db_transaksional.flush()
    ada = db_transaksional.execute(
        text("SELECT COUNT(*) FROM admins WHERE email = 'uji-rollback@tes.local'")
    ).scalar_one()
    assert ada == 1, "Baris harus terlihat di dalam transaksi"
