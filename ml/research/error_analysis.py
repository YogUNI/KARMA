"""Error Analysis (Tabel 3.11 #9 v3.docx) — kandidat kualitatif pasca-evaluasi final.

Mengelompokkan kesalahan prediksi untuk bahan analisis akar kesalahan:
  1. irisan unit (pasangan confusion paling sering),
  2. PPKS False Negative (kasus kritis, wajib ditinjau manusia),
  3. high-confidence error > 0,90 (sebelum/sesudah kalibrasi),
  4. multi-topik & slang (indikator metadata: `secondary_topics` non-kosong).

Keluaran sengaja TANPA teks mentah — hanya teks tersamar bila diminta, agar
hasil boleh masuk repo tanpa PII.
"""
from __future__ import annotations

from typing import Any, Sequence

import numpy as np

from ml.research.common import TAKSONOMI

AMBANG_HCE_DEFAULT = 0.90


def kandidat_error_analysis(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    proba: np.ndarray,
    secondary_topics: Sequence[str] | None = None,
    teks_masked: Sequence[str] | None = None,
    respondent_id: Sequence[str] | None = None,
    top_n: int = 10,
    ambang_hce: float = AMBANG_HCE_DEFAULT,
) -> dict[str, Any]:
    """Kumpulkan kandidat error terstruktur (Tabel 3.11 #9).

    `proba` : matriks N x len(TAKSONOMI) (kolom mengikuti TAKSONOMI).
    `teks_masked` / `respondent_id` opsional; bila `teks_masked` diberikan,
    contoh tiap kelompok memuat teks TERSAMAR (bukan mentah).
    """
    y_true = [str(t) for t in y_true]
    y_pred = [str(p) for p in y_pred]
    proba = np.asarray(proba, dtype=float)
    n = len(y_true)
    if proba.shape != (n, len(TAKSONOMI)):
        raise ValueError(
            f"proba harus berbentuk ({n} x {len(TAKSONOMI)}), dapat {proba.shape}"
        )
    for nama, lajur in (
        ("secondary_topics", secondary_topics),
        ("teks_masked", teks_masked),
        ("respondent_id", respondent_id),
    ):
        if lajur is not None and len(lajur) != n:
            raise ValueError(f"panjang {nama} ({len(lajur)}) != {n}")

    benar = np.asarray([p == t for p, t in zip(y_pred, y_true)])
    conf = proba.max(axis=1)

    def _catatan(i: int) -> dict[str, Any]:
        item: dict[str, Any] = {
            "y_true": y_true[i],
            "y_pred": y_pred[i],
            "conf": round(float(conf[i]), 6),
            "correct": bool(benar[i]),
        }
        if respondent_id is not None:
            item["respondent_id"] = str(respondent_id[i])
        if teks_masked is not None:
            item["text_masked"] = str(teks_masked[i])
        if secondary_topics is not None:
            item["secondary_topics"] = str(secondary_topics[i])
        return item

    # 1. Pasangan confusion paling sering (irisan unit)
    hitung: dict[tuple[str, str], int] = {}
    for i in np.where(~benar)[0]:
        pasangan = (y_true[i], y_pred[i])
        hitung[pasangan] = hitung.get(pasangan, 0) + 1
    pasangan_urut = sorted(hitung.items(), key=lambda kv: (-kv[1], kv))
    irisan_unit = [
        {"y_true": k[0], "y_pred": k[1], "n": v} for k, v in pasangan_urut[:top_n]
    ]

    # 2. PPKS False Negative
    ppks_fn = [int(i) for i in range(n) if y_true[i] == "PPKS" and y_pred[i] != "PPKS"]
    ppks_fn_contoh = [_catatan(i) for i in ppks_fn[:top_n]]

    # 3. High-confidence error > ambang
    hce = [int(i) for i in np.where((~benar) & (conf > ambang_hce))[0]]
    hce_terurut = sorted(hce, key=lambda i: -conf[i])
    high_confidence_error = {
        "ambang": ambang_hce,
        "n": len(hce),
        "contoh": [_catatan(i) for i in hce_terurut[:top_n]],
    }

    # 4. Multi-topik (indikator: secondary_topics terisi di antara yang salah)
    multi_topik_n = 0
    if secondary_topics is not None:
        multi_topik_n = sum(
            1 for i in range(n) if (~benar)[i] and str(secondary_topics[i]).strip()
        )

    return {
        "n": n,
        "n_salah": int((~benar).sum()),
        "accuracy": round(float(benar.mean()), 6) if n else None,
        "irisan_unit_top": irisan_unit,
        "ppks_false_negative": {
            "n": len(ppks_fn),
            "contoh": ppks_fn_contoh,
        },
        "high_confidence_error": high_confidence_error,
        "salah_dengan_secondary_topics": multi_topik_n,
        "catatan": (
            "Kategori kualitatif final (leksikal, irisan unit, slang, multi-topik, "
            "PPKS) ditetapkan manual oleh penelitinya; di sini disiapkan kandidat "
            "berdasarkan pola kuantitatif (Tabel 3.11 #9)."
        ),
    }
