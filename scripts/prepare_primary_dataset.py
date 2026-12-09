"""TAHAP 0 — bersihkan ekspor kuesioner mentah menjadi `data/primary/processed.csv`.

Contoh:
    python scripts/prepare_primary_dataset.py --input "data/raw/kuesioner_gelombang2.csv"
    python scripts/prepare_primary_dataset.py --input ekspor.csv --dry-run

Keluarannya ZERO PII: identitas responden diganti `respondent_id` (hash), teks
disamarkan lewat masking kanonik backend, dan `text_raw` TIDAK ditulis kecuali
`--simpan-teks-mentah` (hanya untuk verifikasi manual; berkas itu di-gitignore).

Verifikasi manual PII tetap wajib: baris dengan `manual_pii_checked=False`
membuat split final menolak berjalan (kecuali flag uji).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research.primary_pipeline import (  # noqa: E402
    muat_ekspor,
    proses_mentah,
    simpan_persiapan,
)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="TAHAP 0: bersihkan ekspor kuesioner mentah (zero PII)."
    )
    ap.add_argument("--input", required=True, help="Ekspor Google Form (CSV).")
    ap.add_argument(
        "--out",
        default=str(ROOT / "data" / "primary" / "processed.csv"),
        help="Berkas keluaran teranotasi (default: data/primary/processed.csv).",
    )
    ap.add_argument(
        "--izinkan-belum-verifikasi",
        action="store_true",
        help=(
            "(Uji/dummy) izinkan PENULISAN processed.csv walau manual_pii_checked=False. "
            "Status kolom tetap False — flag ini TIDAK menandai data sudah terverifikasi."
        ),
    )
    ap.add_argument(
        "--simpan-teks-mentah",
        action="store_true",
        help="Tambahkan text_raw untuk verifikasi manual (berkas harus di-gitignore).",
    )
    ap.add_argument("--dry-run", action="store_true", help="Hitung ringkasan, tidak menulis.")
    args = ap.parse_args(argv)

    try:
        df = muat_ekspor(args.input)
    except Exception as err:  # GalatSkema / FileNotFoundError
        print(f"[GAGAL] {err}")
        return 2

    try:
        hasil, ringkasan = proses_mentah(
            df,
            izinkan_belum_verifikasi=args.izinkan_belum_verifikasi,
            simpan_teks_mentah=args.simpan_teks_mentah,
        )
    except Exception as err:
        print(f"[GAGAL] {err}")
        return 2

    print("[RINGKASAN PEMBERSIHAN]")
    for kunci in (
        "n_mentah",
        "n_non_consent_dibuang",
        "n_kosong_dibuang",
        "n_duplikat_dibuang",
        "n_sah_setelah_bersih",
        "kappa_anotasi",
        "kesepakatan_mentah_persen",
        "n_dinilai_kappa",
        "manual_pii_checked",
        "belum_verifikasi",
        "zero_pii",
    ):
        print(f"    {kunci}: {ringkasan.get(kunci)}")

    if ringkasan.get("_peringatan"):
        print(f"    PERINGATAN: {ringkasan['_peringatan']}")

    if args.dry_run:
        print("[dry-run] tidak ada berkas ditulis.")
        return 0

    if ringkasan["belum_verifikasi"] and not args.izinkan_belum_verifikasi:
        print(
            "[GAGAL] Masih ada baris belum `manual_pii_checked`. Verifikasi manual "
            "PII lebih dulu, atau jalankan dengan --izinkan-belum-verifikasi hanya "
            "untuk data uji/dummy."
        )
        return 4

    tujuan = simpan_persiapan(
        hasil,
        ringkasan,
        Path(args.out),
        ringkasan_out=ROOT
        / "experiments"
        / "results"
        / "research"
        / "primary_prepare_summary.json",
    )
    print(f"[OK] ditulis: {tujuan}")
    if ringkasan["belum_verifikasi"]:
        print(
            f"     CATATAN: {ringkasan['belum_verifikasi']} baris masih "
            "`manual_pii_checked=False` — berkas ini ditulis UNTUK dicek manual; "
            "split final tetap ditolak sampai kolom itu diisi eksplisit."
        )
    print("     ringkasan: experiments/results/research/primary_prepare_summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
