"""Akses masking PII untuk pipeline penelitian (TAHAP 0).

Prinsip: SATU SUMBER. Modul ini memuat `backend/app/services/masking.py` apa
adanya lewat jalur berkas (tanpa menyalin regex dan tanpa mengubah backend),
sehingga penyamaran di pipeline penelitian selalu identik dengan aplikasi.

Mengapa impor lewat jalur berkas, bukan `from app.services.masking import ...`:
- `ml/research/*` harus bisa dijalankan dari root repo maupun dari `backend/`
  tanpa bergantung pada `sys.path`/cwd tertentu;
- `app.services.masking` hanya bergantung pada stdlib (re/dataclasses/typing),
  jadi memuatnya tidak menarik konfigurasi backend yang membutuhkan rahasia.
"""
from __future__ import annotations

import hashlib
import importlib.util
import re
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]
MASKING_PATH = ROOT / "backend" / "app" / "services" / "masking.py"

_modul_masking: Any = None


def muat_modul_masking():
    """Muat `backend/app/services/masking.py` sebagai modul (cache proses)."""
    global _modul_masking
    if _modul_masking is not None:
        return _modul_masking
    if not MASKING_PATH.exists():
        raise ImportError(
            f"Modul masking kanonik tidak ditemukan di {MASKING_PATH}. "
            "Pipeline data primer membutuhkannya untuk penyamaran PII."
        )
    nama = "karma_masking_kanonik"
    if nama in sys.modules:
        _modul_masking = sys.modules[nama]
        return _modul_masking
    spec = importlib.util.spec_from_file_location(nama, MASKING_PATH)
    if spec is None or spec.loader is None:  # pragma: no cover - lingkungan rusak
        raise ImportError(f"Gagal memuat modul masking dari {MASKING_PATH}")
    modul = importlib.util.module_from_spec(spec)
    sys.modules[nama] = modul
    spec.loader.exec_module(modul)
    _modul_masking = modul
    return modul


def samarkan(teks: str) -> str:
    """Samarkan PII pada teks keluhan memakai masking kanonik backend."""
    if teks is None:
        return ""
    hasil = muat_modul_masking().mask_complaint(str(teks))
    return hasil.text_masked


def samarkan_detail(teks: str) -> dict[str, Any]:
    """Seperti `samarkan`, tetapi mengembalikan teks + statistik kategori."""
    hasil = muat_modul_masking().mask_complaint(str(teks or ""))
    return {"text_masked": hasil.text_masked, "stats": dict(hasil.stats)}


_WS = re.compile(r"\s+")


def normalisasi_teks(teks: str) -> str:
    """Normalisasi untuk deteksi duplikat (huruf kecil, spasi dirapatkan)."""
    return _WS.sub(" ", str(teks or "").strip().lower())


def hash_identitas(nilai: str, panjang: int = 16) -> str:
    """Hash anonim identitas responden (SHA-256, hex, dipotong `panjang`).

    Nilai asli TIDAK pernah disimpan. Normalisasi huruf kecil + strip agar
    variasi kapitalisasi spasi tidak menghasilkan id berbeda.
    """
    bersih = normalisasi_teks(nilai)
    if not bersih:
        raise ValueError("Identitas kosong; tidak bisa di-hash menjadi respondent_id.")
    return hashlib.sha256(bersih.encode("utf-8")).hexdigest()[:panjang]


def buat_respondent_id(identitas: str | None, cadangan: str, panjang: int = 16) -> str:
    """respondent_id stabil: hash identitas bila ada, jika tidak hash cadangan.

    `cadangan` dipakai untuk ekspor tanpa kolom identitas (mis. kuesioner anonim
    total): id tetap deterministik per baris (mis. dari indeks + teks tersamar).
    """
    sumber = identitas if identitas is not None and str(identitas).strip() else cadangan
    return hash_identitas(sumber, panjang=panjang)


Masker = Callable[[str], str]
