"""Utilitas bersama modul penelitian skripsi (ml/research).

ISOLASI (keputusan pemilik repo, 2026-12-06):
- Semua kode penelitian skripsi berada di `ml/research/`.
- Semua keluaran (JSON/grafik) ditulis ke `experiments/results/research/`.
- Modul ini TIDAK mengimpor `ml/eval/*` maupun `ml/calibration/*` agar eksperimen
  skripsi tidak pernah mengubah/mematahkan aplikasi KARMA (559 tes existing).

ATURAN WAJIB #1 dipertahankan: `data/splits/test_locked/` (dan nanti
`test_human_locked/`) tidak boleh dibaca kecuali `--final` diminta eksplisit.
Fungsi `assert_bukan_data_terkunci()` adalah penjaga tunggal untuk aturan itu.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parents[2]

# Semua keluaran penelitian (skripsi) -> folder terpisah dari aplikasi.
RESEARCH_OUT = ROOT / "experiments" / "results" / "research"

# Taksonomi 11 unit layanan (urutan tetap; dipakai untuk confusion matrix 11x11).
TAKSONOMI: list[str] = [
    "BAK",
    "BAP",
    "BIMA",
    "BKP",
    "BPM",
    "BSP",
    "BTI",
    "HUMAS",
    "PERPUS",
    "PPKS",
    "ULT",
]

# Nama folder yang isinya DILARANG dibaca tanpa --final.
FOLDER_TERKUNCI = ("test_locked", "test_human_locked")


class DataTerkunciError(RuntimeError):
    """Dilempar bila ada upaya membaca data uji terkunci tanpa izin eksplisit."""


def assert_bukan_data_terkunci(path: str | Path, final: bool = False) -> None:
    """Penjaga Aturan Wajib #1.

    Parameter
    ---------
    path : berkas yang akan dibaca
    final : True HANYA bila pemilik repo meminta eksplisit di chat.

    Melempar `DataTerkunciError` bila `path` berada di folder terkunci dan
    `final` bukan True.
    """
    p = Path(path)
    # Cek setiap komponen path (aman untuk berkas yang belum ada).
    bagian = [b.lower() for b in p.parts]
    terkunci = any(f in bagian for f in FOLDER_TERKUNCI)
    if terkunci and not final:
        raise DataTerkunciError(
            f"{p} berada di folder data terkunci. Membacanya hanya boleh dengan "
            "izin eksplisit pemilik repo (flag --final). Aturan Wajib #1."
        )


def sha256_berkas(path: str | Path) -> str:
    """SHA-256 isi berkas (untuk mencatat integritas dataset/split)."""
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def simpan_json(obj: Any, nama: str, out_dir: Path | None = None) -> Path:
    """Tulis JSON ke `experiments/results/research/` (dibuat bila belum ada)."""
    target = Path(out_dir) if out_dir else RESEARCH_OUT
    target.mkdir(parents=True, exist_ok=True)
    path = target / nama
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def expected_calibration_error(
    confidence: Sequence[float], correct: Sequence[bool | int], n_bins: int = 15
) -> float:
    """ECE dengan binning seragam atas confidence (default 15 bin).

    Diimplementasikan lokal (bukan impor dari ml/eval) agar modul penelitian
    tetap terisolasi dari kode aplikasi.
    """
    conf = np.asarray(confidence, dtype=float)
    ok = np.asarray(correct, dtype=float)
    if conf.size == 0:
        return 0.0
    if conf.size != ok.size:
        raise ValueError("Panjang confidence dan correct harus sama.")

    edges = np.linspace(0.0, 1.0, n_bins + 1)
    total = conf.size
    ece = 0.0
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        mask = (conf >= lo) & (conf < hi) if i < n_bins - 1 else (conf >= lo) & (conf <= hi)
        n_bin = int(mask.sum())
        if n_bin == 0:
            continue
        akurasi_bin = float(ok[mask].mean())
        keyakinan_bin = float(conf[mask].mean())
        ece += (n_bin / total) * abs(akurasi_bin - keyakinan_bin)
    return round(float(ece), 6)


def high_confidence_error(
    confidence: Sequence[float], correct: Sequence[bool | int], ambang: float = 0.90
) -> int:
    """Jumlah prediksi SALAH dengan keyakinan > ambang (mis. > 0,90)."""
    conf = np.asarray(confidence, dtype=float)
    ok = np.asarray(correct, dtype=bool)
    return int(((~ok) & (conf > ambang)).sum())


def profil_dataset(source: Iterable[str]) -> dict[str, int]:
    """Hitung distribusi kolom `source` (jujur: template vs synthetic vs real)."""
    hasil: dict[str, int] = {}
    for s in source:
        kunci = str(s) if s is not None else "tanpa_sumber"
        hasil[kunci] = hasil.get(kunci, 0) + 1
    return hasil
