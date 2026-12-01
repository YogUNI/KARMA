"""Tes pagar (E-06): ekspor publik wajib bebas PII dan tidak memuat baris test.

Tes ini menggagalkan CI bila ada regenerasi/ekspor yang lupa disanitasi.
Aturannya diambil dari `scripts/sanitize_public_dataset.py` (satu sumber logika).
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import sanitize_public_dataset as spd  # noqa: E402

PUBLIC = ROOT / "data" / "public_export"

EXPORT_FILES = [
    "indonesian_campus_complaints_37k.csv",
    "train.csv",
    "val.csv",
]


@pytest.mark.parametrize("name", EXPORT_FILES)
def test_berkas_ekspor_tanpa_pola_terlarang(name):
    path = PUBLIC / name
    assert path.exists(), f"Berkas ekspor hilang: {path}"
    df = pd.read_csv(path)
    violations = spd.audit_frame(df, name)
    assert not violations, f"Pola terlarang pada {name}: {violations}"


def test_berkas_per_biro_tanpa_pola_terlarang():
    files = sorted((PUBLIC / "data").glob("*.csv"))
    assert files, "Folder data/ ekspor publik kosong"
    for f in files:
        df = pd.read_csv(f)
        violations = spd.audit_frame(df, f.name)
        assert not violations, f"Pola terlarang pada {f.name}: {violations}"


def test_jsonl_sft_bersih():
    files = sorted((PUBLIC / "jsonl").glob("*.jsonl"))
    assert files, "Berkas JSONL SFT tidak ditemukan"
    for f in files:
        violations = spd.audit_jsonl(f)
        assert not violations, f"Pola terlarang pada {f.name}: {violations}"


def test_ekspor_tidak_memuat_baris_test_locked():
    """Ekspor publik hanya boleh berisi id dari split train+val internal."""
    train = pd.read_csv(ROOT / "data" / "splits" / "train.csv", usecols=["id"])
    val = pd.read_csv(ROOT / "data" / "splits" / "val.csv", usecols=["id"])
    allowed = set(train["id"]) | set(val["id"])

    for name in EXPORT_FILES:
        ids = set(pd.read_csv(PUBLIC / name, usecols=["id"])["id"])
        extra = ids - allowed
        assert not extra, f"{name} memuat {len(extra)} id di luar train+val (baris test)"

    for f in sorted((PUBLIC / "data").glob("*.csv")):
        ids = set(pd.read_csv(f, usecols=["id"])["id"])
        assert not (ids - allowed), f"{f.name} memuat baris test"


def test_berkas_44k_lama_sudah_dihapus():
    assert not (PUBLIC / "indonesian_campus_complaints_44k.csv").exists(), (
        "Berkas 44k lama masih ada — memuat baris test_locked dan teks belum disanitasi"
    )


def test_jumlah_baris_ekspor_sesuai_split_internal():
    train = pd.read_csv(ROOT / "data" / "splits" / "train.csv", usecols=["id"])
    val = pd.read_csv(ROOT / "data" / "splits" / "val.csv", usecols=["id"])
    n_train = len(train)
    n_val = len(val)

    assert len(pd.read_csv(PUBLIC / "train.csv", usecols=["id"])) == n_train
    assert len(pd.read_csv(PUBLIC / "val.csv", usecols=["id"])) == n_val
    assert len(pd.read_csv(PUBLIC / "indonesian_campus_complaints_37k.csv", usecols=["id"])) == n_train + n_val
