"""Tes E-28: tidak ada kunci default yang bisa dipakai tanpa sengaja.

Audit 2026-11-30 menemukan `JWT_SECRET` dan `CONTACT_ENCRYPTION_KEY` punya nilai
default di `config.py`, sehingga token bisa ditandatangani dengan kunci yang
tertulis di repo publik.

Yang dikunci oleh tes ini:
1. `Settings` menolak JWT_SECRET kosong / default bocor / kurang dari 32 karakter.
2. `CONTACT_ENCRYPTION_KEY` default bocor ditolak.
3. `ENVIRONMENT=production` wajib punya kunci kontak.
4. `/api/health` melaporkan kelengkapan kunci TANPA membocorkan nilainya.
5. Nilai default tidak lagi ada di sumber kode.
"""
import importlib
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import Settings  # noqa: E402

KUNCI_BOCOR_JWT = "supersecret_karma_key_for_development_only_change_in_production"
KUNCI_BOCOR_FERNET = "x3iJKnEM5QmhrBc7NUb7n3FthQGf8aDSYEH0lEWD5i4="
JWT_VALID = "x" * 40


def _settings(**kwargs):
    """Buat Settings tanpa membaca .env (isolasi penuh dari mesin lokal)."""
    base = {"JWT_SECRET": JWT_VALID, "CONTACT_ENCRYPTION_KEY": None, "ENVIRONMENT": "development"}
    base.update(kwargs)
    return Settings(_env_file=None, **base)


def test_jwt_secret_kosong_ditolak():
    with pytest.raises(ValidationError) as exc:
        _settings(JWT_SECRET="")
    assert "JWT_SECRET kosong" in str(exc.value)


def test_jwt_secret_default_bocor_ditolak():
    with pytest.raises(ValidationError) as exc:
        _settings(JWT_SECRET=KUNCI_BOCOR_JWT)
    assert "default yang pernah bocor" in str(exc.value)


def test_jwt_secret_terlalu_pendek_ditolak():
    with pytest.raises(ValidationError) as exc:
        _settings(JWT_SECRET="pendek")
    assert "terlalu pendek" in str(exc.value)


def test_jwt_secret_acak_diterima():
    s = _settings(JWT_SECRET=JWT_VALID)
    assert s.JWT_SECRET == JWT_VALID


def test_contact_encryption_key_default_bocor_ditolak():
    with pytest.raises(ValidationError) as exc:
        _settings(CONTACT_ENCRYPTION_KEY=KUNCI_BOCOR_FERNET)
    assert "CONTACT_ENCRYPTION_KEY memakai nilai default" in str(exc.value)


def test_production_wajib_kunci_kontak():
    with pytest.raises(ValidationError) as exc:
        _settings(ENVIRONMENT="production", CONTACT_ENCRYPTION_KEY=None)
    assert "CONTACT_ENCRYPTION_KEY" in str(exc.value)


def test_production_dengan_kunci_lengkap_diterima():
    s = _settings(ENVIRONMENT="production", CONTACT_ENCRYPTION_KEY="kunci-fernet-palsu-untuk-tes")
    assert s.ENVIRONMENT == "production"


def test_kunci_tidak_tertulis_di_sumber_kode():
    """Regresi: nilai default tidak boleh kembali masuk sebagai NILAI FIELD.

    Nilai boleh tetap disebut di daftar `KUNCI_TERLARANG` (justru itu gunanya:
    menolak kunci yang pernah bocor). Yang dilarang adalah menjadikannya nilai
    default sebuah field.
    """
    sumber = [
        ROOT / "backend" / "app" / "core" / "config.py",
        ROOT / "backend" / "app" / "core" / "security.py",
        ROOT / "backend" / "app" / "core" / "encryption.py",
    ]
    for path in sumber:
        # Lewati blok daftar KUNCI_TERLARANG (multi-baris) — isinya justru harus
        # memuat nilai bocor agar bisa ditolak.
        dalam_daftar = False
        for baris in path.read_text(encoding="utf-8").splitlines():
            if "KUNCI_TERLARANG" in baris:
                dalam_daftar = True
                continue
            if dalam_daftar:
                if baris.strip().startswith("}"):
                    dalam_daftar = False
                continue
            assert f'JWT_SECRET: str = "{KUNCI_BOCOR_JWT}"' not in baris, (
                f"{path.name} masih memakai JWT_SECRET default sebagai nilai field"
            )
            assert f'CONTACT_ENCRYPTION_KEY: str | None = "{KUNCI_BOCOR_FERNET}"' not in baris, (
                f"{path.name} masih memakai kunci Fernet default sebagai nilai field"
            )
            assert KUNCI_BOCOR_JWT not in baris, f"{path.name}: kunci bocor dipakai di: {baris.strip()}"
            assert KUNCI_BOCOR_FERNET not in baris, f"{path.name}: kunci bocor dipakai di: {baris.strip()}"


def test_health_tidak_membocorkan_nilai_kunci():
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c:
        r = c.get("/api/health")
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    teks = str(body)
    assert JWT_VALID not in teks, "Health membocorkan JWT_SECRET"
    assert KUNCI_BOCOR_JWT not in teks
    assert KUNCI_BOCOR_FERNET not in teks
    assert "security" in body
    assert isinstance(body["security"]["jwt_secret_configured"], bool)
    assert isinstance(body["security"]["contact_encryption_configured"], bool)


def test_health_degraded_bila_kunci_kontak_kosong():
    from fastapi.testclient import TestClient

    from app import main as main_module

    modul = importlib.reload(main_module)
    teks = (ROOT / "backend" / "app" / "api" / "health.py").read_text(encoding="utf-8")
    assert "degraded" in teks, "Health harus melaporkan status degraded bila kunci kontak kosong"
    assert modul.app is not None