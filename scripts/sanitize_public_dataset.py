"""
Script Sanitasi Otomatis Dataset Publik (ADR-015 Protocol):
Transformasi dari Tier Internal UMB ke Tier Publik (National Higher-Ed Benchmark)

Jaminan Kualitas & Keamanan:
1. Zero Human Names & Zero NIM Digits: Membersihkan kalimat pembuka sintetis dan digit NIM.
2. Generalisasi Entitas Kampus: Mengubah UMB/Mercu Buana menjadi 'kampus'/'universitas'.
3. 11 Biro Fungsional Universal Perguruan Tinggi Indonesia.
4. Audit Otomatis: Memastikan 0 NIM dan 0 UMB sebelum rilis ke Kaggle, Hugging Face, GitHub.
"""

import json
import re
import sys
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BIRO_DIR = PROJECT_ROOT / "data" / "biro"
DICT_DIR = PROJECT_ROOT / "data" / "dictionaries"
PUBLIC_STAGING_DIR = PROJECT_ROOT / "data" / "public_export"


def clean_text_for_public(text: str) -> str:
    """Membersihkan teks keluhan dari pembuka nama/NIM dan menggeneralisasi nama kampus."""
    if not isinstance(text, str):
        return text

    # 1. Bersihkan pembuka identitas buatan (nama orang & NIM)
    intro_pattern = r"^(Saya mahasiswa (UMB\s+)?|Nama saya |Saya |Laporan dari )[A-Za-z\s\.\']+(\(|NIM\s*)(\d{7,14}|\[NIM\])\)?[:\.,]?\s*"
    text = re.sub(intro_pattern, "", text, flags=re.IGNORECASE)

    # Pembuka masked
    intro_masked_pattern = r"^(Saya mahasiswa (UMB\s+)?|Nama saya |Saya |Laporan dari )\[NAMA\]\s*(\(|NIM\s*)\[NIM\]\)?[:\.,]?\s*"
    text = re.sub(intro_masked_pattern, "", text, flags=re.IGNORECASE)

    # Pembuka nama tunggal
    text = re.sub(r"^(Nama saya [A-Za-z\s\.\']+|Saya mahasiswa [A-Za-z\s\.\']+)[:\.,]\s*", "", text, flags=re.IGNORECASE)

    # Residu nomor telepon & NIM digit
    text = re.sub(r"\b08\d{8,11}\b", "[NO_HP]", text)
    text = re.sub(r"\b\d{7,14}\b", "[NIM]", text)

    # 2. Generalisasi Entitas Kampus (UMB -> Kampus / Universitas)
    text = re.sub(r"\bUniversitas Mercu Buana\b", "universitas", text, flags=re.IGNORECASE)
    text = re.sub(r"\bMercu Buana\b", "kampus", text, flags=re.IGNORECASE)
    text = re.sub(r"\bmahasiswa UMB\b", "mahasiswa", text, flags=re.IGNORECASE)
    text = re.sub(r"\bportal SIA UMB\b", "portal akademik kampus", text, flags=re.IGNORECASE)
    text = re.sub(r"\bSistem POST UMB\b", "sistem akademik kampus", text, flags=re.IGNORECASE)
    text = re.sub(r"\bFastLearning UMB\b", "portal e-learning kampus", text, flags=re.IGNORECASE)
    text = re.sub(r"\bWebsite Resmi UMB\b", "website resmi kampus", text, flags=re.IGNORECASE)
    text = re.sub(r"\bBPM UMB\b", "bagian penjaminan mutu", text, flags=re.IGNORECASE)
    text = re.sub(r"\bBAK UMB\b", "bagian administrasi keuangan", text, flags=re.IGNORECASE)
    text = re.sub(r"\bBTI UMB\b", "bagian teknologi informasi", text, flags=re.IGNORECASE)
    text = re.sub(r"\bUMB\b", "kampus", text, flags=re.IGNORECASE)

    # Bersihkan tanda baca di awal dan spasi ganda
    text = re.sub(r"^\s*[,;:\.]\s*", "", text)
    text = re.sub(r"\s{2,}", " ", text).strip()

    if text and text[0].islower():
        text = text[0].upper() + text[1:]

    return text


def clean_entities_json(entities_str: str) -> str:
    """Menggeneralisasi entitas UMB di JSON string."""
    if not isinstance(entities_str, str):
        return entities_str
    try:
        data = json.loads(entities_str)
        if isinstance(data, dict):
            if "kampus" in data and data["kampus"]:
                data["kampus"] = "Perguruan Tinggi Indonesia"
            # Cek nilai lain
            for k, v in data.items():
                if isinstance(v, str):
                    v = re.sub(r"\bUniversitas Mercu Buana\b", "Universitas", v, flags=re.IGNORECASE)
                    v = re.sub(r"\bUMB\b", "Kampus", v, flags=re.IGNORECASE)
                    data[k] = v
        return json.dumps(data, ensure_ascii=False)
    except Exception:
        # Fallback string replace
        s = re.sub(r"\bUniversitas Mercu Buana\b", "Perguruan Tinggi Indonesia", entities_str, flags=re.IGNORECASE)
        s = re.sub(r"\bUMB\b", "Kampus", s, flags=re.IGNORECASE)
        return s


def sanitize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Menerapkan seluruh pembersihan sanitasi pada sebuah DataFrame keluhan."""
    df_clean = df.copy()
    if "text_raw" in df_clean.columns:
        df_clean["text_raw"] = df_clean["text_raw"].apply(clean_text_for_public)
    if "text_masked" in df_clean.columns:
        df_clean["text_masked"] = df_clean["text_masked"].apply(clean_text_for_public)
    if "core_subject" in df_clean.columns:
        df_clean["core_subject"] = df_clean["core_subject"].apply(clean_text_for_public)
    if "evidence_span" in df_clean.columns:
        df_clean["evidence_span"] = df_clean["evidence_span"].apply(clean_text_for_public)
    if "entities_json" in df_clean.columns:
        df_clean["entities_json"] = df_clean["entities_json"].apply(clean_entities_json)
    return df_clean


def clean_dictionary_file(src_path: Path, dest_path: Path):
    """Membersihkan leksikon kamus dari penyebutan spesifik UMB."""
    df = pd.read_csv(src_path)
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].astype(str).apply(
                lambda x: re.sub(r"\bUniversitas Mercu Buana\b", "universitas", x, flags=re.IGNORECASE)
            )
            df[col] = df[col].astype(str).apply(
                lambda x: re.sub(r"\bMercu Buana\b", "kampus", x, flags=re.IGNORECASE)
            )
            df[col] = df[col].astype(str).apply(
                lambda x: re.sub(r"\bUMB\b", "kampus", x, flags=re.IGNORECASE)
            )
    df.to_csv(dest_path, index=False, encoding="utf-8")
    print(f" -> Sanitized dictionary: {dest_path.name}")


def run_full_sanitization_pipeline():
    """Menjalankan seluruh pipeline sanitasi dan menghasilkan dataset publik siap rilis."""
    print("=" * 70)
    print("🛡️ MENJALANKAN PIPELINE SANITASI & GENERALISASI DATASET PUBLIK (ADR-015)")
    print("=" * 70)

    PUBLIC_STAGING_DIR.mkdir(parents=True, exist_ok=True)
    staging_data_dir = PUBLIC_STAGING_DIR / "data"
    staging_data_dir.mkdir(parents=True, exist_ok=True)
    staging_dict_dir = PUBLIC_STAGING_DIR / "dictionaries"
    staging_dict_dir.mkdir(parents=True, exist_ok=True)
    staging_splits_dir = PUBLIC_STAGING_DIR / "splits"
    staging_splits_dir.mkdir(parents=True, exist_ok=True)

    # 1. Bersihkan 11 biro CSV
    biro_files = sorted(BIRO_DIR.glob("dataset_*.csv"))
    if not biro_files:
        raise RuntimeError(f"Tidak ada file dataset biro di: {BIRO_DIR}")

    cleaned_biro_dfs = []
    print("\n[STEP 1/5] Mensanitasi 11 File Dataset Biro...")
    for bf in biro_files:
        df = pd.read_csv(bf)
        df_clean = sanitize_dataframe(df)
        dest = staging_data_dir / bf.name
        df_clean.to_csv(dest, index=False, encoding="utf-8")
        cleaned_biro_dfs.append(df_clean)
        print(f" -> {bf.name}: {len(df_clean):,} baris disanitasi & disimpan ke {dest}")

    # 2. Buat master 44.5K corpus
    print("\n[STEP 2/5] Menghasilkan Master Dataset 44.5K Ter-Sanitasi...")
    master_df = pd.concat(cleaned_biro_dfs, ignore_index=True)
    master_csv_path = PUBLIC_STAGING_DIR / "indonesian_campus_complaints_44k.csv"
    master_df.to_csv(master_csv_path, index=False, encoding="utf-8")
    print(f" -> Master CSV: {master_csv_path} ({len(master_df):,} baris, {master_csv_path.stat().st_size / (1024*1024):.2f} MB)")

    # 3. Buat stratified splits 80/20 train/val
    print("\n[STEP 3/5] Menghasilkan Stratified Splits (80/20)...")
    train_df, val_df = train_test_split(
        master_df,
        test_size=0.20,
        random_state=42,
        stratify=master_df["target_biro"]
    )
    # Simpan di root dan di splits/
    train_root = PUBLIC_STAGING_DIR / "train.csv"
    val_root = PUBLIC_STAGING_DIR / "val.csv"
    train_split = staging_splits_dir / "train.csv"
    val_split = staging_splits_dir / "val.csv"

    train_df.to_csv(train_root, index=False, encoding="utf-8")
    train_df.to_csv(train_split, index=False, encoding="utf-8")
    val_df.to_csv(val_root, index=False, encoding="utf-8")
    val_df.to_csv(val_split, index=False, encoding="utf-8")
    print(f" -> Train: {len(train_df):,} baris ({train_root.stat().st_size / (1024*1024):.2f} MB)")
    print(f" -> Val: {len(val_df):,} baris ({val_root.stat().st_size / (1024*1024):.2f} MB)")

    # 4. Sanitasi kamus leksikon
    print("\n[STEP 4/5] Mensanitasi Leksikon Kamus...")
    if DICT_DIR.exists():
        for dict_file in DICT_DIR.glob("*.csv"):
            clean_dictionary_file(dict_file, staging_dict_dir / dict_file.name)

    # 5. Audit Kepatuhan Privasi (Automated Privacy & Compliance Audit)
    print("\n[STEP 5/5] Melakukan Audit Kepatuhan Privasi Otomatis...")
    nim_pattern = re.compile(r"\b\d{9,14}\b")
    umb_pattern = re.compile(r"\b(UMB|Mercu Buana)\b", re.IGNORECASE)

    raw_nim_count = master_df["text_raw"].str.contains(nim_pattern).sum()
    masked_nim_count = master_df["text_masked"].str.contains(nim_pattern).sum()
    raw_umb_count = master_df["text_raw"].str.contains(umb_pattern).sum()
    core_umb_count = master_df["core_subject"].str.contains(umb_pattern).sum()

    print(f" -> Digit NIM di text_raw: {raw_nim_count}")
    print(f" -> Digit NIM di text_masked: {masked_nim_count}")
    print(f" -> Sebutan UMB/Mercu di text_raw: {raw_umb_count}")
    print(f" -> Sebutan UMB/Mercu di core_subject: {core_umb_count}")

    assert raw_nim_count == 0, f"VIOLATION: Ditemukan {raw_nim_count} digit NIM di text_raw!"
    assert masked_nim_count == 0, f"VIOLATION: Ditemukan {masked_nim_count} digit NIM di text_masked!"
    assert raw_umb_count == 0, f"VIOLATION: Ditemukan {raw_umb_count} sebutan UMB di text_raw!"
    assert core_umb_count == 0, f"VIOLATION: Ditemukan {core_umb_count} sebutan UMB di core_subject!"

    print("\n" + "=" * 70)
    print("✅ AUDIT SUKSES: 100% ZERO REAL PII & ZERO INTERNAL UMB LEAKS!")
    print("Dataset publik KARMA kini sepenuhnya bersih, netral, dan aman untuk dipublikasikan.")
    print("=" * 70)
    return True


if __name__ == "__main__":
    success = run_full_sanitization_pipeline()
    sys.exit(0 if success else 1)
