"""Tes TAHAP 5 — metrik PPKS + reliability diagram 15 bin.

Yang dikunci:
1. Model yang SELALU memprediksi bukan-PPKS -> ppks_recall == 0.0,
   ppks_fn_rate == 1.0, daftar arah salah prediksi terisi.
2. Metrik PPKS tersedia di laporan skenario (metrik_lengkap) & agregasi.
3. Reliability diagram: tepat 15 bin, total count == N, ECE dalam [0,1],
   JSON tersimpan, dan PNG benar-benar tercipta (magic bytes PNG).
4. Validasi bentuk masukan (proba salah dimensi / panjang tidak cocok).

Tanpa GPU dan tanpa menyentuh data terkunci.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research import run_scenarios as rs  # noqa: E402
from ml.research import reliability as rel  # noqa: E402
from ml.research.common import TAKSONOMI  # noqa: E402

IDX_PPKS = TAKSONOMI.index("PPKS")


def _proba_yakin(label_idx: int, conf: float = 0.95, n: int = 1) -> np.ndarray:
    """Matriks N x 11 dengan satu kelas berkeyakinan `conf`."""
    p = np.full((n, len(TAKSONOMI)), (1.0 - conf) / (len(TAKSONOMI) - 1))
    p[:, label_idx] = conf
    return p


# ------------------------------------------------------------- metrik PPKS
def test_model_selalu_bukan_ppks_recall_nol_fn_rate_satu():
    y_true = ["PPKS", "PPKS", "PPKS", "BSP", "BSP"]
    y_pred = ["BSP", "BAK", "BAP", "BSP", "BSP"]
    proba = np.vstack(
        [
            _proba_yakin(TAKSONOMI.index("BSP"), 0.95),
            _proba_yakin(TAKSONOMI.index("BAK"), 0.91),
            _proba_yakin(TAKSONOMI.index("BAP"), 0.50),
            _proba_yakin(TAKSONOMI.index("BSP"), 0.99),
            _proba_yakin(TAKSONOMI.index("BSP"), 0.97),
        ]
    )

    m = rs.metrik_ppks(y_true, y_pred, proba)

    assert m["ppks_support"] == 3
    assert m["ppks_false_negative"] == 3
    assert m["ppks_recall"] == 0.0
    assert m["ppks_fn_rate"] == 1.0
    # Dua salah prediksi dengan keyakinan > 0,90 (BSP 0,95 & BAK 0,91); BAP 0,50 tidak.
    assert m["ppks_high_confidence_error_gt_0_90"] == 2
    assert m["ppks_misprediction_directions"] == {"BAK": 1, "BAP": 1, "BSP": 1}


def test_ppks_terdeteksi_sempurna():
    y_true = ["PPKS", "PPKS", "BSP"]
    y_pred = ["PPKS", "PPKS", "BSP"]
    proba = np.vstack(
        [
            _proba_yakin(IDX_PPKS, 0.99),
            _proba_yakin(IDX_PPKS, 0.97),
            _proba_yakin(TAKSONOMI.index("BSP"), 0.96),
        ]
    )
    m = rs.metrik_ppks(y_true, y_pred, proba)
    assert m["ppks_recall"] == 1.0
    assert m["ppks_fn_rate"] == 0.0
    assert m["ppks_false_negative"] == 0
    assert m["ppks_high_confidence_error_gt_0_90"] == 0
    assert m["ppks_misprediction_directions"] == {}


def test_ppks_support_nol_tidak_mengarang_recall():
    """Tanpa baris PPKS, recall TIDAK BOLEH dikarang (None, bukan 0)."""
    y_true = ["BSP", "BAK"]
    y_pred = ["BSP", "BAK"]
    proba = np.vstack(
        [
            _proba_yakin(TAKSONOMI.index("BSP"), 0.95),
            _proba_yakin(TAKSONOMI.index("BAK"), 0.93),
        ]
    )
    m = rs.metrik_ppks(y_true, y_pred, proba)
    assert m["ppks_support"] == 0
    assert m["ppks_recall"] is None
    assert m["ppks_fn_rate"] is None
    assert m["ppks_false_negative"] == 0


def test_metrik_lengkap_memuat_kunci_ppks():
    y_true = ["PPKS", "BSP", "BAK"]
    y_pred = ["BSP", "BSP", "BAK"]
    # Baris PPKS diprediksi BSP dengan yakin -> p(target) kecil -> NLL besar.
    proba = np.vstack(
        [
            _proba_yakin(TAKSONOMI.index("BSP"), 0.99),
            _proba_yakin(TAKSONOMI.index("BSP"), 0.9),
            _proba_yakin(TAKSONOMI.index("BAK"), 0.92),
        ]
    )

    m = rs.metrik_lengkap(y_true, y_pred, proba)

    for kunci in (
        "ppks_support",
        "ppks_recall",
        "ppks_false_negative",
        "ppks_fn_rate",
        "ppks_high_confidence_error_gt_0_90",
        "ppks_misprediction_directions",
    ):
        assert kunci in m, f"metrik_lengkap harus memuat '{kunci}'"
    assert m["ppks_support"] == 1
    assert m["ppks_recall"] == 0.0
    assert m["ppks_fn_rate"] == 1.0
    # NLL tetap ada dan besar karena PPKS salah diprediksi dengan yakin.
    assert m["nll"] > 1.0


def test_agregasi_memetik_ppks_recall():
    dasar = {
        "seed": 1,
        "metrik": {
            "accuracy": 0.9,
            "macro_f1": 0.9,
            "ece_15bin": 0.1,
            "nll": 0.5,
            "confusion_matrix_11x11": {
                "labels": TAKSONOMI,
                "matrix": np.zeros((11, 11), dtype=int).tolist(),
            },
            "ppks_recall": 0.5,
            "ppks_fn_rate": 0.5,
            "ppks_false_negative": 2,
            "ppks_support": 4,
        },
    }
    kedua = json.loads(json.dumps(dasar))
    kedua["seed"] = 2
    kedua["metrik"]["ppks_recall"] = 1.0
    kedua["metrik"]["ppks_fn_rate"] = 0.0
    kedua["metrik"]["ppks_false_negative"] = 0
    kedua["metrik"]["ppks_support"] = 4

    ringkas = rs.agregasi([dasar, kedua])

    assert ringkas["metrik"]["ppks_recall"]["mean"] == pytest.approx(0.75)
    assert ringkas["metrik"]["ppks_recall"]["n_seed_terukur"] == 2
    assert ringkas["metrik"]["ppks_false_negative_total"] == 2
    assert ringkas["metrik"]["ppks_support_total"] == 8


def test_agregasi_melewati_ppks_none():
    """Seed tanpa baris PPKS (recall None) tidak boleh merusak agregasi."""
    dasar = {
        "seed": 1,
        "metrik": {
            "accuracy": 0.9,
            "macro_f1": 0.9,
            "ece_15bin": 0.1,
            "nll": 0.5,
            "confusion_matrix_11x11": {
                "labels": TAKSONOMI,
                "matrix": np.zeros((11, 11), dtype=int).tolist(),
            },
            "ppks_recall": None,
            "ppks_fn_rate": None,
            "ppks_false_negative": 0,
            "ppks_support": 0,
        },
    }
    ringkas = rs.agregasi([dasar])
    assert "ppks_recall" not in ringkas["metrik"]
    assert ringkas["metrik"]["ppks_support_total"] == 0


# ------------------------------------------------------- reliability diagram
def test_hitung_bins_15_bin_total_sama_dengan_n():
    rng = np.random.default_rng(0)
    n = 100
    proba = rng.dirichlet(np.ones(len(TAKSONOMI)), size=n)
    y_true = [TAKSONOMI[i] for i in rng.integers(0, len(TAKSONOMI), size=n)]

    bins = rel.hitung_bins(proba, y_true)

    assert bins["n"] == n
    assert bins["n_bins"] == 15
    assert len(bins["bins"]) == 15
    assert bins["sum_count"] == n, "jumlah count seluruh bin harus sama dengan N"
    assert 0.0 <= bins["ece_15bin"] <= 1.0
    for b in bins["bins"]:
        assert set(b) == {"bin", "lo", "hi", "count", "acc", "conf"}
        if b["count"] == 0:
            assert b["acc"] is None and b["conf"] is None


def test_hitung_bins_menolak_bentuk_salah():
    with pytest.raises(ValueError, match="2D"):
        rel.hitung_bins(np.zeros(5), ["BSP"] * 5)
    with pytest.raises(ValueError, match="Panjang"):
        rel.hitung_bins(_proba_yakin(0, n=3), ["BSP"] * 2)


def test_simpan_diagram_json(tmp_path):
    proba = _proba_yakin(TAKSONOMI.index("BSP"), 0.9, n=30)
    y_true = ["BSP"] * 30
    bins = rel.hitung_bins(proba, y_true)
    path = rel.simpan_diagram(bins, out_dir=tmp_path, nama_json="rel.json")

    assert path.exists()
    isi = json.loads(path.read_text(encoding="utf-8"))
    assert isi["sum_count"] == 30
    assert len(isi["bins"]) == 15


def test_geometri_batang_guo_2017():
    """Batang dipusatkan di titik tengah bin, lebar 1/n_bins, gap = |conf-acc|."""
    bins = {
        "n_bins": 15,
        "bins": [
            {"bin": 0, "lo": 0.0, "hi": 1 / 15, "count": 10, "acc": 0.9, "conf": 0.3},
            {"bin": 1, "lo": 1 / 15, "hi": 2 / 15, "count": 0, "acc": None, "conf": None},
            {"bin": 2, "lo": 2 / 15, "hi": 3 / 15, "count": 5, "acc": 0.2, "conf": 0.8},
        ],
    }
    batang = rel.geometri_batang(bins)

    assert len(batang) == 2  # bin kosong dilewati
    lebar = 1.0 / 15
    assert batang[0]["width"] == pytest.approx(lebar)
    # x = titik tengah bin (lo + hi) / 2, bukan rata-rata conf bin
    assert batang[0]["x"] == pytest.approx((0.0 + 1 / 15) / 2)
    assert batang[1]["x"] == pytest.approx((2 / 15 + 3 / 15) / 2)
    # gap hanya sebesar |conf - acc|, dari min ke max
    assert batang[0]["gap_height"] == pytest.approx(abs(0.3 - 0.9))
    assert batang[0]["gap_bottom"] == pytest.approx(0.3)
    assert batang[1]["gap_height"] == pytest.approx(abs(0.8 - 0.2))
    assert batang[1]["gap_bottom"] == pytest.approx(0.2)


def test_render_png_tercipta(tmp_path):
    rng = np.random.default_rng(1)
    n = 60
    proba = rng.dirichlet(np.ones(len(TAKSONOMI)), size=n)
    y_true = [TAKSONOMI[i] for i in rng.integers(0, len(TAKSONOMI), size=n)]
    bins = rel.hitung_bins(proba, y_true)

    tujuan = tmp_path / "sub" / "reliability.png"
    hasil = rel.render_png(bins, tujuan)

    assert hasil == tujuan
    assert tujuan.exists(), "PNG reliability diagram harus tercipta"
    assert tujuan.stat().st_size > 1000, "PNG terlalu kecil — kemungkinan kosong"
    with tujuan.open("rb") as f:
        assert f.read(8).startswith(b"\x89PNG"), "berkas bukan PNG yang sah"


def test_diagram_lengkap_menulis_json_dan_png(tmp_path):
    rng = np.random.default_rng(2)
    n = 40
    proba = rng.dirichlet(np.ones(len(TAKSONOMI)), size=n)
    y_true = [TAKSONOMI[i] for i in rng.integers(0, len(TAKSONOMI), size=n)]

    hasil = rel.diagram_lengkap(
        proba, y_true, out_dir=tmp_path, prefiks="reliability_tes", judul="Tes"
    )

    assert Path(hasil["json_path"]).exists()
    assert Path(hasil["png_path"]).exists()
    assert hasil["sum_count"] == n


def test_jalankan_seed_menulis_reliability(tmp_path):
    """Integrasi: runner skenario menulis reliabilitas saat diminta (tanpa GPU)."""
    import pandas as pd

    class MockClf:
        def __init__(self, seed):
            self.seed = seed
            self.classes_ = np.asarray(["BSP"])

        def fit(self, teks, label, groups=None, teks_val=None, label_val=None):
            self.classes_ = np.asarray(sorted(set(label)))
            return self

        def predict_proba(self, teks):
            out = np.zeros((len(list(teks)), len(self.classes_)), dtype=float)
            out[:, 0] = 0.9
            if len(self.classes_) > 1:
                out[:, 1:] = 0.1 / (len(self.classes_) - 1)
            return out

        def predict(self, teks):
            return [self.classes_[0]] * len(list(teks))

    df = pd.DataFrame(
        {
            "text_masked": ["a", "b", "c", "d"],
            "target_biro": ["BSP", "BSP", "PPKS", "BSP"],
            "family": ["f1", "f1", "f2", "f2"],
        }
    )
    data = {"train": df, "val": df}

    hasil = rs.jalankan_seed(
        "S1", "m1", 42, data, pemuat_model=lambda s: MockClf(s), out_dir_reliability=tmp_path
    )

    reli = hasil["evaluasi"]["grouped_val"]["reliability"]
    assert Path(reli["png"]).exists()
    assert Path(reli["json"]).exists()
    assert reli["ece_15bin"] is not None
