"""Tes E-13: skema kanonik & provenance dataset internal.

Tujuan: pembaca tidak boleh salah menyimpulkan bahwa korpus ini keluhan
mahasiswa riil, dan kolom yang belum pernah dianotasi tidak boleh diisi tebakan.
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]

NEW_COLUMNS = [
    "source",
    "sensitive",
    "sarcasm",
    "style_tags",
    "emotion_detail",
    "anotator_id",
    "kode_label",
]

FILES = sorted((ROOT / "data" / "biro").glob("*.csv")) + [
    ROOT / "data" / "splits" / "train.csv",
    ROOT / "data" / "splits" / "val.csv",
]

LOCKED_CSV = ROOT / "data" / "splits" / "test_locked" / "test.csv"
LOCKED_CHECKSUM = ROOT / "data" / "splits" / "test_locked" / "checksum.sha256"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_berkas_memiliki_kolom_kanonik(path):
    df = pd.read_csv(path, nrows=5)
    missing = [c for c in NEW_COLUMNS if c not in df.columns]
    assert not missing, f"{path.name} kehilangan kolom: {missing}"


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_source_jujur_template_generated(path):
    df = pd.read_csv(path, usecols=["source"])
    unik = set(df["source"].dropna().unique())
    assert unik == {"template_generated"}, (
        f"{path.name} mengklaim source={unik}. Korpus ini dihasilkan generator template, "
        "bukan keluhan mahasiswa riil."
    )


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_kolom_butuh_anotasi_manusia_dibiarkan_kosong(path):
    df = pd.read_csv(path, usecols=["sarcasm", "anotator_id"])
    assert df["sarcasm"].isna().all(), f"{path.name}: sarcasm tidak boleh ditebak"
    assert df["anotator_id"].isna().all(), f"{path.name}: anotator_id belum ada"


def test_semua_baris_ppks_ditandai_sensitif():
    df = pd.read_csv(ROOT / "data" / "biro" / "dataset_ppks_satgas.csv", usecols=["sensitive"])
    assert bool(df["sensitive"].all()), "Baris PPKS wajib sensitive=True"


def test_kode_label_unik_dan_berprefix_biro():
    df = pd.read_csv(
        ROOT / "data" / "biro" / "dataset_bsp_sarpras.csv", usecols=["target_biro", "kode_label"]
    )
    assert df["kode_label"].is_unique, "kode_label harus unik"
    assert df["kode_label"].str.startswith("BSP-").all()


def test_test_locked_tidak_tersentuh():
    """Aturan Wajib #1: berkas uji terkunci tidak boleh berubah."""
    if not (LOCKED_CSV.exists() and LOCKED_CHECKSUM.exists()):
        pytest.skip("test_locked tidak tersedia di mesin ini")
    expected = LOCKED_CHECKSUM.read_text(encoding="utf-8").split()[0]
    assert _sha256(LOCKED_CSV) == expected, (
        "Checksum test_locked berubah — berkas uji terkunci tersentuh!"
    )