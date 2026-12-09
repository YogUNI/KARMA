"""Uji statistik perbandingan model (TAHAP 4 skripsi).

Dua uji yang diwajibkan proposal (§3.8 & Tabel 4.8):

1. **McNemar's Test** — membandingkan dua model pada set uji yang SAMA lewat
   kontingensi 2x2 prediksi benar/salah:
        b = A benar & B salah
        c = A salah & B benar
   Chi-square dengan koreksi kontinuitas: (|b-c| - 1)^2 / (b+c), df = 1.
   Exact binomial (dua sisi) dipakai bila b+c kecil (default <= 25) karena
   aproksimasi chi-square tidak sah untuk diskordan sedikit.

2. **Paired Bootstrap dengan CLUSTER RESAMPLING per `respondent_id`** — sesuai
   desain proposal: resampling pada TINGKAT RESPONDEN, bukan baris. Seluruh
   jawaban satu responden selalu ikut bersama dalam satu resample (data keluhan
   bisa lebih dari satu per responden; resampling per baris akan meremehkan
   varians dan membuat CI terlalu sempit).
   Menghasilkan selisih metrik, CI 95%, dan p-value dua sisi.

Semua fungsi murni (numpy/scipy/sklearn). Tidak membaca data apa pun dari disk,
sehingga tidak mungkin menyentuh `test_locked/` maupun `test_human_locked/`.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Sequence

import numpy as np

from ml.research.common import TAKSONOMI, simpan_json

ALPHA_DEFAULT = 0.05
N_RESAMPLES_DEFAULT = 2000
SEED_DEFAULT = 42
# b+c <= ambang ini -> pakai exact binomial (rekomendasi standar: 25).
AMBANG_EXACT_DEFAULT = 25


# ------------------------------------------------------------------ bantuan
def _validasi_panjang(**data: Sequence[Any] | None) -> int:
    """Pastikan semua larik yang diberikan berpanjang sama; kembalikan panjangnya."""
    panjang = {k: len(v) for k, v in data.items() if v is not None}
    if not panjang:
        raise ValueError("Tidak ada data yang diberikan.")
    nilai = set(panjang.values())
    if len(nilai) != 1:
        raise ValueError(f"Panjang larik tidak cocok: {panjang}")
    return nilai.pop()


def _binom_dua_sisi(b: int, c: int) -> float:
    """p-value exact dua sisi McNemar = 2 x P(X <= min(b,c)), X ~ Binom(b+c, 1/2)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    ekor = sum(math.comb(n, i) for i in range(k + 1)) / (2**n)
    return float(min(1.0, 2.0 * ekor))


def _skor(y_true: np.ndarray, y_pred: np.ndarray, metric: str | Callable) -> float:
    """Hitung metrik skalar (macro_f1 / accuracy / callable)."""
    from sklearn.metrics import accuracy_score, f1_score

    if callable(metric):
        return float(metric(y_true, y_pred))
    if metric == "macro_f1":
        return float(
            f1_score(y_true, y_pred, average="macro", labels=TAKSONOMI, zero_division=0)
        )
    if metric == "accuracy":
        return float(accuracy_score(y_true, y_pred))
    raise ValueError(f"metric harus 'macro_f1', 'accuracy', atau callable; dapat {metric!r}")


# ------------------------------------------------------------------ McNemar
def mcnemar(
    y_true: Sequence[str],
    pred_a: Sequence[str],
    pred_b: Sequence[str],
    exact: bool | None = None,
    continuity: bool = True,
    alpha: float = ALPHA_DEFAULT,
) -> dict[str, Any]:
    """McNemar's test antara dua model pada pasangan prediksi yang sama.

    Parameter
    ---------
    exact : True -> exact binomial; False -> chi-square; None -> otomatis
            (exact bila b+c <= 25).
    continuity : koreksi kontinuitas untuk chi-square (standar: True).
    """
    n = _validasi_panjang(y_true=y_true, pred_a=pred_a, pred_b=pred_b)
    if n == 0:
        raise ValueError("Data kosong; McNemar butuh minimal satu pasangan.")

    y = np.asarray([str(t) for t in y_true])
    a = np.asarray([str(p) for p in pred_a])
    b_ = np.asarray([str(p) for p in pred_b])

    benar_a = a == y
    benar_b = b_ == y
    b = int((benar_a & ~benar_b).sum())  # A benar, B salah
    c = int((~benar_a & benar_b).sum())  # A salah, B benar
    n_disc = b + c

    if n_disc == 0:
        stat = 0.0
        p_chi = 1.0
    else:
        selisih = abs(b - c)
        if continuity:
            stat = max(0.0, (selisih - 1.0) ** 2 / n_disc)
        else:
            stat = selisih**2 / n_disc
        from scipy.stats import chi2

        p_chi = float(chi2.sf(stat, df=1))

    p_exact = _binom_dua_sisi(b, c)
    pakai_exact = (n_disc <= AMBANG_EXACT_DEFAULT) if exact is None else bool(exact)
    p_nilai = p_exact if pakai_exact else p_chi

    return {
        "b": b,
        "c": c,
        "n_discordant": n_disc,
        "n_pairs": n,
        "statistic": round(float(stat), 6),
        "p_value_chi2": round(p_chi, 6),
        "p_value_exact": round(p_exact, 6),
        "method": "exact_binomial" if pakai_exact else "chi2_continuity",
        "p_value": round(float(p_nilai), 6),
        "alpha": alpha,
        "signifikan": bool(p_nilai < alpha),
    }


# ------------------------------------------------- cluster bootstrap (paired)
def indeks_per_cluster(groups: Sequence[Any]) -> tuple[list[np.ndarray], np.ndarray]:
    """Kelompokkan indeks baris per `respondent_id` (satu klaster = satu responden)."""
    g = np.asarray([str(x) for x in groups])
    unik, inv = np.unique(g, return_inverse=True)
    indeks = [np.where(inv == i)[0] for i in range(len(unik))]
    return indeks, unik


def resample_cluster(
    indeks_per_grup: Sequence[np.ndarray], rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Satu resample bootstrap: pilih KLASTER dengan pengembalian.

    Mengembalikan (indeks_baris, klaster_terpilih). Semua baris milik klaster
    yang terpilih ikut serta bersamaan — tidak ada pemecahan klaster.
    """
    n_grup = len(indeks_per_grup)
    if n_grup == 0:
        return np.asarray([], dtype=int), np.asarray([], dtype=int)
    pilih = rng.integers(0, n_grup, size=n_grup)
    idx = np.concatenate([indeks_per_grup[g] for g in pilih])
    return idx.astype(int), pilih.astype(int)


def paired_bootstrap_cluster(
    y_true: Sequence[str],
    pred_a: Sequence[str],
    pred_b: Sequence[str],
    groups: Sequence[Any],
    metric: str | Callable = "macro_f1",
    n_resamples: int = N_RESAMPLES_DEFAULT,
    alpha: float = ALPHA_DEFAULT,
    seed: int = SEED_DEFAULT,
) -> dict[str, Any]:
    """Bootstrap berpasangan dengan resampling KLASTER per `respondent_id`.

    delta = metric(A) - metric(B) pada resample; CI persentil (1-alpha) dan
    p-value dua sisi = 2 x min(P(delta<=0), P(delta>=0)) — pendekatan bootstrap
    standar (bukan uji-t).
    """
    n = _validasi_panjang(y_true=y_true, pred_a=pred_a, pred_b=pred_b, groups=groups)
    if n == 0:
        raise ValueError("Data kosong; bootstrap butuh minimal satu baris.")
    if n_resamples < 1:
        raise ValueError(f"n_resamples harus >= 1, dapat {n_resamples}")

    y = np.asarray([str(t) for t in y_true])
    a = np.asarray([str(p) for p in pred_a])
    b = np.asarray([str(p) for p in pred_b])

    indeks_grup, unik = indeks_per_cluster(groups)
    semua = np.arange(n)
    delta_obs = _skor(y[semua], a[semua], metric) - _skor(y[semua], b[semua], metric)

    rng = np.random.default_rng(seed)
    delta_resample = np.empty(n_resamples, dtype=float)
    for r in range(n_resamples):
        idx, _ = resample_cluster(indeks_grup, rng)
        delta_resample[r] = _skor(y[idx], a[idx], metric) - _skor(y[idx], b[idx], metric)

    lo = float(np.quantile(delta_resample, alpha / 2.0))
    hi = float(np.quantile(delta_resample, 1.0 - alpha / 2.0))
    p = 2.0 * min(float((delta_resample <= 0).mean()), float((delta_resample >= 0).mean()))
    p = float(min(1.0, p))

    return {
        "metric": metric if isinstance(metric, str) else "custom",
        "delta": round(float(delta_obs), 6),
        "ci_lower": round(lo, 6),
        "ci_upper": round(hi, 6),
        "confidence": round(1.0 - alpha, 6),
        "p_value": round(p, 6),
        "alpha": alpha,
        "signifikan": bool(p < alpha),
        "n_resamples": int(n_resamples),
        "n_rows": int(n),
        "n_clusters": int(len(unik)),
        "cluster": True,
        "cluster_key": "respondent_id",
        "seed": int(seed),
    }


# ------------------------------------------------------ perbandingan terstruktur
def bandingkan(
    y_true: Sequence[str],
    pred_a: Sequence[str],
    pred_b: Sequence[str],
    groups: Sequence[Any] | None = None,
    label_a: str = "A",
    label_b: str = "B",
    metric: str | Callable = "macro_f1",
    alpha: float = ALPHA_DEFAULT,
    n_resamples: int = N_RESAMPLES_DEFAULT,
    seed: int = SEED_DEFAULT,
    exact: bool | None = None,
) -> dict[str, Any]:
    """Bungkus McNemar + bootstrap klaster menjadi satu hasil perbandingan.

    Contoh pemakaian di skripsi (semua memakai pasangan prediksi pada set yang sama):
        S1 vs S3          -> bandingkan(..., label_a="S1", label_b="S3")
        M1 vs M2          -> bandingkan(..., label_a="M1", label_b="M2")
        T=1.0 vs T*       -> bandingkan(..., label_a="T=1.0", label_b="T*")
    """
    hasil: dict[str, Any] = {
        "label_a": label_a,
        "label_b": label_b,
        "metric": metric if isinstance(metric, str) else "custom",
        "alpha": alpha,
        "n": len(list(y_true)),
        "mcnemar": mcnemar(y_true, pred_a, pred_b, exact=exact, alpha=alpha),
    }
    if groups is None:
        hasil["bootstrap"] = {
            "dilewati": (
                "groups (respondent_id) tidak diberikan; bootstrap klaster tidak "
                "dijalankan. Uji McNemar tetap sah karena hanya memakai pasangan baris."
            )
        }
    else:
        hasil["bootstrap"] = paired_bootstrap_cluster(
            y_true,
            pred_a,
            pred_b,
            groups,
            metric=metric,
            n_resamples=n_resamples,
            alpha=alpha,
            seed=seed,
        )
    return hasil


def simpan_perbandingan(
    hasil: dict[str, Any], nama: str = "perbandingan.json", out_dir=None
) -> Any:
    """Tulis hasil perbandingan ke `experiments/results/research/`."""
    return simpan_json(hasil, nama, out_dir=out_dir)
