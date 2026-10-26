import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# SCRIPT OTOMASI SINKRONISASI DATASET KAGGLE KARMA (CI/CD DATA PIPELINE)
# Menjamin format kelas dunia (Gold-Standard Usability 10.0):
# 1. indonesian_campus_complaints_44k.csv (Master) di root untuk pratinjau tabel interaktif
# 2. train.csv (80%) dan val.csv (20%) di root
# 3. 11 dataset biro & 4 leksikon kamus dengan skema kolom lengkap
# 4. Eksklusi README.md dan jsonl dari paket zip agar Data Explorer membuka CSV langsung
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
PUBLIC_STAGING_DIR = PROJECT_ROOT / "data" / "public_export"
META_PATH = PUBLIC_STAGING_DIR / "dataset-metadata.json"


def ensure_root_tabular_files():
    """Memastikan file tabular utama di root public_export sudah tersedia."""
    print("\n[PREP 1/3] Menyiapkan file master tabular di root staging...")
    master_csv = PUBLIC_STAGING_DIR / "indonesian_campus_complaints_44k.csv"
    train_csv = PUBLIC_STAGING_DIR / "train.csv"
    val_csv = PUBLIC_STAGING_DIR / "val.csv"

    if not master_csv.exists() or not train_csv.exists() or not val_csv.exists():
        import pandas as pd
        from sklearn.model_selection import train_test_split

        biro_files = sorted((PROJECT_ROOT / "data" / "biro").glob("dataset_*.csv"))
        if not biro_files:
            raise RuntimeError("File biro tidak ditemukan di data/biro!")

        dfs = [pd.read_csv(bf) for bf in biro_files]
        master_df = pd.concat(dfs, ignore_index=True)
        master_df.to_csv(master_csv, index=False, encoding="utf-8")

        train_df, val_df = train_test_split(
            master_df,
            test_size=0.20,
            random_state=42,
            stratify=master_df["target_biro"]
        )
        train_df.to_csv(train_csv, index=False, encoding="utf-8")
        val_df.to_csv(val_csv, index=False, encoding="utf-8")

        # Sinkronkan juga ke splits/
        splits_dir = PUBLIC_STAGING_DIR / "splits"
        splits_dir.mkdir(exist_ok=True)
        train_df.to_csv(splits_dir / "train.csv", index=False, encoding="utf-8")
        val_df.to_csv(splits_dir / "val.csv", index=False, encoding="utf-8")
        print(f" -> File master ({len(master_df):,} baris), train ({len(train_df):,} baris), val ({len(val_df):,} baris) siap di root.")
    else:
        print(" -> File master tabular di root sudah terverifikasi lengkap.")


def ensure_rich_metadata(dataset_id: str):
    """Menghasilkan dataset-metadata.json kaya dengan semua 18 skema file."""
    print("\n[PREP 2/3] Menghasilkan dataset-metadata.json dengan skema 18 file & 11 kolom...")
    from scripts.update_kaggle_presentation import (
        DESCRIPTION_MD,
        SUBTITLE,
        KEYWORDS,
        RESOURCES,
    )

    metadata = {
        "title": "Indonesian Campus Complaints & Aspirations (44K)",
        "id": dataset_id,
        "subtitle": SUBTITLE,
        "description": DESCRIPTION_MD,
        "keywords": KEYWORDS,
        "licenses": [{"name": "Attribution 4.0 International (CC BY 4.0)"}],
        "expectedUpdateFrequency": "quarterly",
        "userSpecifiedSources": "Universitas Mercu Buana (UMB) Academic NLP Research & Student Council Data",
        "resources": RESOURCES,
    }

    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=True)
    print(f" -> File metadata Kaggle dibuat di: {META_PATH} ({len(RESOURCES)} file schemas)")


def sync_to_kaggle():
    """Mengunggah dataset publik KARMA ke Kaggle secara terprogram."""
    print("=" * 70)
    print("🚀 SINKRONISASI DATASET KARMA KE KAGGLE (44.550 BARIS SANITIZED)")
    print("=" * 70)

    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
    except Exception as e:
        print(f"[AUTH ERROR] Gagal mengotentikasi ke Kaggle API: {e}")
        return False

    # Dapatkan username Kaggle aktif
    username = getattr(api, "config_values", {}).get("username")
    if not username:
        username = api.get_config_value("username")
    if not username:
        username = "yogagustirachmadi"

    print(f"[AUTH] Autentikasi Kaggle berhasil! Pengguna: @{username}")

    slug = "indonesian-campus-complaints"
    dataset_id = f"{username}/{slug}"

    ensure_root_tabular_files()
    ensure_rich_metadata(dataset_id)

    # Pola ignore agar Kaggle hanya menerima file tabular & leksikon bersih
    # README.md di-ignore dari zip agar Kaggle Data Explorer otomatis membuka CSV master
    ignore_patterns = [
        ".git",
        ".git/**",
        ".git*",
        ".ipynb_checkpoints",
        ".DS_Store",
        "README.md",
        "jsonl",
        "jsonl/**",
        "splits",
        "splits/**",
    ]

    print(f"\n[KAGGLE] Memeriksa status dataset '{dataset_id}' di server Kaggle...")
    dataset_exists = False
    try:
        status_res = api.dataset_status(dataset_id)
        if status_res and "ready" in str(status_res).lower():
            dataset_exists = True
            print(f"[KAGGLE] Dataset ditemukan di Kaggle (Status: {status_res}).")
    except Exception:
        print("[KAGGLE] Dataset belum terdaftar. Menyiapkan inisialisasi dataset baru...")

    if dataset_exists:
        print("\n[UPLOAD] Mengunggah versi pembaruan baru ke Kaggle (dir_mode='zip')...")
        version_notes = "Version 3: Interactive Tabular Explorer, Master 44.5K Corpus at Root, 18-File Column Schemas, and Community Research Challenges"
        res = api.dataset_create_version(
            folder=str(PUBLIC_STAGING_DIR),
            version_notes=version_notes,
            quiet=False,
            convert_to_csv=False,
            dir_mode="zip",
            ignore_patterns=ignore_patterns,
        )
    else:
        print("\n[UPLOAD] Membuat dataset publik baru di Kaggle (public=True, dir_mode='zip')...")
        res = api.dataset_create_new(
            folder=str(PUBLIC_STAGING_DIR),
            public=True,
            quiet=False,
            convert_to_csv=False,
            dir_mode="zip",
            ignore_patterns=ignore_patterns,
        )

    print(f"[STATUS RES]: {res}")

    # Perbarui juga metadata presentasi via API metadata update
    print("\n[METADATA UPDATE] Menyinkronkan metadata presentasi & banner ke Kaggle...")
    try:
        api.dataset_metadata_update(dataset_id, str(PUBLIC_STAGING_DIR))
        print("[METADATA UPDATE] Berhasil menyinkronkan metadata presentasi.")
    except Exception as e:
        print(f"[METADATA UPDATE WARN] {e}")

    dataset_url = f"https://www.kaggle.com/datasets/{dataset_id}"
    print("\n" + "=" * 70)
    print("🎉 SUKSES! Dataset KARMA berhasil diunggah ke Kaggle:")
    print(f"👉 URL: {dataset_url}")
    print("=" * 70)
    return True


if __name__ == "__main__":
    success = sync_to_kaggle()
    sys.exit(0 if success else 1)
