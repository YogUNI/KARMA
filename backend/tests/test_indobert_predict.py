"""
Unit test untuk modul inferensi mandiri IndoBERT Base (ml/indobert/predict.py) — Step 2.4.

Memverifikasi:
1. Inisialisasi kelas IndoBertPredictor dan pemuatan bobot dari weights/best_model.
2. Keakuratan prediksi pada berbagai variasi gaya bahasa kampus UMB.
3. Kepatuhan skema data return dictionary.
4. Pemenuhan ambang batas latensi Definition of Done (DoD < 50 ms).
5. Inferensi batch (predict_batch).
6. Penanganan error input kosong.
7. Pemanggilan fungsi modular predict_biro().
8. ATURAN WAJIB #1: Zero test data leakage (SHA-256 test_locked/test.csv tidak disentuh).
"""

import sys
import hashlib
from pathlib import Path
import pytest

# Pastikan root direktori proyek ada di sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

pytest.importorskip("torch", reason="torch is required for IndoBERT predict tests")
pytest.importorskip("transformers", reason="transformers is required for IndoBERT predict tests")

from ml.indobert.predict import (
    IndoBertPredictor,
    get_indobert_predictor,
    predict_biro,
    OFFICIAL_BIROS,
    BIRO_FULL_NAMES,
    DEFAULT_WEIGHTS_DIR
)

TEST_LOCKED_DIR = BASE_DIR / "data" / "splits" / "test_locked"
TEST_CSV = TEST_LOCKED_DIR / "test.csv"
CHECKSUM_FILE = TEST_LOCKED_DIR / "checksum.sha256"


@pytest.fixture(scope="module")
def predictor():
    """Fixture module-scoped IndoBertPredictor agar bobot 124M hanya dimuat sekali di tes."""
    if not DEFAULT_WEIGHTS_DIR.exists():
        pytest.skip(f"IndoBERT model weights not present at {DEFAULT_WEIGHTS_DIR}")
    return get_indobert_predictor(DEFAULT_WEIGHTS_DIR)


def test_indobert_predictor_initialization(predictor):
    """Memverifikasi inisialisasi IndoBertPredictor berhasil memuat model, tokenizer, dan 11 kelas biro."""
    assert predictor.model is not None, "Model IndoBERT gagal dimuat."
    assert predictor.tokenizer is not None, "Tokenizer IndoBERT gagal dimuat."
    assert len(predictor.id2label) == 11, f"Jumlah kelas biro harus 11, terbaca: {len(predictor.id2label)}"
    assert len(predictor.label2id) == 11
    
    # Cek seluruh 11 biro resmi terdaftar
    for biro in OFFICIAL_BIROS:
        assert biro in predictor.label2id, f"Biro {biro} tidak ditemukan di label2id"


def test_indobert_predict_single_schema(predictor):
    """Memverifikasi struktur dan tipe data dictionary hasil prediksi teks tunggal."""
    text = "AC di ruang D302 mati total dan panas banget tolong diperbaiki"
    res = predictor.predict(text, top_k=3)
    
    assert isinstance(res, dict)
    assert "target_biro" in res
    assert "predicted_biro" in res
    assert "biro_name" in res
    assert "confidence_score" in res
    assert "top_biros" in res
    assert "probabilities" in res
    assert "latency_ms" in res
    assert "device_used" in res
    assert "model_name" in res
    
    assert res["predicted_biro"] in OFFICIAL_BIROS
    assert 0.0 <= res["confidence_score"] <= 1.0
    assert len(res["top_biros"]) == 3
    assert len(res["probabilities"]) == 11
    assert res["latency_ms"] > 0


@pytest.mark.parametrize(
    "style,text,expected_biro",
    [
        (
            "Slang Jaksel",
            "Jujurly ac di d302 mati total gerah parah bgt min tolong bgt difix secepatnya",
            "BSP"
        ),
        (
            "Typo WA",
            "min bap tlg bgt nilai krs semester 4 gw ilang dr khs sia padahal udh ikut uas",
            "BAP"
        ),
        (
            "Formal Santun",
            "Selamat pagi Bapak/Ibu, mohon informasi terkait prosedur legalisir ijazah dan transkrip nilai di ULT Gedung D.",
            "ULT"
        ),
        (
            "Curhat Emosional",
            "Gue udah bayar spp cicilan 2 via virtual account bank bca tapi di portal bak masih ketulis belum lunas, panik bgt mau sidang skripsi minggu depan",
            "BAK"
        ),
    ]
)
def test_indobert_predict_accuracy_styles(predictor, style, text, expected_biro):
    """Menguji keakuratan disposisi model IndoBERT pada 4 variasi ragam bahasa mahasiswa UMB."""
    res = predictor.predict(text, top_k=3)
    assert res["predicted_biro"] == expected_biro, (
        f"Gagal pada gaya '{style}': Diprediksi '{res['predicted_biro']}', diharapkan '{expected_biro}'"
    )
    assert res["confidence_score"] >= 0.80, (
        f"Confidence score terlalu rendah ({res['confidence_score']:.4f}) untuk gaya '{style}'"
    )


def test_indobert_predict_latency_dod(predictor):
    """
    Kriteria Definition of Done (DoD):
    Latensi inferensi per keluhan harus sangat cepat (< 50 ms pada hardware lokal).
    """
    text = "Permohonan pengajuan proposal dana kegiatan ormawa BEM UMB"
    # Warmup
    _ = predictor.predict(text)
    
    # Ukur inferensi
    latencies = []
    for _ in range(10):
        r = predictor.predict(text)
        latencies.append(r["latency_ms"])
        
    avg_latency = sum(latencies) / len(latencies)
    assert avg_latency < 50.0, f"Rata-rata latensi ({avg_latency:.2f} ms) melebihi batas toleransi DoD 50 ms."


def test_indobert_predict_batch(predictor):
    """Memverifikasi inferensi batch pada sekumpulan teks keluhan."""
    texts = [
        "ac kelas bocor di gedung tower",
        "jadwal krs bentrok tidak bisa simpan sia",
        "surat permohonan aktif kuliah belum selesai di ult"
    ]
    results = predictor.predict_batch(texts, batch_size=2, top_k=2)
    assert len(results) == 3
    
    expected_biros = ["BSP", "BAP", "ULT"]
    for res, expected in zip(results, expected_biros):
        assert res["predicted_biro"] == expected
        assert len(res["top_biros"]) == 2


def test_indobert_predict_empty_input(predictor):
    """Memverifikasi bahwa input teks kosong memicu ValueError secara aman dan terprediksi."""
    with pytest.raises(ValueError):
        predictor.predict("")
        
    with pytest.raises(ValueError):
        predictor.predict("   \n\t  ")


def test_indobert_predict_biro_module_function():
    """Memverifikasi fungsi modular predict_biro() sesuai spesifikasi FASE 2 Step 2.4."""
    text = "portal sia error dan email student umb tidak bisa login tolong reset password akun bti"
    res = predict_biro(text, top_k=3)
    assert isinstance(res, dict)
    assert res["predicted_biro"] == "BTI"
    assert res["confidence_score"] > 0.90


def test_test_data_zero_leakage():
    """
    ATURAN WAJIB #1:
    Memverifikasi integritas data uji test_locked/test.csv tidak disentuh oleh modul inferensi.
    """
    assert TEST_CSV.exists()
    assert CHECKSUM_FILE.exists()
    
    expected_hash = CHECKSUM_FILE.read_text(encoding="utf-8").strip().split()[0]
    with open(TEST_CSV, "rb") as f:
        actual_hash = hashlib.sha256(f.read()).hexdigest()
        
    assert actual_hash == expected_hash, "ATURAN WAJIB #1 TERLANGGAR: Hash test.csv berubah!"
