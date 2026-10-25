import csv
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = PROJECT_ROOT / "data" / "public_export"

EXPECTED_COLUMNS = [
    "id", "text_raw", "text_masked", "target_biro", "topic_category",
    "core_subject", "entities_json", "evidence_span", "priority",
    "emotion", "linguistic_style"
]

EXPECTED_BIROS = [
    "BAP", "ULT", "BPM", "BSP", "BTI", "BAK", "BIMA", "PPKS", "HUMAS", "PERPUS", "BKP"
]

BANNED_SECRET_PATTERNS = [
    re.compile(r"AIzaSy[A-Za-z0-9-_]{33}"),           # Google API Key
    re.compile(r"sk-[A-Za-z0-9]{20,T}"),             # OpenAI Key
    re.compile(r"hf_[A-Za-z0-9]{30,}"),               # HuggingFace Token
    re.compile(r"postgresql(\+psycopg)?://", re.I),  # Database URL
    re.compile(r"karma_pass", re.I),                  # DB Password
    re.compile(r"supersecret_karma_key", re.I),       # JWT Secret
    re.compile(r"JWT_SECRET", re.I),
]

BANNED_EXPLICIT_VULGAR = [
    "pemerkosaan brutal", "telanjang paksa", "konten pornografi"
]


def audit_public_dataset():
    print("=" * 75)
    print("🔍 AUDIT & SIMULASI VALIDASI SANITASI DATASET PUBLIK KARMA")
    print("   Target: data/public_export/ (Hugging Face, GitHub, Kaggle)")
    print("=" * 75)

    if not PUBLIC_DIR.exists():
        print(f"❌ Direktori publik tidak ditemukan: {PUBLIC_DIR}")
        return False

    all_passed = True
    audit_report = {
        "files_checked": 0,
        "total_rows": 0,
        "biro_counts": {},
        "secrets_found": 0,
        "test_lock_leaks": 0,
        "ppks_violations": 0,
        "column_mismatches": 0,
        "empty_masked_cells": 0,
    }

    # --------------------------------------------------------------------------
    # 1. PERIKSA KEBERADAAN SPLIT TERKUNCI (AGENTS.md ATURAN #1 - TIDAK BOLEH BOCOR)
    # --------------------------------------------------------------------------
    print("\n[CHECK 1/6] Memeriksa Isolasi Data Uji Terkunci (test_locked)...")
    splits_dir = PUBLIC_DIR / "splits"
    if splits_dir.exists():
        split_files = [f.name for f in splits_dir.glob("*.csv")]
        print(f" -> File di splits/: {split_files}")
        for f in split_files:
            if "test" in f.lower() or "locked" in f.lower():
                print(f" ❌ PELANGGARAN ATURAN #1: File uji terkunci ditemukan di publik: {f}")
                audit_report["test_lock_leaks"] += 1
                all_passed = False
        if audit_report["test_lock_leaks"] == 0:
            print(" ✅ AMAN: data/splits/test_locked/ terisolasi 100%, TIDAK ADA file uji di folder publik.")
    else:
        print(" ⚠️ Folder splits tidak ditemukan di public_export.")

    # --------------------------------------------------------------------------
    # 2. AUDIT ZERO INTERNAL SECRETS (API KEYS, DB CREDENTIALS, JWT)
    # --------------------------------------------------------------------------
    print("\n[CHECK 2/6] Memeriksa Kebocoran Rahasia Internal (Secrets Audit)...")
    secret_findings = []
    for p in PUBLIC_DIR.rglob("*"):
        if p.is_file() and not p.name.endswith((".png", ".jpg", ".jpeg", ".webp")):
            if ".git" in p.parts:
                continue
            audit_report["files_checked"] += 1
            try:
                content = p.read_text(encoding="utf-8", errors="ignore")
                for pat in BANNED_SECRET_PATTERNS:
                    matches = pat.findall(content)
                    if matches:
                        secret_findings.append((p.relative_to(PUBLIC_DIR), str(matches[0])[:15] + "..."))
            except Exception as e:
                print(f" -> Error reading {p.name}: {e}")

    if secret_findings:
        print(f" ❌ DITEMUKAN RAHASIA INTERNAL:")
        for sf in secret_findings:
            print(f"    - {sf[0]}: {sf[1]}")
        audit_report["secrets_found"] += len(secret_findings)
        all_passed = False
    else:
        print(" ✅ AMAN: 0 Rahasia internal ditemukan (Zero API Key, Zero DB URL, Zero Password, Zero JWT).")

    # --------------------------------------------------------------------------
    # 3. AUDIT DATA BIRO (STRUKTUR 11 KOLOM, NULL VALUES, ROW COUNTS)
    # --------------------------------------------------------------------------
    print("\n[CHECK 3/6] Memeriksa Integritas 11 File Dataset Biro...")
    data_dir = PUBLIC_DIR / "data"
    if not data_dir.exists():
        print(f" ❌ Direktori data tidak ditemukan di {data_dir}")
        return False

    biro_files = sorted(list(data_dir.glob("dataset_*.csv")))
    print(f" -> Ditemukan {len(biro_files)} file CSV dataset biro:")

    for bf in biro_files:
        with open(bf, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            if fieldnames != EXPECTED_COLUMNS:
                print(f" ❌ Kolom tidak sesuai di {bf.name}: {fieldnames}")
                audit_report["column_mismatches"] += 1
                all_passed = False

            rows = list(reader)
            row_count = len(rows)
            audit_report["total_rows"] += row_count

            # Hitung per biro
            biro_name = bf.stem.replace("dataset_", "").split("_")[0].upper()
            audit_report["biro_counts"][bf.name] = row_count

            for i, r in enumerate(rows):
                if not r.get("text_masked"):
                    audit_report["empty_masked_cells"] += 1
                    all_passed = False
                
                # Check PPKS sanitization
                if r.get("target_biro") == "PPKS" or r.get("topic_category") == "KSJ":
                    raw_lower = r.get("text_raw", "").lower()
                    for bw in BANNED_EXPLICIT_VULGAR:
                        if bw in raw_lower:
                            print(f" ❌ PPKS vulgar violation di {r.get('id')}: '{bw}'")
                            audit_report["ppks_violations"] += 1
                            all_passed = False

        print(f"    - {bf.name:<32}: {row_count:>5,} baris | Kolom 11/11 OK")

    print(f" -> Total baris data publik terverifikasi: {audit_report['total_rows']:,} baris.")

    # --------------------------------------------------------------------------
    # 4. AUDIT KAMUS LEKSIKON LUKMAN
    # --------------------------------------------------------------------------
    print("\n[CHECK 4/6] Memeriksa Keberadaan Kamus Leksikon Lukman...")
    dict_dir = PUBLIC_DIR / "dictionaries"
    if dict_dir.exists():
        dict_files = sorted(list(dict_dir.glob("*.csv")))
        print(f" -> Ditemukan {len(dict_files)} file kamus leksikon:")
        total_dict_entries = 0
        for df in dict_files:
            with open(df, mode="r", encoding="utf-8") as f:
                reader = csv.reader(f)
                count = sum(1 for _ in reader) - 1
                total_dict_entries += max(0, count)
                print(f"    - {df.name:<38}: {count:>6,} entri")
        print(f" -> Total entri kamus terverifikasi: {total_dict_entries:,} entri.")
    else:
        print(" ⚠️ Direktori dictionaries tidak ditemukan.")

    # --------------------------------------------------------------------------
    # 5. AUDIT JSONL SFT TUNING (GEMINI)
    # --------------------------------------------------------------------------
    print("\n[CHECK 5/6] Memeriksa File JSONL SFT Tuning...")
    jsonl_dir = PUBLIC_DIR / "jsonl"
    if jsonl_dir.exists():
        jsonl_files = sorted(list(jsonl_dir.glob("*.jsonl")))
        print(f" -> Ditemukan {len(jsonl_files)} file JSONL:")
        for jf in jsonl_files:
            with open(jf, mode="r", encoding="utf-8") as f:
                valid_lines = 0
                for line in f:
                    if line.strip():
                        json.loads(line)
                        valid_lines += 1
                print(f"    - {jf.name:<30}: {valid_lines:>6,} baris JSON valid")
    else:
        print(" ⚠️ Direktori jsonl tidak ditemukan.")

    # --------------------------------------------------------------------------
    # 6. AUDIT DATASET CARD & METADATA (README & JSON)
    # --------------------------------------------------------------------------
    print("\n[CHECK 6/6] Memeriksa Dataset Card & Metadata Publik...")
    readme = PUBLIC_DIR / "README.md"
    meta_json = PUBLIC_DIR / "dataset-metadata.json"
    cover_img = PUBLIC_DIR / "dataset-cover-image.png"

    if readme.exists():
        print(f" ✅ README.md (Hugging Face Dataset Card): Ditemukan ({readme.stat().st_size:,} byte)")
    else:
        print(" ❌ README.md tidak ditemukan!")
        all_passed = False

    if meta_json.exists():
        print(f" ✅ dataset-metadata.json (Kaggle Rich Metadata): Ditemukan ({meta_json.stat().st_size:,} byte)")
    else:
        print(" ❌ dataset-metadata.json tidak ditemukan!")
        all_passed = False

    if cover_img.exists():
        print(f" ✅ dataset-cover-image.png (Banner Publik): Ditemukan ({cover_img.stat().st_size:,} byte)")

    # --------------------------------------------------------------------------
    # REKAPITULASI HASIL AUDIT
    # --------------------------------------------------------------------------
    print("\n" + "=" * 75)
    print("📊 HASIL KESELURUHAN AUDIT DATASET PUBLIK KARMA:")
    print(f" - Status Lolos Audit     : {'✅ LOLOS 100% (BERSIH & SIAP SINKRONISASI)' if all_passed else '❌ GAGAL / PERLU PERBAIKAN'}")
    print(f" - Total Baris Data Publik : {audit_report['total_rows']:,} baris")
    print(f" - Kebocoran Data Uji (Test Lock): {audit_report['test_lock_leaks']} (Wajib 0)")
    print(f" - Kebocoran Secrets/Kunci : {audit_report['secrets_found']} (Wajib 0)")
    print(f" - Pelanggaran Konten PPKS: {audit_report['ppks_violations']} (Wajib 0)")
    print(f" - Ketidaksesuaian Kolom   : {audit_report['column_mismatches']} (Wajib 0)")
    print(f" - Sel Kosong di Masked   : {audit_report['empty_masked_cells']} (Wajib 0)")
    print("=" * 75)
    return all_passed


if __name__ == "__main__":
    success = audit_public_dataset()
    sys.exit(0 if success else 1)
