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
def buat_model(model: str, seed: int, groups: bool):
    """Bangun model sesuai nama. `m2` memakai MockModelM2 bila mock=True."""
    if model == "m1":
        from ml.research.m1_baseline import ModelM1, KonfigM1

        return ModelM1(KonfigM1(C=1.0, class_weight="balanced", ngram_range=(1, 2)), random_state=seed)
    if model == "m2":
        from ml.research.m2_indobert import SpekM2, latih_indobert  # noqa: F401

        # Model nyata memerlukan torch; runner akan memanggil latih_indobert
        # lewat `latih_dan_eval_m2`. Placeholder ini tidak dipakai langsung.
        raise RuntimeError("Gunakan latih_dan_eval_m2 untuk model m2.")
    if model == "m3":
        raise NotImplementedError(
            "M3 (IndoBERTweet) bersifat opsional di proposal dan belum diimplementasikan. "
            "Slot disediakan agar penambahan nanti tidak mengubah antarmuka runner."
        )
    raise ValueError(f"model harus salah satu dari {MODEL_VALID}, dapat {model}")


# ------------------------------------------------------------- metrik & agregasi
def metrik_lengkap(
    y_true: Sequence[str], y_pred: Sequence[str], confidence: Sequence[float]
) -> dict[str, Any]:
    """Metrik wajib: Macro-F1, Accuracy, ECE 15 bin, NLL, confusion matrix 11x11."""
    from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

    y_true = list(y_true)
    y_pred = list(y_pred)
    correct = [p == t for p, t in zip(y_pred, y_true)]

    # NLL dari probabilitas prediksi (confidence) vs kebenaran
    conf = np.clip(np.asarray(confidence, dtype=float), 1e-12, 1.0)
    nll = float(-np.mean(np.log(conf) * np.asarray(correct, dtype=float)))

    cm = confusion_matrix(y_true, y_pred, labels=TAKSONOMI)
    return {
        "n": len(y_true),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 6),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "ece_15bin": expected_calibration_error(confidence, correct, n_bins=15),
        "nll": round(nll, 6),
        "confusion_matrix_11x11": {
            "labels": TAKSONOMI,
            "matrix": cm.tolist(),
        },
    }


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
def jalankan_seed(
    skenario: str,
    model: str,
    seed: int,
    data: dict[str, pd.DataFrame],
    pemuat_model: Callable[[int], Any] | None = None,
) -> dict[str, Any]:
    """Latih + evaluasi satu seed. `pemuat_model` memungkinkan injeksi MockModel."""
    train = data["train"]
    val = data["val"]
    teks_train = train["text_masked"].astype(str).tolist()
    y_train = train["target_biro"].astype(str).tolist()
    teks_val = val["text_masked"].astype(str).tolist()
    y_val = val["target_biro"].astype(str).tolist()

    groups = None
    if "family" in train.columns:
        groups = train["family"].astype(str).tolist()

    if pemuat_model is not None:
        clf = pemuat_model(seed)
    else:
        clf = buat_model(model, seed, groups=groups is not None)

    clf.fit(teks_train, y_train, groups=groups)
    pred = [str(p) for p in clf.predict(teks_val)]
    conf = [float(c) for c in clf.confidence(teks_val)]

    return {
        "skenario": skenario,
        "model": model,
        "seed": seed,
        "metrik": metrik_lengkap(y_val, pred, conf),
        "n_train": len(teks_train),
        "n_val": len(teks_val),
        "groups_dipakai": groups is not None,
    }


def main(argv: list[str] | None = None, pemuat_model=None) -> int:
    ap = argparse.ArgumentParser(description="Runner skenario S1/S2/S3 multi-seed (skripsi)")
    ap.add_argument("--scenario", required=True, choices=SKENARIO_VALID)
    ap.add_argument("--model", default="m1", choices=MODEL_VALID)
    ap.add_argument("--seeds", default=",".join(str(s) for s in SEED_DEFAULT))
    ap.add_argument("--out-dir", default=None, help="Default: experiments/results/research")
    ap.add_argument("--dry-run", action="store_true")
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

    if args.dry_run:
        print(f"[dry-run] model={args.model} seeds={seeds} skenario={args.scenario}")
        print("    (tidak ada berkas ditulis)")
        return 0

    out_dir = Path(args.out_dir) if args.out_dir else None
    hasil_per_seed: list[dict[str, Any]] = []

    print(f"[2/4] Jalankan {len(seeds)} seed")
    for seed in seeds:
        hasil = jalankan_seed(args.scenario, args.model, seed, data, pemuat_model=pemuat_model)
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
