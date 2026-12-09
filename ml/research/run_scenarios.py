"""Runner skenario S1/S2/S3 multi-seed + agregator `mean ± std` (TAHAP 2).

Skenario (proposal §Desain Eksperimen):
    S1  Template-Only        : latih pada train sintetis grouped -> uji val grup
    S2  Real-Only            : latih HANYA pada train primer manusia
    S3  Hybrid Adaptation    : gabungan train sintetis + train primer manusia

Pemakaian:
    python -m ml.research.run_scenarios --scenario S1 --model m1 --seeds 42,123,2024
    python -m ml.research.run_scenarios --scenario S1 --model m1 --dry-run

ATURAN PENTING yang ditegakkan:
1. S2 & S3 MENOLAK berjalan bila dataset primer manusia (`source=real`) belum ada,
   dengan pesan yang menyebutkan apa yang harus disiapkan (bukan gagal senyap).
2. S1 default memakai `data/splits/grouped/{train,val}.csv`, dan memakai kolom
   `family` sebagai `groups` agar CV tidak bocor pola template.
3. `data/splits/test_locked/` dan `data/splits/test_human_locked/` tidak pernah
   dibaca di sini (penjaga `assert_bukan_data_terkunci`).
4. Setiap seed menghasilkan satu JSON; agregator menulis ringkasan `mean ± std`.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np
import pandas as pd

if __name__ == "__main__" and __package__ is None:  # pragma: no cover - CLI
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ml.research.common import (  # noqa: E402
    TAKSONOMI,
    assert_bukan_data_terkunci,
    expected_calibration_error,
    profil_dataset,
    simpan_json,
)

ROOT = Path(__file__).resolve().parents[2]

GROUPED_TRAIN = ROOT / "data" / "splits" / "grouped" / "train.csv"
GROUPED_VAL = ROOT / "data" / "splits" / "grouped" / "val.csv"
PRIMARY_TRAIN = ROOT / "data" / "primary" / "train.csv"
PRIMARY_VAL = ROOT / "data" / "primary" / "val.csv"

SKENARIO_VALID = ("S1", "S2", "S3")
MODEL_VALID = ("m1", "m2", "m3")
SEED_DEFAULT = (42, 123, 2024)


class DatasetTidakTersedia(RuntimeError):
    """Dilempar bila skenario menuntut dataset yang belum ada."""


# ------------------------------------------------------------------ pemuatan
def _muat_csv(path: Path) -> pd.DataFrame:
    assert_bukan_data_terkunci(path, final=False)
    if not path.exists():
        raise DatasetTidakTersedia(
            f"Berkas tidak ditemukan: {path}. "
            "Untuk data primer manusia, jalankan TAHAP 0 (prepare_primary_dataset.py) lebih dulu."
        )
    df = pd.read_csv(path)
    for kolom in ("text_masked", "target_biro"):
        if kolom not in df.columns:
            raise ValueError(f"{path.name} harus punya kolom '{kolom}'")
    df = df.dropna(subset=["text_masked", "target_biro"])
    return df[df["target_biro"].isin(TAKSONOMI)].reset_index(drop=True)


def ada_data_primer() -> bool:
    """True bila split primer manusia tersedia DAN berisi source=real."""
    if not PRIMARY_TRAIN.exists():
        return False
    try:
        sample = pd.read_csv(PRIMARY_TRAIN, usecols=["source"], nrows=2000)
    except (ValueError, pd.errors.ParserError):
        return False
    return bool((sample["source"].astype(str) == "real").any())


def muat_skenario(skenario: str) -> dict[str, pd.DataFrame]:
    """Muat kerangka data sesuai skenario. S2/S3 menolak bila data primer tidak ada."""
    if skenario not in SKENARIO_VALID:
        raise ValueError(f"Skenario harus salah satu dari {SKENARIO_VALID}, dapat {skenario}")

    if skenario == "S1":
        return {
            "train": _muat_csv(GROUPED_TRAIN),
            "val": _muat_csv(GROUPED_VAL),
            "sintetis": True,
        }

    # S2 & S3 butuh data primer manusia.
    if not ada_data_primer():
        raise DatasetTidakTersedia(
            f"Skenario {skenario} membutuhkan dataset primer manusia (source=real) di "
            f"{PRIMARY_TRAIN.parent}/. Dataset itu BELUM tersedia. "
            "Selesaikan pengumpulan & anotasi kuesioner (Gelombang 2 + anotasi ganda), "
            "lalu jalankan TAHAP 0: scripts/prepare_primary_dataset.py dan "
            "scripts/split_by_respondent.py. Tanpa data riil, RQ1/RQ2 tidak dapat dijawab — "
            "dan melaporkan skor sintetis sebagai hasil S2/S3 akan menyesatkan."
        )

    prime_train = _muat_csv(PRIMARY_TRAIN)
    prime_val = _muat_csv(PRIMARY_VAL)

    if skenario == "S2":
        return {"train": prime_train, "val": prime_val, "sintetis": False}

    # S3: gabungkan train sintetis + train primer; val memakai val manusia.
    sintetis = _muat_csv(GROUPED_TRAIN)
    gabungan = pd.concat([sintetis, prime_train], ignore_index=True)
    return {"train": gabungan, "val": prime_val, "sintetis": True}


# ------------------------------------------------------------------ model
def buat_model(model: str, seed: int, groups: bool, spek_m2=None):
    """Bangun model sesuai nama (m1 / m2). m3 opsional -> NotImplementedError.

    `spek_m2` memungkinkan runner meneruskan konfigurasi Tabel 3.9 (lr, batch,
    max_length, epochs); bila None dipakai default SpekM2.
    """
    if model == "m1":
        from ml.research.m1_baseline import KonfigM1, ModelM1

        return ModelM1(KonfigM1(C=1.0, class_weight="balanced", ngram_range=(1, 2)), random_state=seed)
    if model == "m2":
        from ml.research.m2_indobert import ModelM2, SpekM2

        spek = spek_m2 or SpekM2(seed=seed)
        return ModelM2(spek)
    if model == "m3":
        raise NotImplementedError(
            "M3 (IndoBERTweet) bersifat opsional di proposal dan belum diimplementasikan. "
            "Slot disediakan agar penambahan nanti tidak mengubah antarmuka runner."
        )
    raise ValueError(f"model harus salah satu dari {MODEL_VALID}, dapat {model}")


# ------------------------------------------------------------- metrik & agregasi
def proba_matriks_11(proba_raw, kelas_model) -> np.ndarray:
    """Susun matriks probabilitas N x 11 sesuai urutan TAKSONOMI.

    `proba_raw` : probabilitas dari model, kolom mengikuti `kelas_model`.
    `kelas_model`: daftar kelas milik model (mis. `clf.classes_`).
    Kolom tanpa kelas dapat bernilai 0 (TIDAK di-average agar tidak mengubah
    total probabilitas; hanya dipakai untuk indeks label target & metrik).
    """
    matriks = np.zeros((proba_raw.shape[0], len(TAKSONOMI)), dtype=float)
    for j, kelas in enumerate(kelas_model):
        if kelas in TAKSONOMI:
            matriks[:, TAKSONOMI.index(kelas)] = proba_raw[:, j]
    return matriks


def metrik_ppks(
    y_true: Sequence[str], y_pred: Sequence[str], proba: np.ndarray
) -> dict[str, Any]:
    """Metrik kelas PPKS (TAHAP 5 skripsi).

    - ppks_support                     : jumlah baris berlabel PPKS (penyebut).
    - ppks_recall                      : TP / support (None bila support = 0).
    - ppks_false_negative              : jumlah PPKS yang TIDAK terdeteksi.
    - ppks_fn_rate                     : FN / support (None bila support = 0).
    - ppks_high_confidence_error_gt_0_90 : PPKS yang salah diprediksi dengan
      keyakinan > 0,90 — bahaya terbesar: lolos otomatis dengan penuh keyakinan.
    - ppks_misprediction_directions    : arah salah prediksi PPKS -> biro lain,
      diurutkan menurun (diurutkan naik bila jumlah sama).
    """
    y_true = [str(t) for t in y_true]
    y_pred = [str(x) for x in y_pred]
    support = sum(1 for t in y_true if t == "PPKS")
    tp = sum(1 for t, x in zip(y_true, y_pred) if t == "PPKS" and x == "PPKS")
    fn = support - tp
    conf = np.asarray(proba, dtype=float).max(axis=1)
    hce = sum(
        1
        for t, x, c in zip(y_true, y_pred, conf)
        if t == "PPKS" and x != "PPKS" and float(c) > 0.90
    )
    arah: dict[str, int] = {}
    for t, x in zip(y_true, y_pred):
        if t == "PPKS" and x != "PPKS":
            arah[x] = arah.get(x, 0) + 1
    arah = dict(sorted(arah.items(), key=lambda kv: (-kv[1], kv[0])))
    return {
        "ppks_support": support,
        "ppks_recall": round(tp / support, 6) if support else None,
        "ppks_false_negative": fn,
        "ppks_fn_rate": round(fn / support, 6) if support else None,
        "ppks_high_confidence_error_gt_0_90": hce,
        "ppks_misprediction_directions": arah,
    }


def metrik_per_kelas(
    y_true: Sequence[str], y_pred: Sequence[str]
) -> list[dict[str, Any]]:
    """Support, Precision, Recall, F1 untuk SELURUH 11 biro (Tabel 3.10).

    Diurutkan mengikuti TAKSONOMI. Kelas tanpa support tetap muncul dengan
    support=0 (jujur), metrik 0 bila tidak ada prediksi/aktual.
    """
    from sklearn.metrics import precision_recall_fscore_support

    y_true = [str(t) for t in y_true]
    y_pred = [str(p) for p in y_pred]
    p_arr, r_arr, f_arr, s_arr = precision_recall_fscore_support(
        y_true, y_pred, labels=TAKSONOMI, average=None, zero_division=0
    )
    return [
        {
            "kelas": kelas,
            "support": int(s_arr[i]),
            "precision": round(float(p_arr[i]), 6),
            "recall": round(float(r_arr[i]), 6),
            "f1": round(float(f_arr[i]), 6),
        }
        for i, kelas in enumerate(TAKSONOMI)
    ]


def metrik_lengkap(
    y_true: Sequence[str], y_pred: Sequence[str], proba: np.ndarray
) -> dict[str, Any]:
    """Metrik wajib: Macro-F1, Accuracy, ECE 15 bin, NLL, confusion matrix 11x11.

    `proba` : matriks probabilitas N x 11 (kolom mengikuti urutan TAKSONOMI).
    NLL dihitung SEBAGAI multi-class NLL atas probabilitas KELAS TARGET ASLI:
        -mean( log( clip( proba[i, idx(y_true[i])], 1e-12, 1.0 ) ) )
    (identik dengan sklearn.metrics.log_loss atas 11 kelas).
    Prediksi salah yang yakin TINGGI menghasilkan NLL BESAR — bukan 0.
    """
    from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

    y_true = list(y_true)
    y_pred = list(y_pred)
    correct = [p == t for p, t in zip(y_pred, y_true)]

    if proba.shape != (len(y_true), len(TAKSONOMI)):
        raise ValueError(
            f"proba harus berbentuk ({len(y_true)} x {len(TAKSONOMI)}), "
            f"dapat {proba.shape}"
        )

    # Multi-class NLL sejati: log probabilitas kelas target masing-masing baris.
    idx_target = np.asarray([TAKSONOMI.index(t) if t in TAKSONOMI else 0 for t in y_true])
    p_target = np.clip(proba[np.arange(len(y_true)), idx_target], 1e-12, 1.0)
    nll = float(-np.mean(np.log(p_target)))

    cm = confusion_matrix(y_true, y_pred, labels=TAKSONOMI)
    hasil = {
        "n": len(y_true),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 6),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "ece_15bin": expected_calibration_error(proba.max(axis=1), correct, n_bins=15),
        "nll": round(nll, 6),
        "confusion_matrix_11x11": {
            "labels": TAKSONOMI,
            "matrix": cm.tolist(),
        },
        # TAHAP 5: metrik kelas PPKS wajib di laporan skenario.
        **metrik_ppks(y_true, y_pred, proba),
        # Tabel 3.10: Support/P/R/F1 seluruh 11 biro.
        "per_kelas": metrik_per_kelas(y_true, y_pred),
    }
    return hasil


def agregasi(hasil_per_seed: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Hitung mean ± std lintas seed untuk metrik skalar.

    Confusion matrix TIDAK dirata-rata sebagai angka tunggal karena itu akan
    menyesatkan; yang disimpan adalah jumlah totalnya + matriks per seed.
    """
    if not hasil_per_seed:
        raise ValueError("Tidak ada hasil untuk diagregasi.")

    skalar = ("accuracy", "macro_f1", "ece_15bin", "nll")
    ringkas: dict[str, Any] = {}
    for kunci in skalar:
        nilai = [float(h["metrik"][kunci]) for h in hasil_per_seed]
        ringkas[kunci] = {
            "mean": round(float(np.mean(nilai)), 6),
            "std": round(float(np.std(nilai, ddof=0)), 6),
            "min": round(float(np.min(nilai)), 6),
            "max": round(float(np.max(nilai)), 6),
        }

    # TAHAP 5: metrik PPKS (recall/fn_rate bisa None bila support=0 pada satu seed).
    for kunci in ("ppks_recall", "ppks_fn_rate"):
        nilai_ppks = [h["metrik"].get(kunci) for h in hasil_per_seed]
        nilai_ppks = [float(v) for v in nilai_ppks if v is not None]
        if nilai_ppks:
            ringkas[kunci] = {
                "mean": round(float(np.mean(nilai_ppks)), 6),
                "std": round(float(np.std(nilai_ppks, ddof=0)), 6),
                "min": round(float(np.min(nilai_ppks)), 6),
                "max": round(float(np.max(nilai_ppks)), 6),
                "n_seed_terukur": len(nilai_ppks),
            }
    ringkas["ppks_false_negative_total"] = int(
        sum(int(h["metrik"].get("ppks_false_negative") or 0) for h in hasil_per_seed)
    )
    ringkas["ppks_support_total"] = int(
        sum(int(h["metrik"].get("ppks_support") or 0) for h in hasil_per_seed)
    )

    # Tabel 3.10: metrik per kelas (mean ± std lintas seed) untuk 11 biro.
    if all("per_kelas" in h["metrik"] for h in hasil_per_seed):
        tabel_kelas: dict[str, Any] = {}
        for kelas in TAKSONOMI:
            p_v, r_v, f_v, s_v = [], [], [], []
            for h in hasil_per_seed:
                baris = next(
                    (b for b in h["metrik"]["per_kelas"] if b["kelas"] == kelas), None
                )
                if baris is None:
                    continue
                p_v.append(float(baris["precision"]))
                r_v.append(float(baris["recall"]))
                f_v.append(float(baris["f1"]))
                s_v.append(int(baris["support"]))
            if not p_v:
                continue
            tabel_kelas[kelas] = {
                "precision_mean": round(float(np.mean(p_v)), 6),
                "precision_std": round(float(np.std(p_v, ddof=0)), 6),
                "recall_mean": round(float(np.mean(r_v)), 6),
                "recall_std": round(float(np.std(r_v, ddof=0)), 6),
                "f1_mean": round(float(np.mean(f_v)), 6),
                "f1_std": round(float(np.std(f_v, ddof=0)), 6),
                "support_total": int(sum(s_v)),
            }
        ringkas["per_kelas_11"] = tabel_kelas

    # Confusion matrix: jumlahkan lintas seed (label sama) + simpan per seed.
    total_cm = np.zeros((len(TAKSONOMI), len(TAKSONOMI)), dtype=int)
    for h in hasil_per_seed:
        total_cm += np.asarray(h["metrik"]["confusion_matrix_11x11"]["matrix"], dtype=int)

    return {
        "n_seed": len(hasil_per_seed),
        "seed": [h["seed"] for h in hasil_per_seed],
        "metrik": ringkas,
        "confusion_matrix_11x11": {
            "labels": TAKSONOMI,
            "matrix_jumlah_lintas_seed": total_cm.tolist(),
            "catatan": "Confusion matrix dijumlahkan, bukan dirata-rata (rata-rata matriks tidak bermakna).",
        },
    }


# ------------------------------------------------------------------- run
def muat_data_evaluasi(eval_target: str, skenario: str) -> list[dict[str, Any]]:
    """Tentukan set evaluasi sesuai `--eval-target`.

    `grouped_val`  : val sintetis grouped (default, selalu tersedia)
    `primary_val`  : val manusia (butuh data primer; menolak bila belum ada)
    `both`         : keduanya, dengan `primary_val` dilewati bila belum ada

    Untuk S1 (latih sintetis), menambahkan `primary_val` adalah cara mengukur
    RQ1 (domain shift sintetis -> nyata).
    """
    target = (eval_target or "grouped_val").lower()
    if target == "auto":
        target = "both" if ada_data_primer() else "grouped_val"
    if target not in {"grouped_val", "primary_val", "both"}:
        raise ValueError(
            f"--eval-target harus grouped_val|primary_val|both, dapat '{eval_target}'"
        )

    hasil: list[dict[str, Any]] = []
    if target in {"grouped_val", "both"}:
        df = _muat_csv(GROUPED_VAL)
        hasil.append(
            {
                "nama": "grouped_val",
                "label": "in-distribution sintetis",
                "df": df,
                "sintetis": True,
            }
        )

    if target in {"primary_val", "both"}:
        if not ada_data_primer():
            if target == "primary_val":
                raise DatasetTidakTersedia(
                    "Evaluasi pada val manusia diminta (--eval-target primary_val) tetapi "
                    f"dataset primer belum ada di {PRIMARY_VAL.parent}/. "
                    "Jalankan TAHAP 0 lebih dulu, atau pakai --eval-target grouped_val."
                )
            # target == both & data primer belum ada -> lewati dengan catatan
            print(
                "    [info] Val manusia belum tersedia; evaluasi domain shift dilewati. "
                "Setelah data primer siap, jalankan ulang dengan --eval-target both."
            )
            return hasil

        hasil.append(
            {
                "nama": "primary_val",
                "label": "out-of-template manusia (domain shift)",
                "df": _muat_csv(PRIMARY_VAL),
                "sintetis": False,
            }
        )
    return hasil


def _tulis_prediksi_per_baris(
    rows: list[dict[str, Any]], path: Path
) -> Path:
    """Tulis prediksi/logits per baris sebagai JSONL (jembatan ke S4 & stat_tests)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for baris in rows:
            f.write(json.dumps(baris, ensure_ascii=False) + "\n")
    return path


def jalankan_seed(
    skenario: str,
    model: str,
    seed: int,
    data: dict[str, pd.DataFrame],
    pemuat_model: Callable[[int], Any] | None = None,
    data_eval: list[dict[str, Any]] | None = None,
    out_dir_reliability: Path | None = None,
    spek_m2: Any = None,
    simpan_prediksi: bool = False,
    out_dir_prediksi: Path | None = None,
) -> dict[str, Any]:
    """Latih + evaluasi satu seed. `pemuat_model` memungkinkan injeksi MockModel."""
    train = data["train"]
    teks_train = train["text_masked"].astype(str).tolist()
    y_train = train["target_biro"].astype(str).tolist()

    groups = None
    if "family" in train.columns:
        groups = train["family"].astype(str).tolist()

    if spek_m2 is not None:
        # Seed tiap run harus mengikuti loop, bukan seed bawaan spek.
        from dataclasses import replace as _replace

        spek_m2 = _replace(spek_m2, seed=seed)

    if pemuat_model is not None:
        # Teruskan spek (bila ada) agar model tiruan bisa mencerminkan konfigurasi
        # yang benar-benar dipakai; loader lama (seed saja) tetap didukung.
        try:
            clf = pemuat_model(seed, spek_m2)
        except TypeError:
            clf = pemuat_model(seed)
    else:
        clf = buat_model(model, seed, groups=groups is not None, spek_m2=spek_m2)

    # Early stopping: S1 (latih sintetis) memakai grouped_val; S2/S3 (latih manusia)
    # memakai primary_val; fallback ke set evaluasi pertama bila preferensi tak ada.
    teks_val_es, label_val_es = None, None
    if data_eval:
        prefer = "grouped_val" if skenario == "S1" else "primary_val"
        rujukan = next((d for d in data_eval if d["nama"] == prefer), None)
        if rujukan is None:
            rujukan = data_eval[0]
        teks_val_es = rujukan["df"]["text_masked"].astype(str).tolist()
        label_val_es = rujukan["df"]["target_biro"].astype(str).tolist()

    try:
        clf.fit(
            teks_train,
            y_train,
            groups=groups,
            teks_val=teks_val_es,
            label_val=label_val_es,
        )
    except TypeError:
        # Model tanpa parameter validasi (mis. ModelM1)
        clf.fit(teks_train, y_train, groups=groups)

    # Evaluasi pada setiap set yang diminta (paling sedikit grouped_val).
    evaluasi = data_eval or [
        {
            "nama": "grouped_val",
            "label": "in-distribution sintetis",
            "df": data["val"],
            "sintetis": True,
        }
    ]

    per_set: dict[str, Any] = {}
    for s in evaluasi:
        df_eval = s["df"]
        teks_eval = df_eval["text_masked"].astype(str).tolist()
        y_eval = df_eval["target_biro"].astype(str).tolist()
        pred = [str(p) for p in clf.predict(teks_eval)]
        proba_raw = np.asarray(clf.predict_proba(teks_eval), dtype=float)
        proba = proba_matriks_11(proba_raw, list(clf.classes_))
        per_set[s["nama"]] = {
            "label": s["label"],
            "sintetis": s["sintetis"],
            "metrik": metrik_lengkap(y_eval, pred, proba),
            "conf_mean": round(float(proba.max(axis=1).mean()), 6),
        }
        if simpan_prediksi:
            logits = None
            if hasattr(clf, "predict_logits"):
                try:
                    logits = np.asarray(clf.predict_logits(teks_eval), dtype=float)
                except (RuntimeError, AttributeError):
                    logits = None
            respondent = (
                df_eval["respondent_id"].astype(str).tolist()
                if "respondent_id" in df_eval.columns
                else [None] * len(y_eval)
            )
            rows = []
            for i in range(len(y_eval)):
                rows.append(
                    {
                        "respondent_id": respondent[i],
                        "y_true": y_eval[i],
                        "y_pred": pred[i],
                        "conf": round(float(proba[i].max()), 6),
                        "correct": bool(pred[i] == y_eval[i]),
                        "proba": [round(float(v), 6) for v in proba[i]],
                        "logits": (
                            [round(float(v), 4) for v in logits[i]]
                            if logits is not None
                            else None
                        ),
                    }
                )
            dasar = Path(out_dir_prediksi) if out_dir_prediksi else Path(
                "experiments/results/research"
            )
            path_rows = _tulis_prediksi_per_baris(
                rows,
                dasar / f"{skenario}_{model}_seed{seed}_{s['nama']}.rows.jsonl",
            )
            per_set[s["nama"]]["prediksi_per_baris"] = str(path_rows)
        if out_dir_reliability is not None:
            # TAHAP 5: reliability diagram 15 bin (JSON + PNG) per set evaluasi.
            from ml.research.reliability import diagram_lengkap

            diag = diagram_lengkap(
                proba,
                y_eval,
                y_pred=pred,
                out_dir=out_dir_reliability,
                prefiks=f"reliability_{skenario}_{model}_seed{seed}_{s['nama']}",
                judul=f"Reliability {skenario}/{model} seed {seed} — {s['nama']}",
            )
            per_set[s["nama"]]["reliability"] = {
                "png": diag["png_path"],
                "json": diag["json_path"],
                "ece_15bin": diag["ece_15bin"],
            }

    utama = per_set.get("grouped_val") or next(iter(per_set.values()))
    return {
        "skenario": skenario,
        "model": model,
        "seed": seed,
        "metrik": utama["metrik"],  # kompatibilitas: metrik set utama
        "evaluasi": per_set,
        "conf_mean": utama["conf_mean"],
        "n_train": len(teks_train),
        "n_val": utama["metrik"]["n"],
        "groups_dipakai": groups is not None,
    }


def latih_eval_m2_satu(
    spek: Any,
    data: dict[str, pd.DataFrame],
    data_eval: list[dict[str, Any]],
    pemuat_model: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Satu kombinasi Tabel 3.9: latih pada train, evaluasi pada set val pertama.

    `pemuat_model(seed, spek)` bila ingin injeksi model tiruan (unit test);
    tanpa itu memakai `buat_model` (torch nyata, GPU).
    """
    train = data["train"]
    teks_train = train["text_masked"].astype(str).tolist()
    y_train = train["target_biro"].astype(str).tolist()
    groups = train["family"].astype(str).tolist() if "family" in train.columns else None

    if pemuat_model is not None:
        clf = pemuat_model(spek.seed, spek)
    else:
        clf = buat_model("m2", spek.seed, groups=groups is not None, spek_m2=spek)

    rujukan = data_eval[0]
    df_val = rujukan["df"]
    teks_val = df_val["text_masked"].astype(str).tolist()
    y_val = df_val["target_biro"].astype(str).tolist()

    try:
        clf.fit(
            teks_train,
            y_train,
            groups=groups,
            teks_val=teks_val,
            label_val=y_val,
        )
    except TypeError:
        clf.fit(teks_train, y_train, groups=groups)

    pred = [str(x) for x in clf.predict(teks_val)]
    proba = proba_matriks_11(
        np.asarray(clf.predict_proba(teks_val), dtype=float), list(clf.classes_)
    )
    m = metrik_lengkap(y_val, pred, proba)
    kunci_penuh = spek.kunci()
    return {
        "spek": spek.to_dict(),
        "kunci": kunci_penuh,
        # kunci konfigurasi TANPA seed: dasar ranking rata-rata lintas seed.
        "kunci_konfigurasi": kunci_penuh.rsplit("|seed=", 1)[0],
        "set_evaluasi": rujukan["nama"],
        "macro_f1": m["macro_f1"],
        "accuracy": m["accuracy"],
        "ece_15bin": m["ece_15bin"],
        "nll": m["nll"],
    }


def jalankan_sweep_m2(
    skenario: str,
    data: dict[str, pd.DataFrame],
    data_eval: list[dict[str, Any]],
    seeds: Sequence[int],
    pemuat_model: Callable[..., Any] | None = None,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Sapu 8 kombinasi Tabel 3.9 (lr x batch x max_length) pada train + val.

    Pemilih terbaik: Macro-F1 pada validation set tertinggi; tie-break lr
    terkecil (paling konservatif). Hasil ditulis ke
    `{scenario}_m2_sweep.json` — angka yang dipamerkan ke naskah WAJIB berasal
    dari berkas ini (Aturan #7: tidak mengarang hasil).
    """
    from dataclasses import replace

    from ml.research.m2_indobert import semua_kombinasi_spek

    hasil = []
    for seed in seeds:
        for spek_dasar in semua_kombinasi_spek(seed=seed):
            spek = replace(spek_dasar, seed=seed)
            hasil.append(latih_eval_m2_satu(spek, data, data_eval, pemuat_model))

    # Ranking per KONFIGURASI (bukan per seed): rata-rata Macro-F1 lintas seed
    # agar pemenang tidak bias ke satu seed.
    per_kunci: dict[str, list[dict[str, Any]]] = {}
    for baris in hasil:
        per_kunci.setdefault(baris["kunci_konfigurasi"], []).append(baris)

    ranking = []
    for kunci, daftar in per_kunci.items():
        nilai = [float(d["macro_f1"]) for d in daftar]
        ranking.append(
            {
                "kunci": kunci,
                "spek": daftar[0]["spek"],
                "n_seed": len(nilai),
                "macro_f1_mean": round(float(np.mean(nilai)), 6),
                "macro_f1_std": round(float(np.std(nilai, ddof=0)), 6),
                "accuracy_mean": round(float(np.mean([d["accuracy"] for d in daftar])), 6),
                "ece_15bin_mean": round(float(np.mean([d["ece_15bin"] for d in daftar])), 6),
                "nll_mean": round(float(np.mean([d["nll"] for d in daftar])), 6),
            }
        )
    ranking.sort(key=lambda r: (-r["macro_f1_mean"], r["spek"]["lr"]))

    ringkas = {
        "skenario": skenario,
        "n_kombinasi": len(hasil),
        "n_konfigurasi": len(ranking),
        "terbaik": ranking[0],
        "ranking_konfigurasi": ranking,
        "per_kombinasi": hasil,
        "_provenance": {
            "status": f"SWEEP_M2_{skenario}",
            "diukur": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "catatan": (
                "Sapuan Tabel 3.9: 8 kombinasi lr x batch x max_length. Pemilihan "
                "hanya pada validation set; held-out test tidak disentuh."
            ),
        },
    }
    path = simpan_json(ringkas, f"{skenario}_m2_sweep.json", out_dir=out_dir)
    ringkas["berkas"] = str(path)
    return ringkas


def main(argv: list[str] | None = None, pemuat_model=None) -> int:
    ap = argparse.ArgumentParser(description="Runner skenario S1/S2/S3 multi-seed (skripsi)")
    ap.add_argument("--scenario", required=True, choices=SKENARIO_VALID)
    ap.add_argument("--model", default="m1", choices=MODEL_VALID)
    ap.add_argument("--seeds", default=",".join(str(s) for s in SEED_DEFAULT))
    ap.add_argument("--out-dir", default=None, help="Default: experiments/results/research")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--lr", type=float, default=None, help="M2: learning rate Tabel 3.9 (2e-5/3e-5).")
    ap.add_argument("--batch-size", type=int, default=None, help="M2: batch size Tabel 3.9 (16/8).")
    ap.add_argument("--max-length", type=int, default=None, help="M2: max length Tabel 3.9 (128/256).")
    ap.add_argument("--epochs", type=int, default=None, help="M2: epoch Tabel 3.9 (3-5).")
    ap.add_argument(
        "--sweep-m2",
        action="store_true",
        help=(
            "Sapu 8 kombinasi Tabel 3.9 pada train+val lalu jalankan run terbaik "
            "(khusus --model m2)."
        ),
    )
    ap.add_argument(
        "--save-predictions",
        action="store_true",
        help=(
            "Simpan prediksi per baris (y_true, y_pred, proba, logits mentah, "
            "respondent_id) sebagai JSONL per set evaluasi ke --out-dir; "
            "jembatan resmi ke s4_selective & stat_tests."
        ),
    )
    ap.add_argument(
        "--reliability",
        action="store_true",
        help=(
            "Tulis reliability diagram 15 bin (JSON + PNG) per seed ke --out-dir "
            "(atau experiments/results/research/)."
        ),
    )
    ap.add_argument(
        "--eval-target",
        default="auto",
        choices=["auto", "grouped_val", "primary_val", "both"],
        help=(
            "Set evaluasi: grouped_val (sintetis, default bila data primer belum ada), "
            "primary_val (manusia — untuk mengukur domain shift RQ1), both, atau auto."
        ),
    )
    args = ap.parse_args(argv)

    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    if not seeds:
        print("[GAGAL] --seeds kosong.")
        return 2

    print(f"[1/4] Muat data skenario {args.scenario}")
    try:
        data = muat_skenario(args.scenario)
    except DatasetTidakTersedia as err:
        print(f"[GAGAL] {err}")
        return 3
    print(f"    train {len(data['train']):,} | val {len(data['val']):,}")
    print(
        "    profil sumber train: "
        f"{profil_dataset(data['train'].get('source', []))}"
    )

    # Bug 3: set evaluasi (grouped_val / primary_val / both) untuk domain shift.
    try:
        data_eval = muat_data_evaluasi(args.eval_target, args.scenario)
    except DatasetTidakTersedia as err:
        print(f"[GAGAL] {err}")
        return 3
    print("    evaluasi pada: " + ", ".join(f"{d['nama']} ({d['label']})" for d in data_eval))

    if args.dry_run:
        print(f"[dry-run] model={args.model} seeds={seeds} skenario={args.scenario}")
        print("    (tidak ada berkas ditulis)")
        return 0

    out_dir = Path(args.out_dir) if args.out_dir else None

    # Parameter M2 (Tabel 3.9) -> objek SpekM2 tervalidasi.
    spek_m2 = None
    if args.model == "m2":
        from ml.research.m2_indobert import SpekM2

        kwargs_spek: dict[str, Any] = {}
        if args.lr is not None:
            kwargs_spek["lr"] = args.lr
        if args.batch_size is not None:
            kwargs_spek["batch_size"] = args.batch_size
        if args.max_length is not None:
            kwargs_spek["max_length"] = args.max_length
        if args.epochs is not None:
            kwargs_spek["epochs"] = args.epochs
        if kwargs_spek:
            if pemuat_model is not None:
                # Unit test dengan model tiruan: validasi saja, tidak melatih.
                SpekM2(seed=SEED_DEFAULT[0], **kwargs_spek)
            else:
                spek_m2 = SpekM2(seed=SEED_DEFAULT[0], **kwargs_spek)

    # Sweep 8 kombinasi Tabel 3.9 sebelum run utama.
    if args.sweep_m2:
        if args.model != "m2":
            print("[GAGAL] --sweep-m2 hanya untuk --model m2.")
            return 2
        try:
            ringkas_sweep = jalankan_sweep_m2(
                args.scenario,
                data,
                data_eval,
                seeds,
                pemuat_model=pemuat_model,
                out_dir=out_dir,
            )
        except Exception as err:  # pragma: no cover - depends on torch
            print(f"[GAGAL] sweep: {err}")
            return 5
        print(
            f"[sweep] {ringkas_sweep['n_kombinasi']} kombinasi "
            f"({ringkas_sweep['n_konfigurasi']} konfigurasi) -> terbaik "
            f"macro-F1 {ringkas_sweep['terbaik']['macro_f1_mean']:.4f} "
            f"± {ringkas_sweep['terbaik']['macro_f1_std']:.4f} "
            f"({ringkas_sweep['terbaik']['kunci']})"
        )
        # Teruskan konfigurasi pemenang ke run utama, KECUALI parameter
        # dikunci manual lewat --lr/--batch-size/--max-length/--epochs.
        if spek_m2 is None:
            from ml.research.m2_indobert import SpekM2

            menang = ringkas_sweep["terbaik"]["spek"]
            spek_m2 = SpekM2(
                lr=menang["lr"],
                batch_size=menang["batch_size"],
                max_length=menang["max_length"],
                epochs=menang["epochs"],
                seed=seeds[0],
            )
            print(f"    [sweep] spek_m2 pemenang dipakai: {spek_m2.kunci()}")
        else:
            print("    [sweep] parameter manual dikunci; pemenang sweep TIDAK dipakai")

        if args.dry_run:
            return 0

    hasil_per_seed: list[dict[str, Any]] = []

    print(f"[2/4] Jalankan {len(seeds)} seed")
    for seed in seeds:
        hasil = jalankan_seed(
            args.scenario,
            args.model,
            seed,
            data,
            pemuat_model=pemuat_model,
            data_eval=data_eval,
            out_dir_reliability=out_dir if args.reliability else None,
            spek_m2=spek_m2,
            simpan_prediksi=args.save_predictions,
            out_dir_prediksi=out_dir,
        )
        hasil["_provenance"] = {
            "status": f"TAHAP2_{args.scenario}_{args.model}",
            "diukur": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "skenario": args.scenario,
            "model": args.model,
            "seed": seed,
            "profil_train": profil_dataset(data["train"].get("source", [])),
            "profil_val": profil_dataset(data["val"].get("source", [])),
            "catatan": (
                "Skenario S1 dilatih pada data SINTETIS; skor hanya sah untuk rezim "
                "in-distribution dan tidak boleh diklaim sebagai performa dunia nyata."
                if args.scenario == "S1"
                else f"Skenario {args.scenario} memakai data primer manusia (source=real)."
            ),
            "test_locked": "Tidak dibaca (Aturan Wajib #1).",
        }
        path = simpan_json(
            hasil, f"{args.scenario}_{args.model}_seed{seed}.json", out_dir=out_dir
        )
        print(f"    seed {seed}: macro-F1 {hasil['metrik']['macro_f1']:.4f} -> {path.name}")
        hasil_per_seed.append(hasil)

    print("[3/4] Agregasi mean ± std")
    ringkas = agregasi(hasil_per_seed)
    ringkas["_provenance"] = {
        "status": f"TAHAP2_{args.scenario}_{args.model}_SUMMARY",
        "diukur": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "skenario": args.scenario,
        "model": args.model,
        "seeds": seeds,
    }
    path = simpan_json(
        ringkas, f"{args.scenario}_{args.model}_summary.json", out_dir=out_dir
    )
    print(
        f"    macro-F1 {ringkas['metrik']['macro_f1']['mean']:.4f} "
        f"± {ringkas['metrik']['macro_f1']['std']:.4f}"
    )
    print(f"[4/4] Ditulis: {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
