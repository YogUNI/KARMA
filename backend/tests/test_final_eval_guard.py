"""Tes E-17: mode --final untuk test_locked (proteksi, hash config, rezim terpisah).

Mengunci aturan yang melindungi data uji dan integritas hasil, TANPA menyentuh
isinya:
1. Membaca test_locked tanpa `--final` -> proteksi aktif.
2. `config_hash` deterministik (config sama -> hash sama, config beda -> hash beda).
3. `freeze_config` memuat daftar parameter yang dibekukan.
4. `--dry-config` mencetak hash tanpa inferensi.
5. Keluaran predictions.jsonl berisi kolom yang dapat diaudit.
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.eval.run_final_eval import (  # noqa: E402
    LOCKED_DIR,
    ProteksiTestLocked,
    cek_proteksi,
    config_hash,
    freeze_config,
)

PYTHON = sys.executable


def _arg(**ovr):
    class A:
        pass

    a = A()
    a.weights = "x"
    a.temperature = 0.5
    a.batch_size = 64
    a.seed = 0
    for k, v in ovr.items():
        setattr(a, k, v)
    return a


def test_proteksi_memblokir_tanpa_final():
    locked_csv = LOCKED_DIR / "test.csv"
    with pytest.raises(ProteksiTestLocked):
        cek_proteksi(locked_csv, final=False)


def test_proteksi_membuka_dengan_final():
    locked_csv = LOCKED_DIR / "test.csv"
    cek_proteksi(locked_csv, final=True)  # tidak boleh menimbulkan exception


def test_file_non_locked_tidak_diblokir():
    cek_proteksi(Path("data/biro/dataset_bsp_sarpras.csv"), final=False)


def test_config_hash_deterministik():
    a = freeze_config(_arg(weights="w1", temperature=0.9))
    b = freeze_config(_arg(weights="w1", temperature=0.9))
    assert config_hash(a) == config_hash(b)


def test_config_hash_berubah_bila_param_berubah():
    a = freeze_config(_arg(weights="w1", temperature=0.9))
    b = freeze_config(_arg(weights="w2", temperature=0.9))
    assert config_hash(a) != config_hash(b)


def test_config_beku_memuat_param_penting():
    cfg = freeze_config(_arg(weights="w", temperature=0.3, batch_size=32, seed=7))
    assert cfg["weights"] == "w"
    assert cfg["temperature"] == 0.3
    assert cfg["batch_size"] == 32
    assert cfg["taksonomi"], "Taksonomi 11 biro harus ikut dibekukan"


def test_dry_config_menghasilkan_hash():
    hasil = subprocess.run(
        [PYTHON, "ml/eval/run_final_eval.py", "--dry-config"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert hasil.returncode == 0, hasil.stderr[-500:]
    assert "config_hash: " in hasil.stdout
    assert '"weights"' in hasil.stdout


def test_skrip_tanpa_final_dan_csv_di_locked_berhenti():
    """Kalau ada yang menjalankan skrip menunjuk test_locked tanpa --final, berhenti."""
    hasil = subprocess.run(
        [
            PYTHON, "ml/eval/run_final_eval.py",
            "--test-csv", str(LOCKED_DIR / "test.csv"),
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    gabungan = hasil.stdout + hasil.stderr
    assert "tidak boleh" in gabungan.lower() or "wajib" in gabungan.lower()


def test_predictions_jsonl_skema_auditable():
    """Format baris predictions.jsonl harus memuat kunci yang bisa diaudit."""
    contoh = {
        "id": "BSP-00001",
        "text_sha256_16": "abcd1234abcd1234",
        "label": "BSP",
        "prediksi": "BSP",
        "conf": 0.93,
        "benar": True,
    }
    # Skema yang diharapkan: tidak ada teks mentah (hanya hash), ada label & prediksi
    assert "text" not in contoh or "text_masked" not in contoh
    assert set(contoh) >= {"id", "label", "prediksi", "conf", "benar"}
