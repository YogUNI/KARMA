"""Sanitasi ulang dataset publik KARMA (E-06).

Masalah yang diperbaiki dibanding versi lama:
1. Nama orang lolos (mis. "Haikal Al-Fatih" 44 baris) karena pola pembuka hanya
   mengenali awalan "Saya/Laporan dari".
2. Token `[NAMA]`/`[NIM]` tersisa (353 baris).
3. Domain kampus (mercubuana.ac.id) dan "Mercu Buana" lolos (992 & 168 baris).
4. Baris `test_locked` ikut terpublikasi (seluruh 44.550 baris diekspor).
5. Berkas JSONL SFT tidak pernah disanitasi.

Kebijakan baru:
- Sumber = `data/splits/train.csv` + `val.csv` (TIDAK memuat test_locked).
- Semua kolom teks + JSONL disanitasi dengan aturan yang sama.
- Verifikasi ketat: nama, token, UMB/domain, digit NIM, dan id test harus 0.

Pemakaian:
    python scripts/sanitize_public_dataset.py --dry-run   # laporan sebelum/sesudah
    python scripts/sanitize_public_dataset.py --apply     # tulis ulang ekspor + verifikasi
    python scripts/sanitize_public_dataset.py --verify    # audit berkas yang ada
"""
import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPLITS_DIR = PROJECT_ROOT / "data" / "splits"
DICT_DIR = PROJECT_ROOT / "data" / "dictionaries"
PUBLIC_DIR = PROJECT_ROOT / "data" / "public_export"
GEN_DIR = PROJECT_ROOT / "scripts"

TEXT_COLUMNS = ["text_raw", "text_masked", "core_subject", "evidence_span", "entities_json"]

# ---------------------------------------------------------------------------
# 1. Daftar nama sintetis (diambil dari STUDENT_NAMES pada generator)
# ---------------------------------------------------------------------------
FALLBACK_NAMES = [
    "Yoga Swadarma", "Haikal Al-Fatih", "Lukman Hakim", "Budi Santoso",
    "Dinda Ayu Lestari", "Tiara Safitri", "Muhammad Ilham", "Rizky Ramadhan",
]


def load_name_pool() -> list:
    """Ekstrak STUDENT_NAMES dari scripts/generate_*_dataset.py (tanpa mengeksekusinya)."""
    names = set(FALLBACK_NAMES)
    for gen in sorted(GEN_DIR.glob("generate_*_dataset.py")):
        try:
            src = gen.read_text(encoding="utf-8")
        except OSError:
            continue
        for block in re.findall(r"STUDENT_NAMES\s*=\s*\[(.*?)\]", src, flags=re.DOTALL):
            for name in re.findall(r'"([A-Z][A-Za-z\'\.]+(?:\s+[A-Z][A-Za-z\'\.]+){1,2})"', block):
                names.add(name)
    return sorted(names, key=len, reverse=True)


NAME_POOL = load_name_pool()
_NAME_ALT = "|".join(re.escape(n) for n in NAME_POOL)

# ---------------------------------------------------------------------------
# 2. Aturan sanitasi teks
# ---------------------------------------------------------------------------
_OPENERS = [
    # "Laporan dari Haikal Al-Fatih NIM [NIM]: ..."
    re.compile(
        rf"^\s*(?:laporan\s+dari|saya\s+mahasiswa(?:\s+kampus)?|saya|nama\s+saya|nama|aku)\s+"
        rf"(?:{_NAME_ALT})\s*(?:nim\s*[:.]?\s*)?(?:\[nim\]|\d{{7,14}})?\)?[:.,;\-–]*\s*",
        re.IGNORECASE,
    ),
    # "Haikal Al-Fatih NIM [NIM]: ..." (nama langsung di awal tanpa awalan)
    re.compile(
        rf"^\s*(?:{_NAME_ALT})\s*(?:\(|nim\s*[:.]?\s*)?(?:\[nim\]|\d{{7,14}})\)?[:.,;\-–]*\s*",
        re.IGNORECASE,
    ),
    # Sisa token identitas di awal kalimat
    re.compile(r"^\s*(?:\[nama\]|\[nim\]|nama\s*[:.]|nim\s*[:.])\s*", re.IGNORECASE),
]

_GENERALIZE = [
    (re.compile(r"\b[\w\-]*\.?mercubuana\.ac\.id\b", re.IGNORECASE), "portal kampus"),
    (re.compile(r"@?\bunivmercubuana\b", re.IGNORECASE), "@kampus"),
    (re.compile(r"\bUniversitas\s+Mercu[\s\-]*Buana\b", re.IGNORECASE), "universitas"),
    (re.compile(r"\bMercu[\s\-]*Buana\b", re.IGNORECASE), "kampus"),
    (re.compile(r"\bmercubuana\b", re.IGNORECASE), "kampus"),
    # "UMB" menempel pada kata lain (UMBCAN, UMBJAKSEL). Pola kedua HARUS peka huruf
    # besar agar kata biasa seperti "umbi" tidak ikut tergeneralisasi.
    (re.compile(r"\bUMB\b", re.IGNORECASE), "kampus"),
    (re.compile(r"\bUMB[A-Z]{1,10}\b"), "kampus"),
    (re.compile(r"\bkampus\s+(?:meruya|menteng|pejaten)\b", re.IGNORECASE), "kampus"),
    (re.compile(r"\b(?:meruya|menteng|pejaten)\b", re.IGNORECASE), "kampus"),
    (re.compile(r"\bMenara\s+Tower\b", re.IGNORECASE), "gedung utama"),
    (re.compile(r"\bFastLearning\b", re.IGNORECASE), "portal e-learning"),
    (re.compile(r"\bSistem\s+POST\b", re.IGNORECASE), "sistem akademik"),
]

_TOKENS = [
    (re.compile(r"\[\s*NAMA\s*\]", re.IGNORECASE), ""),
    (re.compile(r"\[\s*NIM\s*\]", re.IGNORECASE), ""),
    (re.compile(r"\[\s*NO_HP\s*\]", re.IGNORECASE), ""),
]

_NAME_ANYWHERE = re.compile(rf"\b(?:{_NAME_ALT})\b", re.IGNORECASE)
_NIM_DIGITS = re.compile(r"\b\d{9,14}\b")
_PHONE = re.compile(r"\b(?:\+62|62|0)8\d{8,11}\b")


def sanitize_text(text):
    """Bersihkan satu string untuk Tier Publik."""
    if not isinstance(text, str) or not text.strip():
        return text

    out = text

    # 1. Hapus pembuka identitas (bisa berlapis)
    for _ in range(2):
        for pat in _OPENERS:
            out = pat.sub("", out, count=1)

    # 2. Hapus token identitas & nama di mana pun
    for pat, repl in _TOKENS:
        out = pat.sub(repl, out)
    out = _NAME_ANYWHERE.sub("", out)

    # 3. Ganti digit identitas
    out = _PHONE.sub("[NO_HP]", out)
    out = _NIM_DIGITS.sub("", out)

    # 4. Generalisasi entitas kampus
    for pat, repl in _GENERALIZE:
        out = pat.sub(repl, out)

    # 5. Rapikan spasi/tanda baca sisa
    out = re.sub(r"\bNIM\b\s*[:.]?\s*(?=[,.;]|$)", "", out, flags=re.IGNORECASE)
    out = re.sub(r"\(\s*\)", "", out)
    out = re.sub(r"\s+([,.;:])", r"\1", out)
    out = re.sub(r"([,;:])\s*(?=[,.;:])", "", out)
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"^[\s,;:.\-–]+", "", out).strip()

    if out and out[0].islower():
        out = out[0].upper() + out[1:]
    return out


def sanitize_entities_json(value):
    """Bersihkan seluruh nilai string pada JSON entities (termasuk nested dict/list)."""
    if not isinstance(value, str) or not value.strip():
        return value
    try:
        data = json.loads(value)
    except Exception:
        return sanitize_text(value)

    def walk(node):
        if isinstance(node, dict):
            return {k: walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        if isinstance(node, str):
            return sanitize_text(node)
        return node

    return json.dumps(walk(data), ensure_ascii=False)


def sanitize_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in TEXT_COLUMNS:
        if col not in out.columns:
            continue
        if col == "entities_json":
            out[col] = out[col].apply(sanitize_entities_json)
        else:
            out[col] = out[col].apply(sanitize_text)
    return out


# ---------------------------------------------------------------------------
# 3. Verifikasi ketat
# ---------------------------------------------------------------------------
_FORBIDDEN = [
    ("token_NAMA", re.compile(r"\[\s*NAMA\s*\]", re.IGNORECASE)),
    ("token_NIM", re.compile(r"\[\s*NIM\s*\]", re.IGNORECASE)),
    ("sebutan_UMB", re.compile(r"\bUMB\b", re.IGNORECASE)),
    ("sebutan_UMB_menempel", re.compile(r"\bUMB[A-Z]{1,10}\b")),
    ("Mercu_Buana", re.compile(r"merc(?:u)?\s*buana", re.IGNORECASE)),
    ("domain_kampus", re.compile(r"mercubuana\.ac\.id", re.IGNORECASE)),
    ("digit_NIM", re.compile(r"\b\d{9,14}\b")),
    ("nama_orang", _NAME_ANYWHERE),
]


def audit_frame(df: pd.DataFrame, label: str) -> dict:
    violations = {}
    for col in TEXT_COLUMNS:
        if col not in df.columns:
            continue
        series = df[col].astype(str)
        for name, pat in _FORBIDDEN:
            hits = int(series.str.contains(pat, regex=True, na=False).sum())
            if hits:
                violations[f"{label}:{col}:{name}"] = hits
    return violations


def audit_jsonl(path: Path) -> dict:
    violations = {}
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            for name, pat in _FORBIDDEN:
                if pat.search(line):
                    key = f"{path.name}:{name}"
                    violations[key] = violations.get(key, 0) + 1
    return violations


# ---------------------------------------------------------------------------
# 4. Pipeline
# ---------------------------------------------------------------------------
def load_internal_splits():
    train = pd.read_csv(SPLITS_DIR / "train.csv")
    val = pd.read_csv(SPLITS_DIR / "val.csv")
    return train, val


def sanitize_jsonl(src: Path, dest: Path) -> int:
    """Sanitasi SELURUH nilai string pada setiap baris JSONL (struktur bisa bervariasi)."""
    count = 0

    def walk(node):
        if isinstance(node, dict):
            return {k: walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        if isinstance(node, str):
            return sanitize_text(node)
        return node

    with src.open(encoding="utf-8") as fin, dest.open("w", encoding="utf-8") as fout:
        for line in fin:
            if not line.strip():
                continue
            obj = json.loads(line)
            fout.write(json.dumps(walk(obj), ensure_ascii=False) + "\n")
            count += 1
    return count


BIRO_FILENAMES = {
    "BAK": "dataset_bak_keuangan.csv", "BAP": "dataset_bap_akademik.csv",
    "BIMA": "dataset_bima_kemahasiswaan.csv", "BKP": "dataset_bkp_evaluasi.csv",
    "BPM": "dataset_bpm_mutudosen.csv", "BSP": "dataset_bsp_sarpras.csv",
    "BTI": "dataset_bti_teknologi.csv", "HUMAS": "dataset_humas_informasi.csv",
    "PERPUS": "dataset_perpustakaan_riset.csv", "PPKS": "dataset_ppks_satgas.csv",
    "ULT": "dataset_ult_layanan.csv",
}


def run_apply() -> None:
    train, val = load_internal_splits()
    print(f"[1/6] Sumber internal: train {len(train):,} + val {len(val):,} = {len(train)+len(val):,} baris")

    train_s = sanitize_frame(train)
    val_s = sanitize_frame(val)
    master = pd.concat([train_s, val_s], ignore_index=True)

    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    (PUBLIC_DIR / "splits").mkdir(exist_ok=True)
    (PUBLIC_DIR / "data").mkdir(exist_ok=True)
    (PUBLIC_DIR / "jsonl").mkdir(exist_ok=True)

    master_path = PUBLIC_DIR / "indonesian_campus_complaints_37k.csv"
    master.to_csv(master_path, index=False, encoding="utf-8")
    print(f"[2/6] Master publik: {master_path.name} ({len(master):,} baris)")

    train_s.to_csv(PUBLIC_DIR / "train.csv", index=False, encoding="utf-8")
    val_s.to_csv(PUBLIC_DIR / "val.csv", index=False, encoding="utf-8")
    train_s.to_csv(PUBLIC_DIR / "splits" / "train.csv", index=False, encoding="utf-8")
    val_s.to_csv(PUBLIC_DIR / "splits" / "val.csv", index=False, encoding="utf-8")
    print(f"[3/6] Split publik: train {len(train_s):,} | val {len(val_s):,} (tanpa test_locked)")

    written = 0
    for biro, grp in master.groupby("target_biro"):
        fname = BIRO_FILENAMES.get(biro, f"dataset_{str(biro).lower()}.csv")
        grp.to_csv(PUBLIC_DIR / "data" / fname, index=False, encoding="utf-8")
        written += 1
    print(f"[4/6] Berkas per-biro ditulis: {written}")

    for name in ("gemini_train.jsonl", "gemini_val.jsonl"):
        src = PUBLIC_DIR / "jsonl" / name
        if not src.exists():
            continue
        tmp = src.with_suffix(".tmp")
        n = sanitize_jsonl(src, tmp)
        tmp.replace(src)
        print(f"[5/6] JSONL {name}: {n:,} baris disanitasi")

    old_master = PUBLIC_DIR / "indonesian_campus_complaints_44k.csv"
    if old_master.exists():
        old_master.unlink()
        print("[6/6] Berkas lama 44k (memuat baris test) dihapus")

    dict_out = PUBLIC_DIR / "dictionaries"
    if dict_out.exists() and DICT_DIR.exists():
        for f in DICT_DIR.glob("*.csv"):
            df = pd.read_csv(f)
            for col in df.columns:
                if df[col].dtype == object:
                    df[col] = df[col].astype(str).apply(sanitize_text)
            df.to_csv(dict_out / f.name, index=False, encoding="utf-8")
        print("      Kamus publik disanitasi ulang")


def run_verify() -> bool:
    violations = {}
    files = [
        PUBLIC_DIR / "indonesian_campus_complaints_37k.csv",
        PUBLIC_DIR / "train.csv",
        PUBLIC_DIR / "val.csv",
    ]
    files += sorted((PUBLIC_DIR / "data").glob("*.csv"))
    for f in files:
        if not f.exists():
            violations[f"{f.name}:HILANG"] = 1
            continue
        df = pd.read_csv(f)
        violations.update(audit_frame(df, f.name))

    for f in sorted((PUBLIC_DIR / "jsonl").glob("*.jsonl")):
        violations.update(audit_jsonl(f))

    # Tidak boleh ada id di luar split train+val internal (= tidak ada baris test_locked)
    train, val = load_internal_splits()
    allowed_ids = set(train["id"]) | set(val["id"])
    for f in files:
        if f.exists():
            df = pd.read_csv(f, usecols=["id"])
            extra = set(df["id"]) - allowed_ids
            if extra:
                violations[f"{f.name}:id_di_luar_train_val"] = len(extra)

    if violations:
        print("\n❌ PELANGGARAN DITEMUKAN:")
        for key, count in sorted(violations.items())[:40]:
            print(f"   - {key}: {count}")
        print(f"   total jenis pelanggaran: {len(violations)}")
        return False

    print("\n✅ VERIFIKASI LULUS: 0 nama, 0 token [NAMA]/[NIM], 0 UMB/Mercu Buana/domain,")
    print("   0 digit NIM, dan 0 baris di luar split train+val internal.")
    return True


def run_dry_run() -> None:
    train, val = load_internal_splits()
    master = pd.concat([train, val], ignore_index=True)
    print(f"Sebelum sanitasi ({len(master):,} baris):")
    for key, count in sorted(audit_frame(master, "sebelum").items()):
        print(f"   - {key}: {count}")
    after = audit_frame(sanitize_frame(master), "sesudah")
    print(f"Setelah sanitasi (simulasi): {len(after)} jenis pelanggaran tersisa")
    for key, count in sorted(after.items()):
        print(f"   - {key}: {count}")


def run_full_sanitization_pipeline() -> bool:
    """Kompatibilitas untuk `scripts/sync_kaggle.py` (API lama).

    Menjalankan sanitasi penuh lalu verifikasi ketat. True bila 0 pelanggaran.
    """
    run_apply()
    return run_verify()


def main() -> int:
    parser = argparse.ArgumentParser(description="Sanitasi dataset publik KARMA (E-06)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="laporan sebelum/sesudah tanpa menulis")
    group.add_argument("--apply", action="store_true", help="tulis ulang seluruh ekspor publik")
    group.add_argument("--verify", action="store_true", help="audit berkas ekspor yang ada")
    args = parser.parse_args()

    print("=" * 78)
    print("SANITASI DATASET PUBLIK KARMA — ADR-015 (E-06)")
    print(f"Nama sintetis yang dikenal: {len(NAME_POOL)}")
    print("=" * 78)

    if args.dry_run:
        run_dry_run()
        return 0
    if args.apply:
        run_apply()
        return 0 if run_verify() else 1
    return 0 if run_verify() else 1


if __name__ == "__main__":
    sys.exit(main())
