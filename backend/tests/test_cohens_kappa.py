"""Tes Cohen's kappa & adjudikasi (E-15) dengan data anotasi sintetis.

Memverifikasi matematika kappa (kasus standar yang bisa dihitung manual) dan
alur adjudikasi, agar alat ini siap dipakai begitu data manusia terkumpul.
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.eval.cohens_kappa import cohen_kappa, hitung  # noqa: E402


def test_kappa_sempurna():
    """Agreement penuh -> kappa 1.0."""
    a = ["A", "B", "A", "B"]
    b = ["A", "B", "A", "B"]
    assert cohen_kappa(a, b) == 1.0


def test_kappa_acak_mendekati_nol():
    """Label saling silang seimbang -> kappa ~0 (kebetulan murni)."""
    a = ["A", "A", "B", "B"]
    b = ["A", "B", "A", "B"]
    k = cohen_kappa(a, b)
    assert k is not None and abs(k) < 0.05


def test_kappa_kasus_dikenal():
    """Kasus standar (cross-check dengan sklearn.metrics.cohen_kappa_score).

    Data ini menghasilkan kappa 0.4631 baik pada implementasi kami maupun sklearn —
    dipakai untuk memastikan matematika identik, bukan untuk menuntut nilai tertentu.
    """
    a = ["B", "B", "A", "C", "A", "A", "B", "B", "A", "B", "B", "B", "A", "C", "A", "A"]
    b = ["B", "A", "A", "C", "B", "A", "B", "B", "A", "B", "A", "B", "A", "B", "A", "B"]
    k = cohen_kappa(a, b)
    assert k is not None and abs(k - 0.4631) < 0.001, f"kappa={k}"


def test_kappa_none_bila_tidak_ada_data():
    assert cohen_kappa([], []) is None


def test_kosong_diabaikan():
    a = ["A", None, "B", "A"]
    b = ["A", "B", None, "A"]
    k = cohen_kappa(a, b)
    assert k == 1.0  # hanya 2 pasangan valid, keduanya cocok


def test_hitung_mengidentifikasi_adjudikasi():
    df = pd.DataFrame(
        [
            {"kode_label": "BSP-00001", "priority_a": "Sedang", "priority_b": "Sedang",
             "sensitive_a": "False", "sensitive_b": "false", "category_a": "FAS", "category_b": "FAS"},
            {"kode_label": "BSP-00002", "priority_a": "Tinggi", "priority_b": "Rendah",
             "sensitive_a": "False", "sensitive_b": "false", "category_a": "FAS", "category_b": "FAS"},
            {"kode_label": "BSP-00003", "priority_a": "Rendah", "priority_b": "Rendah",
             "sensitive_a": "True", "sensitive_b": "false", "category_a": "FAS", "category_b": "ADM"},
        ]
    )
    laporan = hitung(df)
    assert laporan["lapangan"]["priority"]["kappa"] == pytest.approx(
        cohen_kappa(["sedang", "tinggi", "rendah"], ["sedang", "rendah", "rendah"])
    )
    adjudikasi = laporan["butuh_adjudikasi"]
    labels = {b["kode_label"] for b in adjudikasi}
    assert "BSP-00002" in labels
    assert "BSP-00003" in labels
    assert "BSP-00001" not in labels


def test_agreement_per_lapangan():
    df = pd.DataFrame(
        [
            {"kode_label": "BAK-00001", "priority_a": "Sedang", "priority_b": "Sedang",
             "sensitive_a": "False", "sensitive_b": "false", "category_a": "KEU", "category_b": "KEU"},
            {"kode_label": "BAK-00002", "priority_a": "Tinggi", "priority_b": "Tinggi",
             "sensitive_a": "False", "sensitive_b": "false", "category_a": "KEU", "category_b": "KEU"},
        ]
    )
    laporan = hitung(df)
    assert laporan["lapangan"]["category"]["agreement"] == 1.0
    assert laporan["per_biro"]["BAK"]["cocok"] == 2


def test_kappa_ambang_target():
    """Fungsi interpretasi: >= 0,8 memenuhi target protokol E-15."""
    from ml.eval.cohens_kappa import interp_kappa

    assert ">= 0,8" in interp_kappa(0.82)
    assert "perbaiki rubrik" in interp_kappa(0.45).lower()
