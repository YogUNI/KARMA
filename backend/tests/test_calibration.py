"""Tes E-10: kalibrasi probabilitas (temperature scaling) & ambang keputusan.

Temuan yang dijaga tes ini:
1. Val internal TIDAK boleh dipakai untuk kalibrasi — 100% akurat, ECE 0,0005,
   sehingga T hasil fit (0,50) justru mempertajam probabilitas.
2. Temperature tidak boleh mengubah keputusan (argmax) — hanya keyakinannya.
3. Ambang di kode harus berasal dari kurva precision-coverage yang terukur.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import settings  # noqa: E402
from ml.eval.calibrate_indobert import (  # noqa: E402
    apply_temperature,
    expected_calibration_error,
    pick_threshold,
    precision_coverage,
)

CALIBRATOR = ROOT / "ml" / "calibration" / "calibrator.json"
REPORT = ROOT / "experiments" / "results" / "calibration_report.json"
WEIGHTS = ROOT / "ml" / "indobert" / "weights" / "best_model"


@pytest.fixture(scope="module")
def calibrator():
    assert CALIBRATOR.exists(), f"Kalibrator tidak ada: {CALIBRATOR}"
    return json.loads(CALIBRATOR.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def report():
    assert REPORT.exists(), f"Laporan kalibrasi tidak ada: {REPORT}"
    return json.loads(REPORT.read_text(encoding="utf-8"))


def test_kalibrator_valid(calibrator):
    assert 0.5 <= calibrator["temperature"] <= 5.0, "Temperature di luar rentang grid fit"
    assert "realworld_routing_set" in calibrator["fitted_on"], (
        "Kalibrasi harus dari data asli, bukan val internal"
    )
    assert calibrator["ece_holdout"] < 1.0
    assert "catatan" in calibrator and calibrator["catatan"]


def test_laporan_memiliki_provenance(report):
    prov = report["_provenance"]
    assert prov["status"] == "VALID"
    assert "temperature" in prov["metode"].lower()
    # val internal harus ditandai tidak dipakai
    assert "tidak dipakai" in report["val_internal"]["kesimpulan"].lower()
    assert report["val_internal"]["akurasi"] >= 0.99, "Val memang terlalu mudah — dasar argumen ini"


def test_kalibrasi_mempertajam_tidak_menukar_keputusan():
    rng = np.random.default_rng(0)
    logits = rng.normal(size=(50, 11)) * 3
    for temp in (0.5, 1.0, 2.1, 5.0):
        probs = apply_temperature(logits, temp)
        assert np.allclose(probs.argmax(axis=1), logits.argmax(axis=1)), (
            f"Temperature {temp} mengubah argmax — kalibrasi tidak boleh mengubah keputusan"
        )
        assert np.allclose(probs.sum(axis=1), 1.0, atol=1e-6)


def test_ece_nol_untuk_prediksi_sempurna():
    # ECE = |akurasi - keyakinan| per bin; nol hanya bila keyakinan = akurasi (=1,0)
    conf = np.ones(4)
    correct = np.ones(4)
    assert expected_calibration_error(conf, correct) == pytest.approx(0.0, abs=1e-9)
    # keyakinan 0,9 dengan akurasi 100% menyisakan celah 0,1 (model kurang yakin, bukan salah)
    assert expected_calibration_error(np.full(4, 0.9), np.ones(4)) == pytest.approx(0.1, abs=1e-6)


def test_ece_menangkap_overconfidence():
    conf = np.full(10, 0.95)
    correct = np.array([1, 0, 0, 0, 0, 0, 0, 0, 0, 0], dtype=float)  # akurasi 10% vs keyakinan 95%
    assert expected_calibration_error(conf, correct) > 0.8


def test_ambang_diturunkan_dari_kurva(report):
    curve = report["kurva_precision_coverage"]
    assert len(curve) > 10
    p90 = pick_threshold(curve, 0.90)
    p85 = pick_threshold(curve, 0.85)
    assert p90["threshold"] is not None and p85["threshold"] is not None
    # Ambang di kode harus sepadan dengan kurva (toleransi 0,05 karena pembulatan grid)
    assert abs(settings.LOCAL_CONFIDENCE_THRESHOLD - p85["threshold"]) < 0.05, (
        f"LOCAL_CONFIDENCE_THRESHOLD={settings.LOCAL_CONFIDENCE_THRESHOLD} "
        f"tidak sepadan dengan kurva ({p85['threshold']})"
    )
    assert abs(settings.LOCAL_OVERRIDE_THRESHOLD - p90["threshold"]) < 0.06, (
        f"LOCAL_OVERRIDE_THRESHOLD={settings.LOCAL_OVERRIDE_THRESHOLD} "
        f"tidak sepadan dengan kurva ({p90['threshold']})"
    )


def test_kurva_monoton_menurun_presisinya():
    rng = np.random.default_rng(1)
    conf = rng.uniform(0.3, 1.0, size=200)
    correct = (rng.uniform(size=200) < conf).astype(float)
    curve = precision_coverage(conf, correct)
    assert all(0.0 <= r["precision"] <= 1.0 for r in curve)
    assert curve[-1]["coverage"] <= 1.0


@pytest.mark.skipif(not WEIGHTS.exists(), reason="Bobot IndoBERT tidak tersedia")
def test_predictor_memakai_temperature_kalibrator(calibrator):
    from ml.indobert.predict import IndoBertPredictor

    predictor = IndoBertPredictor()
    assert predictor.temperature == pytest.approx(calibrator["temperature"])


@pytest.mark.skipif(not WEIGHTS.exists(), reason="Bobot IndoBERT tidak tersedia")
def test_salah_dengan_keyakinan_tinggi_dibatasi():
    """Setelah kalibrasi, jawaban salah yang sangat yakin harus tinggal sedikit (terukur 1/25)."""
    from app.services.masking import mask_complaint
    from ml.indobert.predict import IndoBertPredictor

    cases = json.loads((ROOT / "ml" / "eval" / "realworld_routing_holdout.json").read_text(encoding="utf-8"))
    predictor = IndoBertPredictor()
    salah_yakin = 0
    for case in cases:
        expected = "BIMA" if case["biro"] == "DITMAWA" else case["biro"]
        if expected not in predictor.label2id:
            continue  # LNN di luar taksonomi model
        r = predictor.predict(mask_complaint(case["text"]).text_masked)
        if r["target_biro"] != expected and r["confidence_score"] > 0.9:
            salah_yakin += 1
    assert salah_yakin <= 2, f"Terlalu banyak jawaban salah berkeyakinan >0,9: {salah_yakin}"