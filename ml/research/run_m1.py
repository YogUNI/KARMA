"""Runner M1 (TAHAP 1): sapu grid, pilih via CV, latih final, laporkan.

Pemakaian:
    python -m ml.research.run_m1 --dry-run                 # validasi dataset & grid
    python -m ml.research.run_m1                           # jalankan penuh (train+val)
    python -m ml.research.run_m1 --max-baris 3000          # uji cepat

Sumber data default: `data/splits/train.csv` (latih) dan `data/splits/val.csv`
(validasi internal). Keduanya `source=template_generated` — laporan otomatis
mencatat itu agar skor tidak diklaim sebagai performa dunia nyata.

`data/splits/test_locked/` TIDAK PERNAH dibaca di skrip ini (tanpa opsi --final
sama sekali): evaluasi final dilakukan skrip terpisah atas instruksi eksplisit.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

if __name__ == "__main__" and __package__ is None:  # pragma: no cover - CLI
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ml.research.common import TAKSONOMI, profil_dataset, simpan_json  # noqa: E402
from ml.research.m1_baseline import (  # noqa: E402
    GRID_C,
    GRID_CLASS_WEIGHT,
    GRID_NGRAM,
    ModelM1,
    pilih_terbaik,
    sapu_grid,
)

ROOT = Path(__file__).resolve().parents[2]
# Revisi review: default memakai split GROUPED (per keluarga template), bukan
# split non-grouped yang membuat CV bocor pola template.
TRAIN_CSV = ROOT / "data" / "splits" / "grouped" / "train.csv"
VAL_CSV = ROOT / "data" / "splits" / "grouped" / "val.csv"


def _label_path(path: Path) -> str:
    """Path relatif ke repo bila memungkinkan, selain itu path absolut.

    Dipakai di laporan agar berkas sementara (mis. di tmp_path saat tes) tidak
    membuat `relative_to()` melempar ValueError.
    """
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def muat(path: Path, max_baris: int | None = None) -> pd.DataFrame:
    """Muat CSV latih/val. Menolak folder data terkunci (Aturan Wajib #1)."""
    from ml.research.common import assert_bukan_data_terkunci

    assert_bukan_data_terkunci(path, final=False)
    if not path.exists():
        raise FileNotFoundError(f"Berkas tidak ditemukan: {path}")
    df = pd.read_csv(path)
    if "text_masked" not in df.columns or "target_biro" not in df.columns:
        raise ValueError(f"{path.name} harus punya kolom text_masked & target_biro")
    df = df.dropna(subset=["text_masked", "target_biro"])
    df = df[df["target_biro"].isin(TAKSONOMI)]
    if max_baris:
        df = df.groupby("target_biro", group_keys=False).head(max(1, max_baris // len(TAKSONOMI)))
    return df


def grup_dari(df: pd.DataFrame) -> list[str] | None:
    """Ambil kolom `family` (keluarga template) sebagai groups bila tersedia."""
    if "family" in df.columns:
        return df["family"].astype(str).tolist()
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="TAHAP 1 — M1 TF-IDF + LinearSVC grid (skripsi)")
    ap.add_argument("--train", default=str(TRAIN_CSV))
    ap.add_argument("--val", default=str(VAL_CSV))
    ap.add_argument("--max-baris", type=int, default=None, help="Batasi baris per split (uji cepat)")
    ap.add_argument("--dry-run", action="store_true", help="Hanya validasi data & grid")
    ap.add_argument("--prefiks", default="m1", help="Prefiks nama berkas keluaran")
    ap.add_argument(
        "--out-dir",
        default=None,
        help="Folder keluaran (default: experiments/results/research). Dipakai tes agar tidak mengotori repo.",
    )
    ap.add_argument(
        "--tanpa-groups",
        action="store_true",
        help="Matikan StratifiedGroupKFold (hanya untuk pembanding; CV jadi bocor).",
    )
    args = ap.parse_args(argv)

    print("[1/4] Muat data")
    df_train = muat(Path(args.train), args.max_baris)
    df_val = muat(Path(args.val), args.max_baris)
    print(f"    train {len(df_train):,} baris | val {len(df_val):,} baris")

    profil_train = profil_dataset(df_train.get("source", []))
    profil_val = profil_dataset(df_val.get("source", []))
    print(f"    sumber train: {profil_train}")
    print(f"    sumber val  : {profil_val}")

    groups = None if args.tanpa_groups else grup_dari(df_train)
    strategi_cv = "StratifiedGroupKFold (groups=family)" if groups else "StratifiedKFold"
    n_keluarga = len(set(groups)) if groups else None
    print(f"    CV: {strategi_cv}" + (f" | {n_keluarga:,} keluarga template" if n_keluarga else ""))

    if args.dry_run:
        print("[dry-run] Grid yang akan disapu (Tabel 4.5):")
        for ng in GRID_NGRAM:
            for C in GRID_C:
                for cw in GRID_CLASS_WEIGHT:
                    print(f"    ngram={ng[0]}-{ng[1]} C={C:g} class_weight={cw}")
        total = len(GRID_NGRAM) * len(GRID_C) * len(GRID_CLASS_WEIGHT)
        print(f"    total {total} kombinasi")
        print("    (tidak ada berkas ditulis)")
        return 0

    print("[2/4] Sapu grid di DATA LATIH")
    hasil = sapu_grid(
        df_train["text_masked"].astype(str).tolist(),
        df_train["target_biro"].astype(str).tolist(),
        groups=groups,
    )
    for h in hasil:
        print(
            f"    {h.konfig.kunci():44} CV macro-F1 {h.cv_macro_f1_mean:.4f} ± {h.cv_macro_f1_std:.4f}"
        )

    terbaik = pilih_terbaik(hasil)
    print(f"[3/4] Terbaik via CV: {terbaik.konfig.kunci()} (macro-F1 {terbaik.cv_macro_f1_mean:.4f})")

    print("[4/4] Latih model final di data latih, evaluasi di val")
    model = ModelM1(terbaik.konfig).fit(
        df_train["text_masked"].astype(str).tolist(),
        df_train["target_biro"].astype(str).tolist(),
        groups=groups,
    )
    teks_val = df_val["text_masked"].astype(str).tolist()
    y_val = df_val["target_biro"].astype(str).tolist()
    pred = model.predict(teks_val)
    conf = model.confidence(teks_val)

    from sklearn.metrics import accuracy_score, f1_score

    correct = [(p == t) for p, t in zip(pred, y_val)]
    from ml.research.common import expected_calibration_error, high_confidence_error

    metrik_val = {
        "accuracy": round(float(accuracy_score(y_val, pred)), 6),
        "macro_f1": round(float(f1_score(y_val, pred, average="macro", zero_division=0)), 6),
        "ece_15bin": expected_calibration_error(conf, correct, n_bins=15),
        "high_confidence_error_gt_0_90": high_confidence_error(conf, correct, 0.90),
        "n": len(y_val),
    }
    print(
        f"    val: acc {metrik_val['accuracy']:.4f} | macro-F1 {metrik_val['macro_f1']:.4f} "
        f"| ECE {metrik_val['ece_15bin']:.4f}"
    )

    laporan = {
        "_provenance": {
            "status": "TAHAP1_M1_GRID",
            "gens": "Yoga Gusti Rachmadi — skripsi (mitigasi domain shift & overconfidence)",
            "diukur": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sumber_data": {
                "train": _label_path(Path(args.train)),
                "val": _label_path(Path(args.val)),
                "profil_train": profil_train,
                "profil_val": profil_val,
            },
            "cv": {
                "strategi": strategi_cv,
                "groups_kolom": "family" if groups else None,
                "n_keluarga": n_keluarga,
                "folds": 5,
            },
            "catatan": (
                "Kedua split berisi data SINTETIS (source=template_generated). Skor ini adalah "
                "performa in-distribution domain sintetis dan TIDAK BOLEH diklaim sebagai "
                "performa dunia nyata. Domain shift diukur terpisah pada data manusia (Tahap 2)."
            ),
            "anti_kebocoran": (
                "TF-IDF di-fit hanya pada data latih per fold; pemilihan hyperparameter memakai "
                "CV di data latih; bila kolom `family` tersedia CV memakai StratifiedGroupKFold "
                "sehingga satu keluarga template tidak pernah terbelah antara fold latih dan uji; "
                "kalibrasi memakai out-of-fold di data latih; val hanya dipakai melaporkan, bukan "
                "memilih; test_locked tidak dibaca."
            ),
            "test_locked": (
                "data/splits/test_locked/ TIDAK dibaca oleh skrip ini (Aturan Wajib #1). "
                "Evaluasi final dilakukan skrip terpisah atas instruksi eksplisit."
            ),
        },
        "grid": {
            "ngram_range": [list(ng) for ng in GRID_NGRAM],
            "C": list(GRID_C),
            "class_weight": list(GRID_CLASS_WEIGHT),
            "calibration": "sigmoid",
            "cv_folds": 5,
            "total_kombinasi": len(GRID_NGRAM) * len(GRID_C) * len(GRID_CLASS_WEIGHT),
        },
        "semua_konfigurasi": [h.to_dict() for h in hasil],
        "terpilih": terbaik.to_dict(),
        "evaluasi_val": metrik_val,
        "model_info": model.info(),
    }

    path = simpan_json(laporan, f"{args.prefiks}_gridsearch.json", out_dir=Path(args.out_dir) if args.out_dir else None)
    print(f"    Ditulis: {_label_path(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
