"""Reliability diagram 15 bin (TAHAP 5 skripsi).

Menghasilkan:
1. Data bin terstruktur (JSON) — per bin: `lo`, `hi`, `count`, `acc`, `conf`,
   plus total `sum_count` (harus == N) dan ECE.
2. Grafik `.png` hitam-putih yang rapi (matplotlib, backend Agg) untuk laporan.

Fungsi murni atas (proba, label) yang diberikan — tidak membaca data dari
disk, jadi tidak mungkin menyentuh `test_locked/` maupun `test_human_locked/`.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import numpy as np

from ml.research.common import RESEARCH_OUT, expected_calibration_error, simpan_json

N_BINS_DEFAULT = 15


def hitung_bins(
    proba: np.ndarray,
    y_true: Sequence[str],
    y_pred: Sequence[str] | None = None,
    n_bins: int = N_BINS_DEFAULT,
) -> dict[str, Any]:
    """Hitung 15 bin reliability diagram.

    Definisi: confidence = max(proba) per baris; bin = potongan uniform [0,1]
    dengan lebar 1/n_bins (bin terakhir inklusif di kanan, konsisten dengan
    `expected_calibration_error` di common.py).
    """
    proba = np.asarray(proba, dtype=float)
    if proba.ndim != 2:
        raise ValueError(f"proba harus matriks 2D (N x K), dapat {proba.ndim}D")
    n = int(proba.shape[0])
    y_true = [str(v) for v in y_true]
    if len(y_true) != n:
        raise ValueError(f"Panjang y_true ({len(y_true)}) != baris proba ({n})")
    if y_pred is None:
        from ml.research.common import TAKSONOMI

        y_pred = [TAKSONOMI[i] if i < len(TAKSONOMI) else "?" for i in proba.argmax(axis=1)]
    else:
        y_pred = [str(v) for v in y_pred]
        if len(y_pred) != n:
            raise ValueError(f"Panjang y_pred ({len(y_pred)}) != baris proba ({n})")

    conf = proba.max(axis=1)
    benar = np.asarray([p == t for p, t in zip(y_pred, y_true)], dtype=bool)

    edges = np.linspace(0.0, 1.0, n_bins + 1)
    bins: list[dict[str, Any]] = []
    for i in range(n_bins):
        lo, hi = float(edges[i]), float(edges[i + 1])
        mask = (conf >= lo) & (conf < hi) if i < n_bins - 1 else (conf >= lo) & (conf <= hi)
        jumlah = int(mask.sum())
        bins.append(
            {
                "bin": i,
                "lo": round(lo, 6),
                "hi": round(hi, 6),
                "count": jumlah,
                "acc": round(float(benar[mask].mean()), 6) if jumlah else None,
                "conf": round(float(conf[mask].mean()), 6) if jumlah else None,
            }
        )

    return {
        "n": n,
        "n_bins": int(n_bins),
        "bins": bins,
        "sum_count": int(sum(b["count"] for b in bins)),
        "ece_15bin": expected_calibration_error(conf, benar, n_bins=n_bins),
    }


def simpan_diagram(
    bins: dict[str, Any],
    out_dir: Path | None = None,
    nama_json: str = "reliability_diagram.json",
) -> Path:
    """Simpan data bin ke JSON di `experiments/results/research/` (atau out_dir)."""
    return simpan_json(bins, nama_json, out_dir=out_dir)


def render_png(
    bins: dict[str, Any],
    path: str | Path,
    judul: str = "Reliability Diagram (15 bin)",
) -> Path:
    """Render reliability diagram hitam-putih ke PNG.

    Batang putih = akurasi per bin; batang abu-abu bergaris = gap (1 - akurasi),
    garis putus-putus = kalibrasi sempurna (y = x). Backend Agg agar tidak
    membutuhkan layar/GUI.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tujuan = Path(path)
    tujuan.parent.mkdir(parents=True, exist_ok=True)

    terisi = [b for b in bins.get("bins", []) if b.get("count")]
    n_bins = int(bins.get("n_bins", N_BINS_DEFAULT))

    fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=150)
    ax.plot([0.0, 1.0], [0.0, 1.0], linestyle="--", linewidth=1.0, color="0.45",
            label="Kalibrasi sempurna")

    if terisi:
        xs = [float(b["conf"]) for b in terisi]
        ys = [float(b["acc"]) for b in terisi]
        lebar = 0.9 / max(1, n_bins)
        ax.bar(xs, ys, width=lebar, color="white", edgecolor="black", linewidth=1.0,
               label="Akurasi per bin", zorder=2)
        ax.bar(xs, [1.0 - v for v in ys], bottom=ys, width=lebar, color="0.82",
               edgecolor="0.35", hatch="///", linewidth=0.8,
               label="Gap (1 - akurasi)", zorder=1)

    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.set_xlabel("Rata-rata keyakinan per bin")
    ax.set_ylabel("Akurasi")
    ax.set_title(judul, fontsize=10)
    ax.grid(True, color="0.92", linewidth=0.6, zorder=0)
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(tujuan, format="png")
    plt.close(fig)
    return tujuan


def diagram_lengkap(
    proba: np.ndarray,
    y_true: Sequence[str],
    out_dir: Path | None = None,
    y_pred: Sequence[str] | None = None,
    prefiks: str = "reliability_diagram",
    judul: str = "Reliability Diagram (15 bin)",
) -> dict[str, Any]:
    """Hitung bin, tulis JSON + PNG, kembalikan dict bin (plus path berkas)."""
    base = Path(out_dir) if out_dir else RESEARCH_OUT
    bins = hitung_bins(proba, y_true, y_pred=y_pred)
    json_path = simpan_diagram(bins, out_dir=base, nama_json=f"{prefiks}.json")
    png_path = render_png(bins, base / f"{prefiks}.png", judul=judul)
    return {**bins, "json_path": str(json_path), "png_path": str(png_path)}
