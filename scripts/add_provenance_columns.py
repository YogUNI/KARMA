"""E-13: tambah kolom kanonik & provenance ke dataset internal.

Tujuan: pembaca (dan penguji) harus bisa membedakan data sintetis vs riil, mana
yang berasal dari anotasi manusia dan mana yang belum pernah dianotasi. Tanpa
kolom ini, dataset template mudah disalahartikan sebagai keluhan mahasiswa nyata.

Kolom yang ditambahkan:
    source          template_generated | synthetic | real   (jujur: korpus ini template)
    sensitive       bool — diturunkan dari kategori KSJ + guard KSJ deterministik
    sarcasm         bool — DIBIARKAN KOSONG (butuh anotasi manusia, tidak ditebak)
    style_tags      gaya bahasa (dari kolom `linguistic_style` bila ada)
    emotion_detail  salinan emosi apa adanya (kolom `emotion` lama, 90 nilai)
    anotator_id     DIBIARKAN KOSONG (belum ada anotasi manusia)
    kode_label      id stabil berformat <BIRO>-<urut>, untuk rujukan silang

Berkas yang TIDAK disentuh: `data/splits/test_locked/` (Aturan Wajib #1).
Skrip mencetak checksum test_locked sebelum & sesudah untuk membuktikannya.

Pemakaian:
    python scripts/add_provenance_columns.py --dry-run
    python scripts/add_provenance_columns.py --apply
"""
import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from app.services.ksj_guard import detect_ksj  # noqa: E402

NEW_COLUMNS = [
    "source",
    "sensitive",
    "sarcasm",
    "style_tags",
    "emotion_detail",
    "anotator_id",
    "kode_label",
]

TARGET_FILES = sorted((ROOT / "data" / "biro").glob("*.csv")) + [
    ROOT / "data" / "splits" / "train.csv",
    ROOT / "data" / "splits" / "val.csv",
]

BIRO_ORDER = ["BAP", "BSP", "ULT", "BTI", "BAK", "BPM", "DITMAWA", "BIMA", "PPKS", "HUMAS", "PERPUS", "BKP"]


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def derive_sensitive(row: pd.Series) -> bool:
    """True bila kategori KSJ atau guard deterministik menemukan indikasi kekerasan."""
    if str(row.get("topic_category", "")).upper() == "KSJ":
        return True
    if str(row.get("target_biro", "")).upper() == "PPKS":
        return True
    text = str(row.get("text_masked", "") or "")
    try:
        return bool(detect_ksj(text).hit)
    except Exception:  # noqa: BLE001 - guard tidak boleh menggagalkan migrasi data
        return False


def build_kode_label(biro: str, index: int) -> str:
    prefix = biro if biro in BIRO_ORDER else "LNN"
    return f"{prefix}-{index:05d}"


def add_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "emotion_detail" not in df.columns:
        df["emotion_detail"] = df.get("emotion") if "emotion" in df.columns else None
    if "style_tags" not in df.columns:
        df["style_tags"] = df.get("linguistic_style") if "linguistic_style" in df.columns else None

    df["source"] = "template_generated"
    df["sensitive"] = df.apply(derive_sensitive, axis=1).astype(bool)
    # Tidak ditebak: butuh anotasi manusia (lihat docs/07_DATA_AND_LABELING.md)
    df["sarcasm"] = None
    df["anotator_id"] = None
    df["kode_label"] = [
        build_kode_label(str(b), i + 1) for i, b in enumerate(df["target_biro"].astype(str))
    ]

    ordered = [c for c in df.columns if c not in NEW_COLUMNS] + NEW_COLUMNS
    return df[ordered]


def main() -> int:
    parser = argparse.ArgumentParser(description="Tambah kolom provenance (E-13)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true")
    group.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    locked = ROOT / "data" / "splits" / "test_locked" / "test.csv"
    locked_hash_before = sha256_of(locked) if locked.exists() else "tidak-ada"
    print(f"test_locked sha256 sebelum: {locked_hash_before[:16]}… (tidak akan disentuh)")

    total = 0
    for path in TARGET_FILES:
        df = pd.read_csv(path)
        missing = [c for c in NEW_COLUMNS if c not in df.columns]
        updated = add_columns(df)
        n_sensitive = int(updated["sensitive"].sum())
        print(
            f"{path.relative_to(ROOT)}: {len(df):>6} baris | kolom baru {len(missing)} | "
            f"sensitive {n_sensitive}"
        )
        if args.apply:
            updated.to_csv(path, index=False, encoding="utf-8")
        total += len(df)

    print(f"\nTotal baris diproses: {total}")
    if args.dry_run:
        print("(--dry-run: tidak ada berkas ditulis)")
    else:
        locked_hash_after = sha256_of(locked) if locked.exists() else "tidak-ada"
        print(f"test_locked sha256 sesudah: {locked_hash_after[:16]}…")
        assert locked_hash_before == locked_hash_after, "test_locked berubah — ini pelanggaran Aturan #1!"
        print("✅ test_locked tidak berubah")
    return 0


if __name__ == "__main__":
    sys.exit(main())