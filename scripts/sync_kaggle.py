import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# SCRIPT OTOMASI SINKRONISASI DATASET KAGGLE KARMA (CI/CD DATA PIPELINE)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_STAGING_DIR = PROJECT_ROOT / "data" / "public_export"
META_PATH = PUBLIC_STAGING_DIR / "dataset-metadata.json"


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
    username = getattr(api, 'config_values', {}).get('username')
    if not username:
        # Fallback coba dari config
        username = api.get_config_value("username")
    if not username:
        username = "yogagustirachmadi"

    print(f"[AUTH] Autentikasi Kaggle berhasil! Pengguna: @{username}")

    slug = "indonesian-campus-complaints"
    dataset_id = f"{username}/{slug}"

    # Siapkan file dataset-metadata.json di staging (pastikan mempertahankan rich metadata)
    if not META_PATH.exists() or "subtitle" not in json.loads(META_PATH.read_text(encoding="utf-8")):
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
        print(f"[METADATA] File metadata Kaggle dibuat di: {META_PATH}")
    else:
        print(f"[METADATA] Menggunakan file metadata kaya yang sudah ada di: {META_PATH}")

    # Periksa apakah dataset sudah ada di akun Kaggle
    print(f"[KAGGLE] Memeriksa status dataset '{dataset_id}' di server Kaggle...")
    dataset_exists = False
    try:
        status_res = api.dataset_status(dataset_id)
        if status_res and "ready" in str(status_res).lower():
            dataset_exists = True
            print(f"[KAGGLE] Dataset ditemukan di Kaggle (Status: {status_res}).")
    except Exception:
        print("[KAGGLE] Dataset belum terdaftar. Menyiapkan inisialisasi dataset baru...")

    ignore_patterns = [".git", ".git/**", ".git*", ".ipynb_checkpoints", ".DS_Store"]

    if dataset_exists:
        print("[UPLOAD] Mengunggah versi pembaruan baru ke Kaggle...")
        res = api.dataset_create_version(
            folder=str(PUBLIC_STAGING_DIR),
            version_notes="Pembaruan korpus 44.550 baris: 11 biro UMB, stratified splits, dan leksikon slang",
            quiet=False,
            convert_to_csv=False,
            dir_mode="zip",
            ignore_patterns=ignore_patterns,
        )
    else:
        print("[UPLOAD] Membuat dataset publik baru di Kaggle (public=True, dir_mode='zip')...")
        res = api.dataset_create_new(
            folder=str(PUBLIC_STAGING_DIR),
            public=True,
            quiet=False,
            convert_to_csv=False,
            dir_mode="zip",
            ignore_patterns=ignore_patterns,
        )

    print(f"[STATUS RES]: {res}")
    dataset_url = f"https://www.kaggle.com/datasets/{dataset_id}"
    print("\n" + "=" * 70)
    print(f"🎉 SUKSES! Dataset KARMA berhasil diunggah ke Kaggle:")
    print(f"👉 URL: {dataset_url}")
    print("=" * 70)
    return True


if __name__ == "__main__":
    success = sync_to_kaggle()
    sys.exit(0 if success else 1)
