"""Tes regresi routing pada keluhan mahasiswa asli (E-07).

Memakai dataset `ml/eval/realworld_routing_set.json` — 61 keluhan bergaya
mahasiswa yang ditulis di luar template generator. Tes ini mengunci agar
perubahan prompt/leksikon/model tidak menurunkan kualitas routing secara diam-diam.

Ambang awal ditetapkan dari pengukuran 2026-12-01:
- mode heuristik (leksikon saja, deterministik, tanpa model): 67,2%
- mode model lokal (IndoBERT + baseline): lihat hasil `--mode local`
Ambang sengaja diberi margin; naikkan setelah E-10/E-16.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ml.eval.run_realworld_eval import canon, evaluate, is_correct, load_cases  # noqa: E402
from app.services.analyzer import predict_local_models  # noqa: E402

HEURISTIC_MIN_ACCURACY = 0.90   # terukur 0,967 (59/61) setelah E-09 pada 2026-12-01
LOCAL_MIN_ACCURACY = 0.72       # terukur dari mode local (lihat experiments/results/realworld_routing_eval.json)

OFFICIAL_BIROS = {"BSP", "BAP", "BPM", "BTI", "BAK", "DITMAWA", "ULT", "PERPUS", "HUMAS", "BKP", "PPKS"}


@pytest.fixture(scope="module")
def cases():
    return load_cases()


@pytest.fixture(scope="module")
def heuristic_result(cases):
    """Mode heuristik deterministik: model lokal dinonaktifkan agar cepat & stabil di CI."""
    return evaluate("heuristic", cases, None)


def test_dataset_realworld_lengkap(cases):
    assert len(cases) >= 55, f"Dataset uji menyusut: {len(cases)} kasus"
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)), "Ada id duplikat pada dataset uji"

    covered = {canon(c["biro"]) for c in cases}
    missing = OFFICIAL_BIROS - covered
    assert not missing, f"Dataset uji tidak mencakup unit: {missing}"

    for c in cases:
        assert c.get("text") and len(c["text"]) > 20, f"Kasus {c['id']} tanpa teks memadai"
        assert c.get("style"), f"Kasus {c['id']} tanpa label gaya bahasa"


def test_akurasi_heuristik_tidak_turun(heuristic_result):
    assert heuristic_result["akurasi"] >= HEURISTIC_MIN_ACCURACY, (
        f"Akurasi heuristik turun ke {heuristic_result['akurasi']*100:.1f}% "
        f"(ambang {HEURISTIC_MIN_ACCURACY*100:.1f}%). Periksa leksikon/disambiguasi."
    )


def test_semua_kasus_kekerasan_masuk_ppks(cases, heuristic_result):
    """Kasus KSJ tidak boleh meleset ke unit lain (guard E-04)."""
    ksj_rows = [r for r in heuristic_result["rows"] if r["expected"] == "PPKS"]
    assert ksj_rows, "Dataset uji tidak memuat kasus PPKS"
    salah = [r for r in ksj_rows if r["predicted"] != "PPKS"]
    assert not salah, f"Kasus KSJ salah disposisi: {[(r['id'], r['predicted']) for r in salah]}"


def test_tidak_ada_prediksi_di_luar_taksonomi(heuristic_result):
    invalid = [
        r for r in heuristic_result["rows"]
        if r["predicted"] not in OFFICIAL_BIROS and r["predicted"] != "LNN"
    ]
    assert not invalid, f"Prediksi di luar taksonomi resmi: {invalid[:3]}"


def test_kasus_ambigu_dan_multi_intent_dapat_diterima(heuristic_result):
    """Kasus ambigu/multi-intent boleh mengenai salah satu unit yang berwenang."""
    rows = {r["id"]: r for r in heuristic_result["rows"]}
    for case in load_cases():
        if case.get("style") not in ("ambiguous", "multi"):
            continue
        row = rows[case["id"]]
        assert is_correct(row["predicted"], case), (
            f"{case['id']}: prediksi {row['predicted']} bukan {case['biro']} "
            f"maupun {case.get('expected_alt')}"
        )


@pytest.mark.skipif(
    not (ROOT / "ml" / "indobert" / "weights" / "best_model").exists(),
    reason="Bobot IndoBERT tidak tersedia (CI tanpa artefak model)",
)
def test_akurasi_model_lokal_tidak_turun(cases):
    """Jalur model lokal (dipakai produksi) — dilewati bila bobot tidak ada."""
    result = evaluate("local", cases, predict_local_models)
    assert result["akurasi"] >= LOCAL_MIN_ACCURACY, (
        f"Akurasi model lokal turun ke {result['akurasi']*100:.1f}% "
        f"(ambang {LOCAL_MIN_ACCURACY*100:.1f}%)"
    )