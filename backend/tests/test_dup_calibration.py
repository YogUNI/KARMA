"""Tes E-18: ambang duplikat terukur & backend embedding tidak diam-diam salah.

Mengunci:
1. Ambang duplikat berasal dari kalibrasi terukur (`dup_threshold_calibration.json`),
   bukan angka yang tidak pernah diuji.
2. Laporan kalibrasi memuat precision/recall/F1 per ambang + rekomendasi.
3. Backend embedding default tetap `hash` (tanpa dependensi baru), dan pemilihan
   backend `sentence-transformers` gagal dengan pesan jelas bila paketnya tidak
   ada — TIDAK diam-diam kembali ke hash.
4. Fallback hash hanya terjadi bila diminta eksplisit lewat env.
"""
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

LAPORAN = ROOT / "experiments" / "results" / "dup_threshold_calibration.json"


def test_laporan_kalibrasi_ada():
    assert LAPORAN.exists(), "Kalibrasi duplikat harus dijalankan & dilaporkan (E-18)"


def test_laporan_memuat_metrik_terukur():
    data = json.loads(LAPORAN.read_text(encoding="utf-8"))
    assert data["_provenance"]["status"] == "TERUKUR"
    sapuan = data["sapuan_ambang"]
    assert len(sapuan) >= 10, "Harus menyapu banyak ambang, bukan satu tebakan"
    for r in sapuan:
        assert set(r) >= {"ambang", "precision", "recall", "f1"}
    assert 0 <= data["ambang_terbaik"]["f1"] <= 1
    assert data["ambang_lama"]["terukur"] is False, (
        "Laporan harus jujur bahwa ambang 0,85/0,65 dulu tidak pernah diukur"
    )


def test_ambang_dipakai_sesuai_kalibrasi():
    """Config harus memakai ambang hasil kalibrasi, bukan angka lama."""
    from app.core.config import settings

    data = json.loads(LAPORAN.read_text(encoding="utf-8"))
    terbaik = data["ambang_terbaik"]["ambang"]
    assert abs(settings.DUP_THRESHOLD_HIGH - terbaik) < 1e-9, (
        f"DUP_THRESHOLD_HIGH={settings.DUP_THRESHOLD_HIGH} tidak sama dengan "
        f"ambang terukur {terbaik}"
    )


def test_ambang_terbaik_memenuhi_target():
    data = json.loads(LAPORAN.read_text(encoding="utf-8"))
    tb = data["ambang_terbaik"]
    assert tb["precision"] >= 0.85, f"Precision terlalu rendah: {tb['precision']}"
    assert tb["recall"] >= 0.85, f"Recall terlalu rendah: {tb['recall']}"


def test_backend_default_hash_tanpa_dependensi_baru():
    from app.core.config import settings

    assert settings.EMBEDDING_BACKEND == "hash", (
        "Default harus hash agar repo tetap jalan tanpa dependensi baru "
        "(Aturan Wajib #8)"
    )


def test_backend_st_gagal_jelas_tanpa_paket():
    """Memilih ST tanpa paket harus ERROR jelas, bukan diam-diam jadi hash.

    Pesan dari `load_st_model()` menyebut nama paket. Bila model stub diganti
    exception lain, pesan harus tetap dari lapisan yang menjelaskan konfigurasi.
    """
    from app.services import embeddings

    def _gagal(*_a, **_kw):
        raise RuntimeError(
            "EMBEDDING_BACKEND=sentence-transformers dipilih, tetapi paket "
            "`sentence-transformers` belum terpasang."
        )

    with patch.object(embeddings, "backend_aktif", return_value="sentence-transformers"):
        with patch.object(embeddings, "load_st_model", side_effect=_gagal):
            with pytest.raises(RuntimeError) as exc:
                embeddings.compute_text_embedding_semantik("AC mati di kelas")
    assert "sentence-transformers" in str(exc.value)


def test_backend_st_bisa_fallback_eksplisit(monkeypatch):
    """Fallback hash hanya bila EMBEDDING_ALLOW_HASH_FALLBACK=true."""
    from app.services import embeddings

    monkeypatch.setenv("EMBEDDING_ALLOW_HASH_FALLBACK", "true")
    with patch.object(embeddings, "backend_aktif", return_value="sentence-transformers"):
        with patch.object(embeddings, "load_st_model", side_effect=RuntimeError("tidak ada")):
            vec = embeddings.compute_text_embedding_semantik("AC mati di kelas")
    assert len(vec) == 128


def test_embedding_hash_deterministik_dan_ternormalisasi():
    from app.services.embeddings import compute_text_embedding

    v1 = compute_text_embedding("AC di kelas D-202 mati total")
    v2 = compute_text_embedding("AC di kelas D-202 mati total")
    assert v1 == v2
    norm = sum(x * x for x in v1) ** 0.5
    assert abs(norm - 1.0) < 1e-3
