"""M1 — Baseline klasik TF-IDF + LinearSVC (spesifikasi proposal skripsi).

Spesifikasi yang diikuti (proposal Yoga, §Desain Eksperimen):
    TF-IDF word n-gram (1,1)–(1,2)
    LinearSVC dengan C ∈ {0.1, 1, 10} × class_weight ∈ {None, "balanced"}
    CalibratedClassifierCV(method="sigmoid") untuk probabilitas
    Fit TF-IDF & class_weight HANYA pada training set

Kenapa file ini terpisah dari `ml/baseline/train_baseline.py`:
- `ml/baseline/` adalah model aplikasi KARMA (dipakai backend, 559 tes).
- File ini adalah instrumen penelitian: ia menyapu seluruh grid, mencatat SEMUA
  kombinasi (bukan hanya pemenang), dan memilih konfigurasi memakai CV di
  train+val pengembangan — bukan test.

Anti-kebocoran yang ditegakkan:
1. `TfidfVectorizer` di-fit HANYA di data latih (tidak pernah melihat val/test).
2. Pemilihan hyperparameter memakai CV internal di data latih.
3. Kalibrasi memakai out-of-fold prediksi di data latih, bukan val/test.
4. Test set tidak pernah dipakai untuk memilih apa pun.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

GRID_C: tuple[float, ...] = (0.1, 1.0, 10.0)
GRID_CLASS_WEIGHT: tuple[str | None, ...] = (None, "balanced")
# Tabel 4.5 proposal: M1 membandingkan word n-gram (1,1) DAN (1,2).
GRID_NGRAM: tuple[tuple[int, int], ...] = ((1, 1), (1, 2))
NGRAM_RANGE: tuple[int, int] = (1, 2)  # nilai default bila tidak disapu
CV_FOLDS = 5
CALIBRATION_METHOD = "sigmoid"


@dataclass
class KonfigM1:
    """Satu titik pada grid hyperparameter M1."""

    C: float
    class_weight: str | None
    ngram_range: tuple[int, int] = NGRAM_RANGE
    max_features: int | None = None

    def kunci(self) -> str:
        cw = self.class_weight if self.class_weight is not None else "none"
        return f"C={self.C:g}|cw={cw}|ngram={self.ngram_range[0]}-{self.ngram_range[1]}"


@dataclass
class HasilKonfig:
    """Hasil CV untuk satu konfigurasi (SELURUH grid dicatat, bukan hanya pemenang)."""

    konfig: KonfigM1
    cv_macro_f1_mean: float
    cv_macro_f1_std: float
    cv_accuracy_mean: float
    detik_latih: float
    fold_scores: list[float] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "konfig": {
                "C": self.konfig.C,
                "class_weight": self.konfig.class_weight,
                "ngram_range": list(self.konfig.ngram_range),
                "max_features": self.konfig.max_features,
            },
            "kunci": self.konfig.kunci(),
            "cv_macro_f1_mean": round(self.cv_macro_f1_mean, 6),
            "cv_macro_f1_std": round(self.cv_macro_f1_std, 6),
            "cv_accuracy_mean": round(self.cv_accuracy_mean, 6),
            "fold_scores": [round(s, 6) for s in self.fold_scores],
            "detik_latih": round(self.detik_latih, 3),
        }


def bangun_pipeline(konfig: KonfigM1, random_state: int = 42) -> Pipeline:
    """Pipeline mentah (belum dikalibrasi): TF-IDF -> LinearSVC.

    Catatan: `dual="auto"` dipakai agar kompatibel dengan sklearn >= 1.3
    (parameter `dual` default berubah pada 1.5); perilaku numerik tetap sama.
    """
    vectorizer = TfidfVectorizer(
        ngram_range=konfig.ngram_range,
        lowercase=True,
        sublinear_tf=True,
        max_features=konfig.max_features,
    )
    svc = LinearSVC(
        C=konfig.C,
        class_weight=konfig.class_weight,
        random_state=random_state,
        max_iter=5000,
        dual="auto",
    )
    return Pipeline([("tfidf", vectorizer), ("svc", svc)])


def bangun_pipeline_terkalibrasi(
    konfig: KonfigM1,
    cv: int | Iterable[tuple[np.ndarray, np.ndarray]] = CV_FOLDS,
    random_state: int = 42,
) -> CalibratedClassifierCV:
    """Pipeline + kalibrasi sigmoid (Platt scaling).

    Kalibrasi memakai cross-validation pada data yang diberikan ke `.fit()` saja.
    Pemanggil WAJIB hanya memberikan data latih (lihat `latih_dan_kalibrasi`).
    """
    return CalibratedClassifierCV(
        estimator=bangun_pipeline(konfig, random_state=random_state),
        method=CALIBRATION_METHOD,
        cv=cv,
    )


def _fold_splitter(
    y: Sequence[str], groups: Sequence[str] | None = None
):
    """Pemilih strategi CV.

    Bila `groups` diberikan (mis. kolom `family` = keluarga template), dipakai
    `StratifiedGroupKFold` agar satu keluarga template TIDAK PERNAH terbelah
    antara fold latih dan fold uji. Tanpa ini, CV pada korpus template bocor
    (model menghafal pola) dan semua konfigurasi tampak sempurna (~1,00).
    """
    if groups is not None:
        from sklearn.model_selection import StratifiedGroupKFold

        return StratifiedGroupKFold(n_splits=CV_FOLDS, shuffle=True, random_state=42)
    return StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=42)


def sapu_grid(
    teks: Sequence[str],
    label: Sequence[str],
    grid_c: Sequence[float] = GRID_C,
    grid_class_weight: Sequence[str | None] = GRID_CLASS_WEIGHT,
    grid_ngram: Sequence[tuple[int, int]] = GRID_NGRAM,
    max_features: int | None = None,
    groups: Sequence[str] | None = None,
) -> list[HasilKonfig]:
    """Sapu SELURUH grid M1 (Tabel 4.5) dengan CV di data latih.

    Grid: ngram_range x C x class_weight (default 2 x 3 x 2 = 12 kombinasi).
    Bila `groups` diberikan, CV memakai StratifiedGroupKFold (anti-bocorokan
    keluarga template).

    Mengembalikan satu HasilKonfig per kombinasi, urut sesuai grid (deterministik),
    sehingga laporan bisa memuat semua kombinasi — bukan hanya pemenang.
    """
    teks = list(teks)
    label = list(label)
    if len(teks) != len(label):
        raise ValueError("Panjang teks dan label harus sama.")
    if len(teks) == 0:
        raise ValueError("Data latih kosong.")
    if groups is not None and len(groups) != len(teks):
        raise ValueError("Panjang groups harus sama dengan jumlah sampel.")

    splitter = _fold_splitter(label, groups)
    pemisah = (
        (lambda: splitter.split(teks, label, groups))
        if groups is not None
        else (lambda: splitter.split(teks, label))
    )
    hasil: list[HasilKonfig] = []

    for ngram in grid_ngram:
      for C in grid_c:
        for cw in grid_class_weight:
            konfig = KonfigM1(
                C=float(C), class_weight=cw, ngram_range=tuple(ngram), max_features=max_features
            )
            mulai = time.perf_counter()
            fold_f1: list[float] = []
            fold_acc: list[float] = []

            for idx_latih, idx_uji in pemisah():
                X_latih = [teks[i] for i in idx_latih]
                y_latih = [label[i] for i in idx_latih]
                X_uji = [teks[i] for i in idx_uji]
                y_uji = [label[i] for i in idx_uji]

                pipe = bangun_pipeline(konfig)
                pipe.fit(X_latih, y_latih)
                pred = pipe.predict(X_uji)

                fold_f1.append(float(f1_score(y_uji, pred, average="macro", zero_division=0)))
                fold_acc.append(float(accuracy_score(y_uji, pred)))

            hasil.append(
                HasilKonfig(
                    konfig=konfig,
                    cv_macro_f1_mean=float(np.mean(fold_f1)),
                    cv_macro_f1_std=float(np.std(fold_f1, ddof=0)),
                    cv_accuracy_mean=float(np.mean(fold_acc)),
                    detik_latih=time.perf_counter() - mulai,
                    fold_scores=fold_f1,
                )
            )

    return hasil


def pilih_terbaik(hasil: Sequence[HasilKonfig]) -> HasilKonfig:
    """Pilih konfigurasi dengan CV macro-F1 tertinggi.

    Tie-break deterministik: macro-F1 -> accuracy -> C lebih kecil (model lebih
    sederhana) -> class_weight None lebih dulu. Ini mencegah hasil berubah antar
    run hanya karena urutan iterasi.
    """
    if not hasil:
        raise ValueError("Tidak ada hasil untuk dipilih.")
    return sorted(
        hasil,
        key=lambda h: (
            -round(h.cv_macro_f1_mean, 6),
            -round(h.cv_accuracy_mean, 6),
            h.konfig.C,
            h.konfig.ngram_range,  # (1,1) lebih sederhana -> diutamakan
            0 if h.konfig.class_weight is None else 1,
        ),
    )[0]


class ModelM1:
    """Model M1 final: TF-IDF + LinearSVC terkalibrasi sigmoid.

    Alur pemakaian yang benar (anti-kebocoran):
        model = ModelM1(konfig)
        model.fit(teks_latih, label_latih)      # hanya data latih
        proba = model.predict_proba(teks_baru)
    """

    def __init__(self, konfig: KonfigM1, random_state: int = 42):
        self.konfig = konfig
        self.random_state = random_state
        self._clf: CalibratedClassifierCV | None = None
        self.classes_: np.ndarray | None = None

    def fit(
        self, teks: Sequence[str], label: Sequence[str], groups: Sequence[str] | None = None
    ) -> "ModelM1":
        # Kalibrasi sigmoid memakai CV internal. Bila ada kelas dengan contoh
        # kurang dari CV_FOLDS, jumlah fold diturunkan (minimal 2) agar tetap
        # berjalan pada dataset kecil tanpa mengubah metode (tetap sigmoid).
        from collections import Counter

        kelas_min = min(Counter(label).values()) if label else 0
        n_fold = max(2, min(CV_FOLDS, int(kelas_min))) if kelas_min >= 2 else 2
        self.n_fold_kalibrasi = n_fold

        if groups is not None:
            # Kalibrasi juga harus menghormati keluarga template.
            from sklearn.model_selection import StratifiedGroupKFold

            cv = list(
                StratifiedGroupKFold(
                    n_splits=n_fold, shuffle=True, random_state=self.random_state
                ).split(list(teks), list(label), list(groups))
            )
        else:
            cv = n_fold

        self._clf = bangun_pipeline_terkalibrasi(
            self.konfig, cv=cv, random_state=self.random_state
        )
        self._clf.fit(list(teks), list(label))
        self.classes_ = np.asarray(self._clf.classes_)
        return self

    def _pastikan_sudah_fit(self) -> CalibratedClassifierCV:
        if self._clf is None:
            raise RuntimeError("Model belum dilatih. Panggil fit() lebih dulu.")
        return self._clf

    def predict(self, teks: Sequence[str]) -> np.ndarray:
        return self._pastikan_sudah_fit().predict(list(teks))

    def predict_proba(self, teks: Sequence[str]) -> np.ndarray:
        return self._pastikan_sudah_fit().predict_proba(list(teks))

    def kosakata_tfidf(self) -> set[str]:
        """Gabungan kosakata TF-IDF dari seluruh classifier yang SUDAH terlatih.

        Catatan penting: `CalibratedClassifierCV.estimator` adalah template yang
        BELUM di-fit. Kosakata harus dibaca dari `calibrated_classifiers_[i]
        .estimator.named_steps["tfidf"]` (salinan hasil fit per fold).
        """
        clf = self._pastikan_sudah_fit()
        kosakata: set[str] = set()
        for cal in getattr(clf, "calibrated_classifiers_", []):
            vektor = cal.estimator.named_steps["tfidf"]
            # sklearn menyimpan kamus di `vocabulary_` setelah fit.
            kamus = getattr(vektor, "vocabulary_", None)
            if kamus is None:
                kamus = getattr(vektor, "vocabulary", None)
            if isinstance(kamus, dict):
                kosakata.update(kamus.keys())
            elif kamus is not None:
                kosakata.update(str(t) for t in vektor.get_feature_names_out())
        return kosakata

    def confidence(self, teks: Sequence[str]) -> np.ndarray:
        """Keyakinan = probabilitas maksimum per sampel (untuk ECE & ABSTAIN)."""
        proba = self.predict_proba(teks)
        return proba.max(axis=1)

    def info(self) -> dict[str, Any]:
        return {
            "konfig": {
                "C": self.konfig.C,
                "class_weight": self.konfig.class_weight,
                "ngram_range": list(self.konfig.ngram_range),
                "max_features": self.konfig.max_features,
            },
            "calibration": CALIBRATION_METHOD,
            "kelas": self.classes_.tolist() if self.classes_ is not None else None,
        }
