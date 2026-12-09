"""S4 — Temperature Scaling + Risk–Coverage + ABSTAIN + PPKS Guard (TAHAP 3).

Sesuai proposal (S4):
  1. Optimasi skalar suhu `T* > 0` yang meminimalkan NLL SEJATI dari LOGITS pada
     **validation set manusia**. Menolak jelas bila sumber validation sintetis
     (`source=template_generated`/`synthetic`) — kalibrasi pada data template tidak
     sah untuk mengukur overconfidence pada bahasa manusia.
  2. Kurva Risk–Coverage di val manusia, pemilihan ambang `τ`, dan pembekuan
     `(model, T*, τ)` ke `experiments/results/research/s4_frozen_config.json` + hash.
  3. `predict_with_abstain()` dengan aturan wajib:
        PPKS (apa pun confidence-nya):
            predicted_biro="PPKS", action="HUMAN_REVIEW_PPKS",
            auto_route=False, needs_human_review=True
        non-PPKS & max(p̂) <  τ  -> action="ABSTAIN", auto_route=False,
                                   needs_human_review=True
        non-PPKS & max(p̂) >= τ  -> action="ROUTE",   auto_route=True,
                                   needs_human_review=False

Kenapa PPKS TIDAK di-override menjadi "abstain biasa": satgas tetap harus melihat
tiketnya (prioritas), dan metrik `ppks_recall` membutuhkan `predicted_biro="PPKS"`.
Yang dilarang adalah ROUTING OTOMATIS tanpa manusia.

Isolasi: modul ini hanya bergantung pada `ml/research/common.py` + numpy/scipy.
Tidak menyentuh `ml/eval/*`, `ml/calibration/*`, maupun data terkunci.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from ml.research.common import TAKSONOMI, RESEARCH_OUT, profil_dataset, simpan_json

# Aksi keputusan yang mungkin
AKSI_ROUTE = "ROUTE"
AKSI_ABSTAIN = "ABSTAIN"
AKSI_HUMAN_REVIEW_PPKS = "HUMAN_REVIEW_PPKS"

SUMBER_SINTETIS = ("template_generated", "synthetic")


class ValidasiSintetisError(RuntimeError):
    """Dilempar bila kalibrasi/τ diminta dari data sintetis (tidak sah untuk S4)."""


# --------------------------------------------------------------------- suhu
def softmax(logits: np.ndarray) -> np.ndarray:
    """Softmax numerik-stabil atas sumbu kelas."""
    z = np.asarray(logits, dtype=float)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def nll_dari_logits(logits: np.ndarray, y_idx: np.ndarray, temperature: float = 1.0) -> float:
    """NLL multi-class sejati dari LOGITS dengan suhu T (p = softmax(z/T))."""
    if temperature <= 0:
        raise ValueError(f"temperature harus > 0, dapat {temperature}")
    proba = softmax(np.asarray(logits, dtype=float) / temperature)
    p_target = np.clip(proba[np.arange(len(y_idx)), np.asarray(y_idx, dtype=int)], 1e-12, 1.0)
    return float(-np.mean(np.log(p_target)))


def idx_label(y: Sequence[str]) -> np.ndarray:
    """Indeks label pada urutan TAKSONOMI.

    Melempar `ValueError` bila ada label di luar `TAKSONOMI` — TIDAK fallback
    diam-diam ke indeks 0 (itu akan menghitung NLL terhadap kelas yang salah,
    mis. setiap label asing dianggap BAK).
    """
    y = [str(v) for v in y]
    asing = sorted({v for v in y if v not in TAKSONOMI})
    if asing:
        raise ValueError(
            f"Label di luar TAKSONOMI: {asing}. Label yang sah: {TAKSONOMI}"
        )
    return np.asarray([TAKSONOMI.index(v) for v in y], dtype=int)


def cari_temperature(
    logits: np.ndarray,
    y_true: Sequence[str],
    grid: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Cari `T* > 0` yang meminimalkan NLL pada data validasi (grid search).

    Grid cukup rapat di rentang yang relevan (0,2–5,0). Pencarian grid dipilih
    (bukan optimasi gradien) agar hasil deterministik & mudah diaudit.
    """
    y_idx = idx_label(y_true)
    if len(y_idx) == 0:
        raise ValueError("Data validasi kosong.")
    if logits.shape[0] != len(y_idx):
        raise ValueError(f"Jumlah logits ({logits.shape[0]}) != jumlah label ({len(y_idx)})")

    kandidat = list(grid) if grid is not None else [round(0.2 + 0.05 * i, 2) for i in range(97)]
    skor = [(t, nll_dari_logits(logits, y_idx, t)) for t in kandidat]
    terbaik_t, terbaik_nll = min(skor, key=lambda pas: (pas[1], pas[0]))
    nll_t1 = nll_dari_logits(logits, y_idx, 1.0)

    return {
        "T": float(terbaik_t),
        "nll_terkalibrasi": round(float(terbaik_nll), 6),
        "nll_t1": round(float(nll_t1), 6),
        "perbaikan_nll": round(float(nll_t1 - terbaik_nll), 6),
        "n_kandidat": len(kandidat),
        "n_val": int(len(y_idx)),
    }


# ---------------------------------------------------------- risk–coverage
def kurva_risk_coverage(
    proba: np.ndarray, y_true: Sequence[str], n_titik: int = 21
) -> dict[str, Any]:
    """Kurva `Coverage(τ)` dan `Risk(τ)` pada grid ambang τ.

    Definisi (standar selective prediction):
        diterima = {i : max(p_i) >= τ}
        Coverage(τ) = |diterima| / N
        Risk(τ)     = 1 - akurasi pada himpunan diterima
    τ diambil dari kuantil confidence agar kurvanya merata.
    """
    proba = np.asarray(proba, dtype=float)
    y_true = [str(v) for v in y_true]
    if proba.shape[0] == 0:
        raise ValueError("Data kosong.")
    conf = proba.max(axis=1)
    pred = np.asarray([TAKSONOMI[i] for i in proba.argmax(axis=1)])

    kandidat = np.unique(np.round(np.quantile(conf, np.linspace(0, 1, n_titik)), 4))
    titik = []
    for tau in kandidat:
        mask = conf >= tau
        n_acc = int(mask.sum())
        if n_acc == 0:
            titik.append({"tau": float(tau), "coverage": 0.0, "risk": None, "n": 0})
            continue
        benar = sum(1 for p, t in zip(pred[mask], [y for y, m in zip(y_true, mask) if m]) if p == t)
        titik.append(
            {
                "tau": float(tau),
                "coverage": round(n_acc / len(y_true), 6),
                "risk": round(1.0 - benar / n_acc, 6),
                "n": n_acc,
            }
        )
    return {"titik": titik, "n_val": len(y_true)}


def pilih_tau(
    kurva: dict[str, Any],
    min_coverage: float = 0.60,
    min_akurasi: float | None = None,
) -> dict[str, Any]:
    """Pilih τ: coverage layak & risk terendah.

    Aturan: di antara titik dengan `coverage >= min_coverage`, ambil risk
    terkecil; tie-break τ terendah (coverage lebih besar = lebih banyak tiket
    terlayani otomatis). Bila tidak ada yang memenuhi, ambil risk terendah
    keseluruhan dan beri catatan.
    """
    titik = [t for t in kurva.get("titik", []) if t["risk"] is not None]
    if not titik:
        raise ValueError("Kurva risk-coverage kosong; tidak bisa memilih τ.")

    layak = [t for t in titik if t["coverage"] >= min_coverage]
    catatan = ""
    kandidat = layak
    if not kandidat:
        kandidat = titik
        catatan = (
            f"Tidak ada τ dengan coverage >= {min_coverage}; dipilih risk terendah "
            "keseluruhan (coverage bisa sangat kecil)."
        )

    if min_akurasi is not None:
        cukup = [t for t in kandidat if (1.0 - t["risk"]) >= min_akurasi]
        if cukup:
            kandidat = cukup

    terbaik = sorted(kandidat, key=lambda t: (t["risk"], -t["coverage"], t["tau"]))[0]
    return {
        "tau": terbaik["tau"],
        "coverage": terbaik["coverage"],
        "risk": terbaik["risk"],
        "akurasi_diterima": round(1.0 - terbaik["risk"], 6),
        "catatan": catatan,
    }


# --------------------------------------------------------------- pembekuan
def hash_config(obj: Any) -> str:
    """SHA-256 deterministik dari konfigurasi beku."""
    payload = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def bekukan_config(
    model_info: dict[str, Any],
    temperature: dict[str, Any],
    ambang: dict[str, Any],
    profil_val: dict[str, int],
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Tulis `s4_frozen_config.json` + hash; kembalikan isinya."""
    isi = {
        "_provenance": {
            "status": "S4_FROZEN",
            "diukur": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "catatan": (
                "Model, T*, dan τ DIBEKUKAN sebelum evaluasi final. Setelah dibekukan, "
                "mengubah salah satunya membatalkan hasil final."
            ),
            "profil_val": profil_val,
            "sumber_val": "validation set manusia (source=real)",
        },
        "model": model_info,
        "temperature": temperature,
        "threshold": ambang,
    }
    isi["config_hash"] = hash_config(isi)
    simpan_json(isi, "s4_frozen_config.json", out_dir=out_dir)
    return isi


def muat_config(out_dir: Path | None = None) -> dict[str, Any]:
    """Baca kembali konfigurasi beku & verifikasi hash-nya utuh."""
    base = Path(out_dir) if out_dir else RESEARCH_OUT
    path = base / "s4_frozen_config.json"
    if not path.exists():
        raise FileNotFoundError(f"Konfigurasi beku belum ada: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    tercatat = data.pop("config_hash", None)
    if tercatat != hash_config(data):
        raise ValueError(
            "Hash konfigurasi S4 TIDAK cocok — konfigurasi diubah setelah dibekukan. "
            "Hasil final yang memakai konfigurasi ini tidak sah."
        )
    data["config_hash"] = tercatat
    return data


# ------------------------------------------------------- prediksi + ABSTAIN
@dataclass
class Keputusan:
    """Satu keputusan triase untuk satu teks."""

    predicted_biro: str
    confidence: float
    action: str
    auto_route: bool
    needs_human_review: bool
    proba: list[float] | None = None

    def to_dict(self) -> dict[str, Any]:
        d = {
            "predicted_biro": self.predicted_biro,
            "confidence": round(float(self.confidence), 6),
            "action": self.action,
            "auto_route": self.auto_route,
            "needs_human_review": self.needs_human_review,
        }
        if self.proba is not None:
            d["proba"] = [round(float(v), 6) for v in self.proba]
        return d


def putuskan(
    proba: Sequence[float], tau: float, biro_ppks: str = "PPKS"
) -> Keputusan:
    """Terapkan aturan keputusan wajib S4 untuk satu baris probabilitas.

    Urutan aturan SANGAT penting: PPKS diperiksa LEBIH DULU, sehingga confidence
    tinggi tidak pernah membuat tiket PPKS dirutekan otomatis.
    """
    proba_arr = np.asarray(proba, dtype=float)
    if proba_arr.ndim != 1 or len(proba_arr) != len(TAKSONOMI):
        raise ValueError(
            f"proba harus vektor 1D panjang {len(TAKSONOMI)} (urutan TAKSONOMI), "
            f"dapat bentuk {proba_arr.shape}"
        )
    idx = int(proba_arr.argmax())
    biro = TAKSONOMI[idx] if idx < len(TAKSONOMI) else "?"
    conf = float(proba_arr[idx])

    if biro == biro_ppks:
        return Keputusan(
            predicted_biro=biro,
            confidence=conf,
            action=AKSI_HUMAN_REVIEW_PPKS,
            auto_route=False,
            needs_human_review=True,
            proba=proba_arr,
        )
    if conf < tau:
        return Keputusan(
            predicted_biro=biro,
            confidence=conf,
            action=AKSI_ABSTAIN,
            auto_route=False,
            needs_human_review=True,
            proba=proba_arr,
        )
    return Keputusan(
        predicted_biro=biro,
        confidence=conf,
        action=AKSI_ROUTE,
        auto_route=True,
        needs_human_review=False,
        proba=proba_arr,
    )


def predict_with_abstain(
    logits: np.ndarray,
    temperature: float,
    tau: float,
    biro_ppks: str = "PPKS",
) -> list[dict[str, Any]]:
    """Terapkan S4 pada LOGITS mentah -> daftar keputusan (dict).

    Logits dibagi `temperature` sebelum softmax (Temperature Scaling).
    """
    if temperature <= 0:
        raise ValueError(f"temperature harus > 0, dapat {temperature}")
    proba = softmax(np.asarray(logits, dtype=float) / temperature)
    return [putuskan(row, tau, biro_ppks=biro_ppks).to_dict() for row in proba]


def ringkas_keputusan(keputusan: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Rekap jumlah ROUTE / ABSTAIN / HUMAN_REVIEW_PPKS + coverage parsial."""
    total = len(keputusan)
    if total == 0:
        return {"n": 0}
    hitung = {AKSI_ROUTE: 0, AKSI_ABSTAIN: 0, AKSI_HUMAN_REVIEW_PPKS: 0}
    for k in keputusan:
        hitung[k["action"]] = hitung.get(k["action"], 0) + 1
    return {
        "n": total,
        **{k.lower(): v for k, v in hitung.items()},
        "coverage_auto": round(hitung[AKSI_ROUTE] / total, 6),
        "perlu_manusia": hitung[AKSI_ABSTAIN] + hitung[AKSI_HUMAN_REVIEW_PPKS],
    }


# --------------------------------------------------- penjaga data sintetis
def pastikan_val_manusia(
    source: Sequence[str], izinkan_sintetis: bool = False
) -> dict[str, int]:
    """Tolak kalibrasi/τ dari data sintetis (kecuali untuk unit test eksplisit).

    Kalibrasi pada `template_generated` tidak sah: overconfidence pada template
    berbeda sifatnya dengan overconfidence pada bahasa manusia.
    """
    profil = profil_dataset(source)
    ada_sintetis = any(profil.get(s, 0) > 0 for s in SUMBER_SINTETIS)
    if ada_sintetis and not izinkan_sintetis:
        raise ValidasiSintetisError(
            "Validation set berisi data SINTETIS "
            f"{ {k: v for k, v in profil.items() if k in SUMBER_SINTETIS} }. "
            "S4 (Temperature Scaling & Risk–Coverage) WAJIB dihitung pada validation set "
            "manusia (source=real). Jalankan TAHAP 0 lebih dulu; gunakan "
            "izinkan_sintetis=True HANYA untuk unit test."
        )
    return profil
