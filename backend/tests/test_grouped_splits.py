"""Tes E-14: split ulang per keluarga template (bebas near-duplicate).

Split lama membagi baris acak sehingga 99,66% baris val berbagi jendela >= 8 kata
dengan train (model menghafal). Tes ini mengunci agar split alternatif
`data/splits/grouped/` tetap bebas kebocoran dan keluarga tidak pernah terbelah.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.eval.build_grouped_splits import template_key  # noqa: E402

GROUPED = ROOT / "data" / "splits" / "grouped"
REPORT = ROOT / "experiments" / "results" / "grouped_split_report.json"

MAX_LEAK_RATIO = 0.20  # terukur 12,7% (val) dan 8,7% (test); batas atas dijaga 20%


@pytest.fixture(scope="module")
def splits():
    paths = {name: GROUPED / f"{name}.csv" for name in ("train", "val", "test")}
    for path in paths.values():
        assert path.exists(), f"Split grouped tidak ada: {path}. Jalankan build_grouped_splits.py --apply"
    return {name: pd.read_csv(path, usecols=["id", "text_masked", "target_biro"]) for name, path in paths.items()}


def test_ukuran_split_wajar(splits):
    total = sum(len(df) for df in splits.values())
    assert total == 44550, f"Total baris berubah: {total}"
    for name, df in splits.items():
        porsi = len(df) / total
        lo, hi = {"train": (0.65, 0.75), "val": (0.12, 0.18), "test": (0.12, 0.18)}[name]
        assert lo <= porsi <= hi, f"Porsi {name} di luar rentang: {porsi:.3f}"


def test_keluarga_tidak_pernah_terbelah(splits):
    fam = {name: set(df["text_masked"].map(template_key)) for name, df in splits.items()}
    assert not (fam["train"] & fam["val"]), "Ada keluarga template di train DAN val"
    assert not (fam["train"] & fam["test"]), "Ada keluarga template di train DAN test"
    assert not (fam["val"] & fam["test"]), "Ada keluarga template di val DAN test"


def test_id_tidak_tumpang_tindih(splits):
    ids = {name: set(df["id"]) for name, df in splits.items()}
    assert not (ids["train"] & ids["val"])
    assert not (ids["train"] & ids["test"])
    assert not (ids["val"] & ids["test"])


def test_seluruh_biro_terwakili_di_val_dan_test(splits):
    for name in ("val", "test"):
        biros = set(splits[name]["target_biro"].unique())
        assert len(biros) >= 11, f"{name} hanya memuat {len(biros)} unit: {sorted(biros)}"


def test_kebocoran_di_bawah_batas():
    assert REPORT.exists(), f"Laporan tidak ada: {REPORT}"
    data = json.loads(REPORT.read_text(encoding="utf-8"))
    leak = data["kebocoran_near_duplicate"]
    assert leak["val_vs_train"]["rasio"] <= MAX_LEAK_RATIO, (
        f"Kebocoran val->train {leak['val_vs_train']['rasio']*100:.1f}% melebihi batas "
        f"{MAX_LEAK_RATIO*100:.0f}% (split lama 99,66%)"
    )
    assert leak["test_vs_train"]["rasio"] <= MAX_LEAK_RATIO
    # bukti perbaikan dibanding split lama
    assert data["_provenance"]["status"] == "VALID"