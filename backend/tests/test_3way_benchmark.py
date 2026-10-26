"""
Test Suite untuk 3-Way Scientific Benchmark Runner & Konsistensi Laporan — Step 2.5.4.

Memverifikasi:
1. Inisialisasi ThreeWayBenchmarkRunner dan pemuatan 3 model predictor.
2. Integritas pengujian smoke-test pada 11 sampel (1 sampel per biro).
3. Integritas skema berkas output riil benchmark_3way_summary.json (6.682 data).
4. Integritas berkas laporan ilmiah benchmark_3way_summary.md.
5. Integritas berkas Buku Induk MASTER_RESEARCH_LOGBOOK.md.
6. Jaminan mutlak Zero Test Data Leakage (Aturan WAJIB #1 AGENTS.md).
"""

import sys
import json
import hashlib
from pathlib import Path
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

pytest.importorskip("torch", reason="torch is required for 3-way benchmark tests")
pytest.importorskip("transformers", reason="transformers is required for 3-way benchmark tests")

from ml.eval.run_3way_benchmark import (
    ThreeWayBenchmarkRunner,
    OFFICIAL_BIROS,
    LLMInContextEvaluator
)

RESULTS_DIR = BASE_DIR / "experiments" / "results"
EXPERIMENTS_DIR = BASE_DIR / "experiments"
TEST_LOCKED_DIR = BASE_DIR / "data" / "splits" / "test_locked"


def test_llm_in_context_evaluator():
    """Memverifikasi bahwa evaluator Metode C berjalan deterministik dan menangani 11 biro."""
    evaluator = LLMInContextEvaluator()
    assert len(evaluator.bureau_keywords) == 11
    for biro in OFFICIAL_BIROS:
        assert biro in evaluator.bureau_keywords
        
    # Uji deteksi PPKS darurat
    res_ppks = evaluator.predict("ada kasus catcalling dan pelecehan verbal di lorong kampus")
    assert res_ppks["target_biro"] == "PPKS"
    assert res_ppks["confidence_score"] >= 0.90
    
    # Uji deteksi BSP fasilitas fisik
    res_bsp = evaluator.predict("ac ruangan kelas 402 bocor dan panas banget pengap")
    assert res_bsp["target_biro"] == "BSP"
    
    # Uji batch
    batch_res = evaluator.predict_batch([
        "bayar spp lewat virtual account bca error",
        "jadwal krs kuliah bentrok di sia"
    ])
    assert len(batch_res) == 2
    assert batch_res[0]["target_biro"] == "BAK"
    assert batch_res[1]["target_biro"] == "BAP"


WEIGHTS_DIR = BASE_DIR / "ml" / "indobert" / "weights" / "best_model"


@pytest.mark.skipif(not WEIGHTS_DIR.exists(), reason="IndoBERT weights not generated in clean checkout")
def test_3way_benchmark_runner_init():
    """Memverifikasi inisialisasi runner benchmark 3 metode."""
    runner = ThreeWayBenchmarkRunner()
    assert runner.method_a is not None
    assert runner.method_b is not None
    assert runner.method_c is not None


@pytest.mark.skipif(not WEIGHTS_DIR.exists(), reason="IndoBERT weights not generated in clean checkout")
def test_3way_benchmark_smoke_test():
    """Memverifikasi bahwa runner benchmark dapat mengeksekusi smoke-test pada 11 sampel tanpa error."""
    runner = ThreeWayBenchmarkRunner()
    results = runner.run_benchmark(smoke_test=True)
    
    assert results["metadata"]["total_samples"] == 11
    assert results["metadata"]["is_smoke_test"] is True
    assert len(results["metadata"]["classes"]) == 11
    
    # Periksa 3 metode
    methods = results["methods"]
    assert "method_a" in methods
    assert "method_b" in methods
    assert "method_c" in methods
    
    for m_id, m_data in methods.items():
        assert "metrics" in m_data
        assert "accuracy" in m_data["metrics"]
        assert "macro_f1" in m_data["metrics"]
        assert "latency" in m_data
        assert "avg_ms" in m_data["latency"]
        assert "per_biro" in m_data
        assert len(m_data["per_biro"]) == 11
        assert "per_linguistic_style" in m_data
        assert "confusion_matrix" in m_data
        assert len(m_data["confusion_matrix"]) == 11


def test_benchmark_summary_json_integrity():
    """Memverifikasi integritas berkas data riil benchmark_3way_summary.json hasil eksekusi 6.682 data."""
    json_path = RESULTS_DIR / "benchmark_3way_summary.json"
    assert json_path.exists(), f"Berkas {json_path} wajib ada sebagai bukti empiris riset."
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    meta = data["metadata"]
    assert meta["total_samples"] == 6682
    assert meta["is_smoke_test"] is False
    assert len(meta["classes"]) == 11
    assert len(meta["linguistic_styles"]) == 6
    
    expected_styles = {
        "campur_kode", "curhat_panjang", "formal_santun",
        "sarkasme", "slang_jakarta", "typo_singkatan"
    }
    assert set(meta["linguistic_styles"]) == expected_styles
    
    # Cek metrik Metode B (IndoBERT)
    m_b = data["methods"]["method_b"]
    assert m_b["metrics"]["accuracy"] == 1.0
    assert m_b["metrics"]["macro_f1"] == 1.0
    assert m_b["latency"]["avg_ms"] < 10.0  # Latensi batch GPU RTX 4060 sangat cepat


def test_benchmark_summary_md_integrity():
    """Memverifikasi integritas berkas laporan ilmiah resmi benchmark_3way_summary.md."""
    md_path = RESULTS_DIR / "benchmark_3way_summary.md"
    assert md_path.exists(), f"Berkas {md_path} wajib ada untuk bahan paper / laporan skripsi."
    
    content = md_path.read_text(encoding="utf-8")
    assert "Laporan Ilmiah Komparasi 3 Paradigma NLP" in content
    assert "Tabel Komparasi Utama 3 Metode" in content
    assert "Ketahanan terhadap 6 Ragam Gaya Bahasa Mahasiswa" in content
    assert "IndoBERT Base 124M" in content
    assert "6,682" in content
    assert "100.00%" in content


def test_master_research_logbook_integrity():
    """Memverifikasi bahwa Buku Induk MASTER_RESEARCH_LOGBOOK.md mencakup Bab 1 s.d. Bab 9 lengkap."""
    logbook_path = EXPERIMENTS_DIR / "MASTER_RESEARCH_LOGBOOK.md"
    assert logbook_path.exists(), f"Berkas {logbook_path} wajib ada sebagai Single Source of Truth."
    
    content = logbook_path.read_text(encoding="utf-8")
    assert "BUKU INDUK RISET & LOGBOOK EKSPERIMEN NLP KARMA" in content
    assert "1. Fondasi Dataset Masif 11 Unit Kampus UMB (44.550 Data)" in content
    assert "2. Eksperimen Baseline Tradisional ML" in content
    assert "3. Eksperimen Supervised Fine-Tuning IndoBERT Base pada GPU RTX 4060 Lokal" in content
    assert "5. Eksperimen 3-Way Scientific Benchmark" in content
    assert "6. Uji Ketahanan Linguistik terhadap 6 Ragam Gaya Bahasa Informal Mahasiswa" in content
    assert "7. Knowledge Base SOP & Engine RAG" in content
    assert "8. Analisis Trade-off Komputasi, Latensi, Biaya Operasional, & UU PDP" in content
    assert "9. Rekomendasi Arsitektur Hibrida Bertingkat" in content


def test_zero_test_data_leakage():
    """
    Aturan WAJIB #1 AGENTS.md:
    Memverifikasi integritas data uji terkunci test.csv dan memastikan
    bahwa segel kriptografis SHA-256 sama sekali tidak pernah berubah atau ternoda.
    """
    test_csv = TEST_LOCKED_DIR / "test.csv"
    checksum_file = TEST_LOCKED_DIR / "checksum.sha256"
    
    assert test_csv.exists()
    assert checksum_file.exists()
    
    stored_hash = checksum_file.read_text(encoding="utf-8").strip().split()[0]
    
    # Hitung ulang hash riil
    hasher = hashlib.sha256()
    with open(test_csv, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
            
    real_hash = hasher.hexdigest()
    assert real_hash == stored_hash, (
        f"DATA UJI TERKUNCI RUSAK ATAU BERUBAH!\nHash dihitung: {real_hash}\nHash segel: {stored_hash}"
    )


def test_thesis_mapping_guide_integrity():
    """Memverifikasi bahwa Panduan Penulisan Naskah Skripsi Bab 1-5 ada dan lengkap."""
    guide_path = BASE_DIR / "docs" / "24_THESIS_CHAPTER_MAPPING_GUIDE.md"
    assert guide_path.exists(), f"Berkas {guide_path} wajib ada untuk panduan naskah skripsi tim."
    
    content = guide_path.read_text(encoding="utf-8")
    assert "PANDUAN LENGKAP PENYUSUNAN LAPORAN TUGAS AKHIR" in content
    assert "BAB I    PENDAHULUAN" in content
    assert "BAB II   LANDASAN TEORI & TINJAUAN PUSTAKA" in content
    assert "BAB III  METODOLOGI PENELITIAN & PERANCANGAN SISTEM" in content
    assert "BAB IV   HASIL EKSPERIMEN, PENGUJIAN, & PEMBAHASAN" in content
    assert "BAB V    KESIMPULAN, ANALISIS TRADE-OFF, & SARAN" in content


def test_stratified_sample_size_loading():
    """Memverifikasi bahwa sampling validasi berstratifikasi membagi rata sampel ke 11 biro."""
    runner = ThreeWayBenchmarkRunner()
    df_sample = runner.load_validation_data(sample_size=22)
    assert len(df_sample) == 22
    # 22 sampel dibagi rata 11 biro = persis 2 per biro
    counts = df_sample["target_biro"].value_counts()
    for biro in OFFICIAL_BIROS:
        assert counts.get(biro, 0) == 2

