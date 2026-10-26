"""
Unit Test Suite untuk Modul Arsitektur Training IndoBERT (Metode B) - Step 2.2.
Memverifikasi:
1. Skrip ml/indobert/train.py memiliki komponen arsitektur modular yang valid.
2. Pemetaan kelas mencakup tepat 11 Biro Resmi UMB.
3. Tokenizer IndoBERT dapat memproses teks keluhan dengan padding/truncation max_length=128.
4. PyTorch Dataset menghasilkan tensor input_ids, attention_mask, dan labels bertipe long.
5. compute_metrics menghitung metrik akurasi dan Macro-F1 dengan benar.
6. Deteksi hardware mengenali GPU NVIDIA GeForce RTX 4060 lokal.
7. Artefak model tersimpan di weights/best_model (config.json, label2id.json, id2label.json).
8. Aturan Wajib #1: test_locked/test.csv tidak disentuh dan checksum SHA-256 tetap utuh.
"""

import hashlib
import json
import os
import sys
from pathlib import Path
import pytest
import torch
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
INDOBERT_DIR = PROJECT_ROOT / "ml" / "indobert"
WEIGHTS_DIR = INDOBERT_DIR / "weights" / "best_model"
RESULTS_DIR = PROJECT_ROOT / "experiments" / "results"
TEST_LOCKED_DIR = PROJECT_ROOT / "data" / "splits" / "test_locked"
CHECKSUM_FILE = TEST_LOCKED_DIR / "checksum.sha256"
TEST_CSV = TEST_LOCKED_DIR / "test.csv"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

pytest.importorskip("torch", reason="torch is required for IndoBERT training tests")
pytest.importorskip("transformers", reason="transformers is required for IndoBERT training tests")

from ml.indobert.train import (
    OFFICIAL_BIROS,
    BIRO_FULL_NAMES,
    KarmaIndoBertDataset,
    compute_metrics,
    DEFAULT_MODEL_NAME
)
from transformers import AutoTokenizer

EXPECTED_BIROS = {"BAK", "BAP", "BIMA", "BKP", "BPM", "BSP", "BTI", "HUMAS", "PERPUS", "PPKS", "ULT"}


def test_taxonomy_and_biro_mappings():
    """Memverifikasi taksonomi 11 biro resmi UMB terdefinisi lengkap."""
    assert len(OFFICIAL_BIROS) == 11
    assert set(OFFICIAL_BIROS) == EXPECTED_BIROS
    assert len(BIRO_FULL_NAMES) == 11
    assert set(BIRO_FULL_NAMES.keys()) == EXPECTED_BIROS


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA GPU RTX 4060 only available on local workstation")
def test_hardware_gpu_detection():
    """Memverifikasi lingkungan eksekusi GPU lokal (ADR-017)."""
    assert torch.cuda.is_available(), "CUDA harus aktif untuk pelatihan lokal RTX 4060!"
    device_name = torch.cuda.get_device_name(0)
    assert "RTX 4060" in device_name, f"Device terdeteksi ({device_name}) bukan RTX 4060!"


def test_tokenizer_and_dataset():
    """Memverifikasi tokenizer dan KarmaIndoBertDataset menghasilkan batch tensor yang tepat."""
    tokenizer = AutoTokenizer.from_pretrained(DEFAULT_MODEL_NAME)
    sample_texts = [
        "AC di ruang D-302 mati tolong segera diperbaiki gerah banget min",
        "Jadwal kuliah bentrok di SIA saat pengisian KRS semester baru"
    ]
    sample_labels = [5, 1]  # BSP, BAP
    
    dataset = KarmaIndoBertDataset(sample_texts, sample_labels, tokenizer, max_length=128)
    assert len(dataset) == 2
    
    item = dataset[0]
    assert "input_ids" in item
    assert "attention_mask" in item
    assert "labels" in item
    assert item["input_ids"].shape == torch.Size([128])
    assert item["attention_mask"].shape == torch.Size([128])
    assert item["labels"].item() == 5
    assert item["labels"].dtype == torch.int64


def test_compute_metrics_calculation():
    """Memverifikasi fungsi compute_metrics menghitung accuracy dan macro_f1 secara akurat."""
    # Dummy logits untuk 3 sampel dengan 11 kelas
    logits = np.zeros((3, 11))
    logits[0, 2] = 5.0  # Prediksi kelas 2
    logits[1, 5] = 5.0  # Prediksi kelas 5
    logits[2, 8] = 5.0  # Prediksi kelas 8
    
    labels = np.array([2, 5, 0])  # Sampel ke-3 salah (true=0, pred=8)
    
    metrics = compute_metrics((logits, labels))
    assert "accuracy" in metrics
    assert "macro_f1" in metrics
    assert "macro_precision" in metrics
    assert "macro_recall" in metrics
    assert "weighted_f1" in metrics
    assert round(metrics["accuracy"], 2) == 0.67


@pytest.mark.skipif(not WEIGHTS_DIR.exists(), reason="IndoBERT weights not generated in clean checkout")
def test_model_weights_and_metadata_exist():
    """Memverifikasi artefak model IndoBERT tersimpan dan valid."""
    assert WEIGHTS_DIR.exists(), f"Direktori bobot tidak ditemukan: {WEIGHTS_DIR}"
    
    config_file = WEIGHTS_DIR / "config.json"
    label2id_file = WEIGHTS_DIR / "label2id.json"
    id2label_file = WEIGHTS_DIR / "id2label.json"
    
    assert config_file.exists()
    assert label2id_file.exists()
    assert id2label_file.exists()
    
    with open(label2id_file, "r", encoding="utf-8") as f:
        l2i = json.load(f)
    assert set(l2i.keys()) == EXPECTED_BIROS
    assert len(l2i) == 11
    
    with open(config_file, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    assert len(cfg.get("id2label", {})) == 11


def test_indobert_results_json_schema():
    """Memverifikasi berkas metrik resmi indobert_val.json memuat struktur data yang lengkap."""
    json_path = RESULTS_DIR / "indobert_val.json"
    assert json_path.exists(), f"Berkas indobert_val.json tidak ditemukan: {json_path}"
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    assert "metadata" in data
    assert "metrics" in data
    assert "per_biro" in data
    assert "per_linguistic_style" in data
    assert "confusion_matrix" in data
    
    meta = data["metadata"]
    assert "RTX 4060" in meta["hardware"]["device"]
    assert meta["hardware"]["mixed_precision"] == "fp16"
    assert meta["dataset_split"]["classes_count"] == 11


def test_test_data_zero_leakage():
    """
    ATURAN WAJIB #1:
    Memverifikasi integritas data uji test_locked/test.csv tidak disentuh oleh modul training.
    """
    assert TEST_CSV.exists()
    assert CHECKSUM_FILE.exists()
    
    expected_hash = CHECKSUM_FILE.read_text(encoding="utf-8").strip().split()[0]
    with open(TEST_CSV, "rb") as f:
        actual_hash = hashlib.sha256(f.read()).hexdigest()
        
    assert actual_hash == expected_hash, "ATURAN WAJIB #1 TERLANGGAR: Hash test.csv berubah!"
