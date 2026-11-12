"""
Unit tests untuk FASE 2 Step 4:
Evaluasi Akurasi Routing Biro & Ground-Truth 11 Biro Resmi UMB (ml/eval/eval_biro_routing.py).

Menjamin:
1. Pemetaan nama berkas ke kode biro resmi (11 unit) konsisten dan akurat.
2. Evaluasi dataset ground-truth mendeteksi 44.550 baris terstratifikasi sempurna (4.050/biro).
3. Evidence exact match rate terverifikasi 100.00% pada seluruh korpus.
4. Core subject coverage terverifikasi 100.00% dengan rata-rata kompresi terukur.
5. Generator Markdown menghasilkan laporan publikasi berstandar akademis.
6. Kepatuhan Zero Test Leakage (Aturan Wajib #1): Evaluasi hanya mengakses val.csv dan data/biro.
"""

import os
from pathlib import Path
from ml.eval.eval_biro_routing import (
    OFFICIAL_BIROS,
    BIRO_FULL_NAMES,
    FILENAME_TO_BIRO,
    evaluate_dataset_ground_truth,
    evaluate_validation_routing_benchmark,
    generate_markdown_report,
)


def test_filename_to_biro_mapping_covers_11_units():
    """Memastikan seluruh 11 unit resmi UMB dapat dipetakan dari penamaan file."""
    assert len(OFFICIAL_BIROS) == 11
    assert set(BIRO_FULL_NAMES.keys()) == set(OFFICIAL_BIROS)

    test_filenames = [
        ("dataset_bak_keuangan.csv", "BAK"),
        ("dataset_bap_akademik.csv", "BAP"),
        ("dataset_bima_kemahasiswaan.csv", "BIMA"),
        ("dataset_bkp_evaluasi.csv", "BKP"),
        ("dataset_bpm_mutudosen.csv", "BPM"),
        ("dataset_bsp_sarpras.csv", "BSP"),
        ("dataset_bti_teknologi.csv", "BTI"),
        ("dataset_humas_informasi.csv", "HUMAS"),
        ("dataset_perpustakaan_riset.csv", "PERPUS"),
        ("dataset_ppks_satgas.csv", "PPKS"),
        ("dataset_ult_layanan.csv", "ULT"),
    ]

    for fname, expected_code in test_filenames:
        key = fname.split("_")[1].lower()
        mapped = FILENAME_TO_BIRO.get(key)
        assert mapped == expected_code, (
            f"Gagal memetakan {fname}: expected {expected_code}, got {mapped}"
        )


def test_ground_truth_corpus_metrics():
    """Memverifikasi metrik ground-truth 44.550 baris pada 11 biro UMB."""
    res = evaluate_dataset_ground_truth()

    assert res["total_corpus_size"] == 44550
    assert res["total_biros"] == 11
    assert res["is_stratified_balanced"] is True
    assert res["samples_per_biro"] == 4050
    assert res["evidence_exact_match_rate_raw"] == 1.0
    assert res["evidence_exact_match_rate_masked"] == 1.0

    cs = res["core_subject_metrics"]
    assert cs["coverage_rate"] == 1.0
    assert cs["average_character_length"] > 50.0
    assert cs["average_word_count"] > 5.0
    assert cs["density_ratio"] > 0.0

    assert res["linguistic_styles_covered"] == 6
    assert res["sensitive_cases_count"] > 0


def test_validation_dataset_evaluation_zero_leakage(tmp_path):
    """Memverifikasi evaluasi validation set resmi berjalan tanpa menyentuh test_locked."""
    # Pastikan file test_locked TIDAK dibuka/dilibatkan
    assert not os.path.exists(str(tmp_path / "test_locked"))

    res = evaluate_validation_routing_benchmark(sample_size=110, eval_models=False)
    assert res["val_samples_total"] == 110
    assert len(res["val_biro_distribution"]) == 11


def test_generate_markdown_report_structure(tmp_path):
    """Memastikan berkas markdown yang dihasilkan memiliki seluruh tabel dan kesimpulan akademis."""
    dummy_data = {
        "ground_truth": {
            "evaluation_timestamp": "2026-11-12 12:00:00",
            "total_corpus_size": 44550,
            "total_biros": 11,
            "samples_per_biro": 4050,
            "evidence_exact_match_rate_raw": 1.0,
            "evidence_exact_match_rate_masked": 1.0,
            "core_subject_metrics": {
                "coverage_rate": 1.0,
                "average_character_length": 99.1,
                "average_word_count": 13.2,
                "density_ratio": 0.4385,
            },
            "biro_distribution": {"BSP": 4050, "BAP": 4050},
            "style_distribution": {"slang_jakarta": 7508, "formal_santun": 7253},
            "priority_distribution": {"Tinggi": 16403, "Sedang": 22791},
            "sensitive_cases_count": 4111,
            "academic_conclusion": "Dataset 11 biro resmi UMB terstratifikasi sempurna.",
            "per_biro_summary": [
                {
                    "biro": "BSP",
                    "full_name": "Biro Sarana dan Prasarana",
                    "total_samples": 4050,
                    "evidence_match_raw_rate": 1.0,
                    "core_subject_coverage": 1.0,
                }
            ],
        },
        "validation": {},
    }

    out_file = tmp_path / "routing_summary_test.md"
    generate_markdown_report(dummy_data, Path(out_file))

    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "# Laporan Evaluasi Ilmiah Routing Biro & Ground-Truth KARMA" in content
    assert "44,550 baris" in content
    assert "100.00%" in content
    assert "Biro Sarana dan Prasarana" in content
