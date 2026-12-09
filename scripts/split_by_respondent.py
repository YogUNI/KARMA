"""TAHAP 0 — split data primer per `respondent_id` (bebas kebocoran antar-responden).

Contoh:
    python scripts/split_by_respondent.py
    python scripts/split_by_respondent.py --input data/primary/processed.csv --seed 42
    python scripts/split_by_respondent.py --izinkan-timpa   # menimpa test terkunci (hati-hati)

Menulis:
    data/primary/train.csv
    data/primary/val.csv
    data/splits/test_human_locked/test.csv   (+ checksum.sha256)
    experiments/results/research/primary_split_summary.json   (tanpa teks)

`data/splits/test_locked/` TIDAK PERNAH disentuh.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research.primary_pipeline import (  # noqa: E402
    SplitGagal,
    ringkas_split,
    split_per_responden,
    tulis_split,
)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="TAHAP 0: split per respondent_id (train/val/test_human_locked)."
    )
    ap.add_argument(
        "--input",
        default=str(ROOT / "data" / "primary" / "processed.csv"),
        help="Berkas teranotasi hasil prepare_primary_dataset.py.",
    )
    ap.add_argument(
        "--data-primary",
        default=str(ROOT / "data" / "primary"),
        help="Folder keluaran train/val.",
    )
    ap.add_argument(
        "--test-dir",
        default=str(ROOT / "data" / "splits" / "test_human_locked"),
        help="Folder data uji manusia terkunci.",
    )
    ap.add_argument("--test-frac", type=float, default=0.15)
    ap.add_argument("--val-frac", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--stratifikasi-kelas",
        action="store_true",
        help=(
            "Alokasikan split per kelas dominan responden agar kelas kritis (PPKS) "
            "tidak bersupport 0 di val/test pada N kecil (~300). Responden tetap utuh."
        ),
    )
    ap.add_argument(
        "--izinkan-timpa",
        action="store_true",
        help="Izinkan menimpa test_human_locked/test.csv yang sudah ada.",
    )
    ap.add_argument(
        "--izinkan-belum-verifikasi",
        action="store_true",
        help="(Uji/dummy) izinkan split walau manual_pii_checked masih False.",
    )
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    berkas = Path(args.input)
    if not berkas.exists():
        print(
            f"[GAGAL] {berkas} tidak ditemukan. Jalankan "
            "`python scripts/prepare_primary_dataset.py --input <ekspor.csv>` lebih dulu."
        )
        return 2

    df = pd.read_csv(berkas)
    try:
        splits = split_per_responden(
            df,
            test_frac=args.test_frac,
            val_frac=args.val_frac,
            seed=args.seed,
            izinkan_belum_verifikasi=args.izinkan_belum_verifikasi,
            stratifikasi_kelas=args.stratifikasi_kelas,
        )
    except SplitGagal as err:
        print(f"[GAGAL] {err}")
        return 3

    ringkas = ringkas_split(splits)
    for nama in ("train", "val", "test"):
        info = ringkas[nama]
        print(
            f"    {nama:5s}: {info['n']:5d} baris | {info['n_responden']:4d} responden "
            f"| kelas: {info['distribusi_kelas']}"
        )
    for peringatan in ringkas.get("peringatan_kelas", []):
        print(f"    [peringatan] {peringatan}")

    if args.dry_run:
        print("[dry-run] tidak ada berkas ditulis.")
        return 0

    try:
        paths = tulis_split(
            splits,
            data_primary=Path(args.data_primary),
            test_human_locked=Path(args.test_dir),
            izinkan_timpa=args.izinkan_timpa,
        )
    except SplitGagal as err:
        print(f"[GAGAL] {err}")
        return 4

    for kunci in ("train", "val", "test", "checksum", "ringkasan"):
        print(f"[OK] {kunci}: {paths[kunci]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
