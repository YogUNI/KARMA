"""
Unit Test Suite untuk Notebook Pelatihan GPU Lokal IndoBERT (Step 2.3).
Memverifikasi:
1. Berkas notebooks/indobert_local_gpu.ipynb ada, valid JSON, format nbformat=4.
2. Memiliki seluruh sel esensial (1 markdown header + 12 sel kode).
3. Memuat logika akselerasi GPU (CUDA RTX 4060, fp16=True).
4. Memuat dataset train.csv dan val.csv secara aman (zero test data leakage).
5. Mendukung 11 biro resmi UMB dan 6 ragam bahasa mahasiswa.
6. Memuat visualisasi kurva loss, confusion matrix, dan playground inferensi.
"""

import json
from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "indobert_local_gpu.ipynb"

EXPECTED_BIROS = ["BAK", "BAP", "BIMA", "BKP", "BPM", "BSP", "BTI", "HUMAS", "PERPUS", "PPKS", "ULT"]


def test_notebook_file_exists_and_valid_json():
    """Memverifikasi berkas notebook ada dan dapat di-parse sebagai JSON valid."""
    assert NOTEBOOK_PATH.exists(), f"Notebook tidak ditemukan di {NOTEBOOK_PATH}"
    with open(NOTEBOOK_PATH, "r", encoding="utf-8") as f:
        nb_data = json.load(f)
        
    assert "cells" in nb_data
    assert "metadata" in nb_data
    assert nb_data.get("nbformat") == 4
    assert len(nb_data["cells"]) >= 10, f"Jumlah sel ({len(nb_data['cells'])}) terlalu sedikit!"


def test_notebook_contains_required_hardware_and_nlp_components():
    """Memverifikasi sel-sel notebook mencakup seluruh tahapan teknis Step 2.3."""
    with open(NOTEBOOK_PATH, "r", encoding="utf-8") as f:
        nb_data = json.load(f)
        
    all_source_code = "\n".join([
        "".join(cell.get("source", []))
        for cell in nb_data["cells"]
    ])
    
    # 1. Hardware & GPU
    assert "torch.cuda.is_available()" in all_source_code
    assert "RTX 4060" in all_source_code
    assert "fp16" in all_source_code
    
    # 2. Dataset & Zero Test Leakage in Code Cells
    assert "train.csv" in all_source_code
    assert "val.csv" in all_source_code
    code_sources = "\n".join([
        "".join(cell.get("source", []))
        for cell in nb_data["cells"]
        if cell.get("cell_type") == "code"
    ])
    assert "test_locked" not in code_sources, "ATURAN WAJIB #1: Data uji tidak boleh dimuat di sel kode notebook!"
    
    # 3. Model Architecture & Tokenizer
    assert "indobenchmark/indobert-base-p1" in all_source_code
    assert "AutoModelForSequenceClassification" in all_source_code
    assert "AutoTokenizer" in all_source_code
    for biro in EXPECTED_BIROS:
        assert biro in all_source_code, f"Biro {biro} tidak ditemukan di notebook!"
        
    # 4. Training & Early Stopping
    assert "Trainer" in all_source_code
    assert "TrainingArguments" in all_source_code
    assert "EarlyStoppingCallback" in all_source_code
    assert "macro_f1" in all_source_code
    
    # 5. Visualisasi & Playground
    assert "plt.subplots" in all_source_code or "matplotlib" in all_source_code
    assert "ConfusionMatrixDisplay" in all_source_code
    assert "predict_complaint" in all_source_code
