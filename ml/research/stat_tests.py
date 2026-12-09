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

Metrik yang didukung (Tabel 3.11 & Tabel 3.12 H₁/H₃):
    - metrik prediksi : `macro_f1`, `accuracy` (H₂), atau callable custom;
    - metrik probabilitas : `ece_15bin`, `nll` (H₁/H₃), `risk` (H₃, bersama
      `tau`) — keduanya butuh `proba` N x 11 pada kedua sisi.

Uji tambahan untuk H₃: `mcnemar_subset_diterima()` (McNemar pada subset
`action == ROUTE`) dan `koreksi_holm()` untuk perbandingan ganda.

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


METRIK_PROBABILITAS = ("ece_15bin", "nll", "risk")


def metrik_skor(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    metric: str | Callable,
    proba: np.ndarray | None = None,
    tau: float | None = None,
) -> float:
    """Hitung satu metrik skalar untuk satu himpunan (dipakai bootstrap).

    - `macro_f1` / `accuracy`: butuh label prediksi saja (H₂).
    - `ece_15bin` / `nll`: butuh `proba` N x 11 (H₁/H₃ — Y2).
    - `risk`: butuh `proba` + `tau` (H₃ — Y3): kesalahan pada subset diterima
      `max(p̂) >= tau`. Bila tidak ada prediksi diterima, hasilnya NaN.
    - callable: `f(y_true, y_pred)`.

    Melempar `ValueError` bila metrik probabilitas dipanggil tanpa proba.
    """
    from sklearn.metrics import accuracy_score, f1_score

    if callable(metric):
        return float(metric(y_true, y_pred))
    if metric == "macro_f1":
        return float(
            f1_score(y_true, y_pred, average="macro", labels=TAKSONOMI, zero_division=0)
        )
    if metric == "accuracy":
        return float(accuracy_score(y_true, y_pred))
    if metric in METRIK_PROBABILITAS:
        if proba is None:
            raise ValueError(
                f"metrik '{metric}' butuh argumen `proba` (matriks N x {len(TAKSONOMI)})"
            )
        if metric == "ece_15bin":
            from ml.research.common import expected_calibration_error

            benar = [p == t for p, t in zip(y_pred, y_true)]
            return float(expected_calibration_error(proba.max(axis=1), benar, n_bins=15))
        if metric == "nll":
            from ml.research.common import expected_calibration_error  # noqa: F401

            idx = np.asarray(
                [TAKSONOMI.index(t) if t in TAKSONOMI else -1 for t in y_true]
            )
            if (idx < 0).any():
                raise ValueError("label di luar TAKSONOMI; NLL tidak terdefinisi")
            p_target = np.clip(proba[np.arange(len(y_true)), idx], 1e-12, 1.0)
            return float(-np.mean(np.log(p_target)))
        # risk — subset diterima HARUS sama dengan route_mask():
        # non-PPKS DAN max(p̂) >= tau. PPKS tidak pernah dirutekan otomatis.
        if tau is None:
            raise ValueError("metrik 'risk' butuh argumen `tau`")
        conf = proba.max(axis=1)
        idx = proba.argmax(axis=1)
        biro = np.asarray([TAKSONOMI[i] for i in idx])
        diterima = (biro != "PPKS") & (conf >= tau)
        if not diterima.any():
            return float("nan")
        benar = np.asarray([p == t for p, t in zip(y_pred, y_true)])
        return float(1.0 - benar[diterima].mean())
    raise ValueError(
        f"metric harus salah satu dari 'macro_f1', 'accuracy', {METRIK_PROBABILITAS} "
        f"atau callable; dapat {metric!r}"
    )


# Alias internal lama tetap tersedia
def _skor(y_true: np.ndarray, y_pred: np.ndarray, metric: str | Callable) -> float:
    """Kompatibilitas: metrik label tanpa proba."""
    return metrik_skor(y_true, y_pred, metric)


# ------------------------------------------------------------------ McNemar
def mcnemar(
    y_true: Sequence[str],
    pred_a: Sequence[str],
    pred_b: Sequence[str],
    exact: bool | None = None,
    continuity: bool = True,
    alpha: float = ALPHA_DEFAULT,
    mask: Sequence[bool] | None = None,
) -> dict[str, Any]:
    """McNemar's test antara dua model pada pasangan prediksi yang sama.

    Parameter
    ---------
    exact : True -> exact binomial; False -> chi-square; None -> otomatis
            (exact bila b+c <= 25).
    continuity : koreksi kontinuitas untuk chi-square (standar: True).
    """
    if mask is not None:
        mask = np.asarray(list(mask), dtype=bool)
        n_all = _validasi_panjang(y_true=y_true, pred_a=pred_a, pred_b=pred_b, mask=mask)
        if mask.shape != (n_all,):
            raise ValueError(f"mask harus sepanjang data ({n_all}), dapat {mask.shape}")
        n = int(mask.sum())
        if n == 0:
            raise ValueError("Subset mask kosong; tidak ada pasangan untuk diuji.")
        y = np.asarray([str(t) for t in y_true])[mask]
        a = np.asarray([str(p) for p in pred_a])[mask]
        b_ = np.asarray([str(p) for p in pred_b])[mask]
    else:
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
        "subset": "mask" if mask is not None else "seluruh_data",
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
    proba_a: np.ndarray | None = None,
    proba_b: np.ndarray | None = None,
    tau: float | None = None,
) -> dict[str, Any]:
    """Bootstrap berpasangan dengan resampling KLASTER per `respondent_id`.

    `metric` mendukung metrik prediksi (`macro_f1`, `accuracy`) maupun
    probabilitas (`ece_15bin`, `nll`, `risk` + `tau`) sesuai Tabel 3.11/3.12.
    Untuk metrik probabilitas, `proba_a`/`proba_b` wajib berbentuk N x 11.

    delta = metric(A) - metric(B) pada resample; CI persentil (1-alpha) dan
    p-value dua sisi = 2 x min(P(delta<=0), P(delta>=0)). Resample yang tidak
    valid (mis. `risk` tanpa prediksi diterima) dibuang dan dilaporkan.
    """
    n = _validasi_panjang(y_true=y_true, pred_a=pred_a, pred_b=pred_b, groups=groups)
    if n == 0:
        raise ValueError("Data kosong; bootstrap butuh minimal satu baris.")
    if n_resamples < 1:
        raise ValueError(f"n_resamples harus >= 1, dapat {n_resamples}")

    y = np.asarray([str(t) for t in y_true])
    a = np.asarray([str(p) for p in pred_a])
    b = np.asarray([str(p) for p in pred_b])

    if metric in METRIK_PROBABILITAS:
        if proba_a is None or proba_b is None:
            raise ValueError(f"metrik '{metric}' butuh proba_a dan proba_b")
        proba_a = np.asarray(proba_a, dtype=float)
        proba_b = np.asarray(proba_b, dtype=float)
        if proba_a.shape != (n, len(TAKSONOMI)) or proba_b.shape != (n, len(TAKSONOMI)):
            raise ValueError(
                f"proba_a/proba_b harus berbentuk ({n} x {len(TAKSONOMI)}), "
                f"dapat {proba_a.shape} & {proba_b.shape}"
            )
        if metric == "risk" and tau is None:
            raise ValueError("metrik 'risk' butuh `tau`")

    indeks_grup, unik = indeks_per_cluster(groups)
    semua = np.arange(n)
    delta_obs = metrik_skor(
        y[semua], a[semua], metric,
        proba=proba_a[semua] if proba_a is not None else None, tau=tau,
    ) - metrik_skor(
        y[semua], b[semua], metric,
        proba=proba_b[semua] if proba_b is not None else None, tau=tau,
    )

    rng = np.random.default_rng(seed)
    delta_resample = np.empty(n_resamples, dtype=float)
    for r in range(n_resamples):
        idx, _ = resample_cluster(indeks_grup, rng)
        delta_resample[r] = metrik_skor(
            y[idx], a[idx], metric,
            proba=proba_a[idx] if proba_a is not None else None, tau=tau,
        ) - metrik_skor(
            y[idx], b[idx], metric,
            proba=proba_b[idx] if proba_b is not None else None, tau=tau,
        )

    valid = delta_resample[np.isfinite(delta_resample)]
    n_valid = int(valid.size)
    if n_valid < max(10, int(0.5 * n_resamples)):
        raise ValueError(
            f"Hanya {n_valid}/{n_resamples} resample valid (metrik '{metric}' "
            "mungkin tidak terdefinisi pada sebagian besar resample; periksa tau/proba)."
        )

    lo = float(np.quantile(valid, alpha / 2.0))
    hi = float(np.quantile(valid, 1.0 - alpha / 2.0))
    p = 2.0 * min(float((valid <= 0).mean()), float((valid >= 0).mean()))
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
        "n_resamples_valid": n_valid,
        "n_rows": int(n),
        "n_clusters": int(len(unik)),
        "cluster": True,
        "cluster_key": "respondent_id",
        "seed": int(seed),
        "tau": tau,
    }


def bootstrap_ci_metrik(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    groups: Sequence[Any],
    metric: str | Callable = "macro_f1",
    proba: np.ndarray | None = None,
    tau: float | None = None,
    n_resamples: int = N_RESAMPLES_DEFAULT,
    alpha: float = ALPHA_DEFAULT,
    seed: int = SEED_DEFAULT,
) -> dict[str, Any]:
    """CI klaster untuk SATU himpunan (dipakai H₁: dua himpunan berbeda).

    H₁ membandingkan S1 pada val sintetis vs S1 pada test manusia — barisnya
    TIDAK berpasangan, sehingga bootstrap berpasangan tidak sah. Yang benar:
    estimasi tiap metrik + CI klaster per himpunan, lalu bandingkan selisih
    titik estimasinya secara eksplisit (dicatat `berpasangan=False`).
    """
    n = _validasi_panjang(y_true=y_true, y_pred=y_pred, groups=groups)
    if n == 0:
        raise ValueError("Data kosong.")
    y = np.asarray([str(t) for t in y_true])
    pred = np.asarray([str(p) for p in y_pred])
    proba_arr = np.asarray(proba, dtype=float) if proba is not None else None
    if metric in METRIK_PROBABILITAS and proba_arr is None:
        raise ValueError(f"metrik '{metric}' butuh `proba`")

    indeks_grup, unik = indeks_per_cluster(groups)
    nilai = metrik_skor(
        y, pred, metric, proba=proba_arr, tau=tau
    )
    rng = np.random.default_rng(seed)
    hasil = np.empty(n_resamples, dtype=float)
    for r in range(n_resamples):
        idx, _ = resample_cluster(indeks_grup, rng)
        hasil[r] = metrik_skor(
            y[idx], pred[idx], metric,
            proba=proba_arr[idx] if proba_arr is not None else None, tau=tau,
        )
    valid = hasil[np.isfinite(hasil)]
    if valid.size < max(10, int(0.5 * n_resamples)):
        raise ValueError(f"Terlalu sedikit resample valid ({valid.size}/{n_resamples}).")
    return {
        "metric": metric if isinstance(metric, str) else "custom",
        "nilai": round(float(nilai), 6),
        "ci_lower": round(float(np.quantile(valid, alpha / 2.0)), 6),
        "ci_upper": round(float(np.quantile(valid, 1.0 - alpha / 2.0)), 6),
        "confidence": round(1.0 - alpha, 6),
        "n_rows": int(n),
        "n_clusters": int(len(unik)),
        "n_resamples": int(n_resamples),
        "n_resamples_valid": int(valid.size),
        "cluster": True,
        "berpasangan": False,
        "tau": tau,
    }


def route_mask(
    proba: np.ndarray, tau: float, biro_ppks: str = "PPKS"
) -> np.ndarray:
    """Mask `action == ROUTE` sesuai aturan S4 (Tabel 3.9/3.12 H₃).

    ROUTE = non-PPKS dan max(p̂) >= tau. PPKS SELALU dikecualikan (verifikasi
    manusia), berapa pun confidence-nya.
    """
    proba = np.asarray(proba, dtype=float)
    if proba.ndim != 2 or proba.shape[1] != len(TAKSONOMI):
        raise ValueError(
            f"proba harus berbentuk (N x {len(TAKSONOMI)}), dapat {proba.shape}"
        )
    idx = proba.argmax(axis=1)
    biro = np.asarray([TAKSONOMI[i] for i in idx])
    conf = proba.max(axis=1)
    return (biro != biro_ppks) & (conf >= tau)


def mcnemar_subset_diterima(
    y_true: Sequence[str],
    pred_a: Sequence[str],
    pred_b: Sequence[str],
    proba_a: np.ndarray,
    proba_b: np.ndarray,
    tau: float,
    alpha: float = ALPHA_DEFAULT,
    exact: bool | None = None,
) -> dict[str, Any]:
    """McNemar pada subset yang DITERIMA (ROUTE) oleh model A (T*).

    Sesuai H₃: membandingkan T=1,0 vs T* pada subset yang tetap dirutekan,
    bukan pada seluruh data (subset bisa berubah karena kalibrasi).
    """
    mask = route_mask(proba_a, tau)
    hasil = mcnemar(y_true, pred_a, pred_b, exact=exact, alpha=alpha, mask=mask)
    hasil["n_diterima"] = int(mask.sum())
    hasil["coverage_diterima"] = round(float(mask.mean()), 6)
    return hasil


def koreksi_holm(
    p_values: Sequence[float] | dict[str, float], alpha: float = ALPHA_DEFAULT
) -> dict[str, Any]:
    """Koreksi Holm–Bonferroni (step-down) untuk perbandingan ganda.

    Mengembalikan p yang disesuaikan, ambang per peringkat, dan keputusan.
    Mendukung input list (nama otomatis p1..pn) atau dict {nama: p}.
    """
    if isinstance(p_values, dict):
        item = list(p_values.items())
    else:
        item = [(f"p{i + 1}", float(v)) for i, v in enumerate(p_values)]
    if not item:
        raise ValueError("Tidak ada p-value untuk dikoreksi.")

    item.sort(key=lambda kv: kv[1])
    m = len(item)
    disesuaikan: dict[str, float] = {}
    keputusan: dict[str, bool] = {}
    ambang: dict[str, float] = {}
    sebelumnya = 0.0
    for peringkat, (nama, pv) in enumerate(item, start=1):
        amb = alpha / (m - peringkat + 1)
        nilai = min(1.0, max(sebelumnya, (m - peringkat + 1) * pv))
        sebelumnya = nilai
        disesuaikan[nama] = round(float(nilai), 6)
        ambang[nama] = round(float(amb), 6)
        keputusan[nama] = bool(nilai < alpha)
    return {
        "alpha": alpha,
        "m": m,
        "p_disesuaikan": disesuaikan,
        "ambang_holm": ambang,
        "tolak_h0": keputusan,
        "metode": "holm_bonferroni",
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
    proba_a: np.ndarray | None = None,
    proba_b: np.ndarray | None = None,
    tau: float | None = None,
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
            proba_a=proba_a,
            proba_b=proba_b,
            tau=tau,
        )
    return hasil


def simpan_perbandingan(
    hasil: dict[str, Any], nama: str = "perbandingan.json", out_dir=None
) -> Any:
    """Tulis hasil perbandingan ke `experiments/results/research/`."""
    return simpan_json(hasil, nama, out_dir=out_dir)
