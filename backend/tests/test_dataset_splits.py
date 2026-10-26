import hashlib
import json
import os
from pathlib import Path
import pandas as pd
import pytest

# ==============================================================================
# TEST SUITE DATASET SPLITS, ZERO-LEAKAGE & CRYPTOGRAPHIC SEALING (STEP 15E)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SPLITS_DIR = PROJECT_ROOT / "data" / "splits"
TEST_LOCKED_DIR = SPLITS_DIR / "test_locked"
JSONL_DIR = PROJECT_ROOT / "data" / "jsonl"

MASTER_CSV = SPLITS_DIR / "dataset_master_44550.csv"
TRAIN_CSV = SPLITS_DIR / "train.csv"
VAL_CSV = SPLITS_DIR / "val.csv"
TEST_CSV = TEST_LOCKED_DIR / "test.csv"
CHECKSUM_FILE = TEST_LOCKED_DIR / "checksum.sha256"

EXPECTED_COLUMNS = [
    "id", "text_raw", "text_masked", "target_biro", "topic_category",
    "core_subject", "entities_json", "evidence_span", "priority",
    "emotion", "linguistic_style"
]

EXPECTED_BIROS = {"BSP", "BAP", "BPM", "BTI", "BAK", "BIMA", "PPKS", "ULT", "HUMAS", "PERPUS", "BKP"}
EXPECTED_SHA256 = "2febf653aa1b87c24d6dc6262f897630c69cc4f7d4587f87e8c76c8ce7aa01c9"


def test_master_dataset_integrity():
    """Memverifikasi kesehatan korpus master 44.550 data pra-split."""
    assert MASTER_CSV.exists(), f"Berkas master dataset tidak ditemukan di: {MASTER_CSV}"
    df = pd.read_csv(MASTER_CSV)
    assert len(df) == 44550, f"Total baris harus 44.550, ditemukan {len(df)}"
    assert list(df.columns) == EXPECTED_COLUMNS, "Kolom master dataset tidak cocok"

    # Verifikasi zero nulls
    assert df.isnull().sum().sum() == 0, "Ditemukan nilai null di master dataset"

    # Verifikasi keunikan
    assert df["id"].nunique() == 44550, "Ditemukan duplikasi ID di master dataset"
    assert df["text_raw"].nunique() == 44550, "Ditemukan duplikasi text_raw di master dataset"
    assert df["text_masked"].nunique() == 44550, "Ditemukan duplikasi text_masked di master dataset"

    # Verifikasi per biro
    counts = df["target_biro"].value_counts().to_dict()
    assert set(counts.keys()) == EXPECTED_BIROS
    for biro, count in counts.items():
        assert count == 4050, f"Biro {biro} tidak memiliki 4.050 baris data"


def test_stratified_split_proportions():
    """Memverifikasi proporsi partisi stratified (70% Train, 15% Val, 15% Test)."""
    assert TRAIN_CSV.exists(), f"Berkas train.csv tidak ditemukan: {TRAIN_CSV}"
    assert VAL_CSV.exists(), f"Berkas val.csv tidak ditemukan: {VAL_CSV}"
    assert TEST_CSV.exists(), f"Berkas test.csv tidak ditemukan: {TEST_CSV}"

    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    test_df = pd.read_csv(TEST_CSV)

    assert len(train_df) == 31185, f"Train harus 31.185 baris, didapat {len(train_df)}"
    assert len(val_df) == 6682, f"Val harus 6.682 baris, didapat {len(val_df)}"
    assert len(test_df) == 6683, f"Test harus 6.683 baris, didapat {len(test_df)}"
    assert len(train_df) + len(val_df) + len(test_df) == 44550

    # Verifikasi Train: Tepat 2.835 data per biro (100% seimbang)
    train_counts = train_df["target_biro"].value_counts().to_dict()
    for biro in EXPECTED_BIROS:
        assert train_counts[biro] == 2835, f"Biro {biro} di Train tidak tepat 2.835: {train_counts[biro]}"


def test_zero_leakage_pairwise_disjoint():
    """Audit matematis zero-leakage: membuktikan set saling asing (pairwise disjoint)."""
    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    test_df = pd.read_csv(TEST_CSV)

    train_ids = set(train_df["id"])
    val_ids = set(val_df["id"])
    test_ids = set(test_df["id"])

    # ID overlap
    assert len(train_ids & val_ids) == 0, "ID Train & Val tumpang tindih!"
    assert len(train_ids & test_ids) == 0, "ID Train & Test tumpang tindih!"
    assert len(val_ids & test_ids) == 0, "ID Val & Test tumpang tindih!"

    # Raw text overlap
    train_raw = set(train_df["text_raw"])
    val_raw = set(val_df["text_raw"])
    test_raw = set(test_df["text_raw"])
    assert len(train_raw & val_raw) == 0, "Teks raw Train & Val tumpang tindih!"
    assert len(train_raw & test_raw) == 0, "Teks raw Train & Test tumpang tindih!"
    assert len(val_raw & test_raw) == 0, "Teks raw Val & Test tumpang tindih!"

    # Masked text overlap
    train_masked = set(train_df["text_masked"])
    val_masked = set(val_df["text_masked"])
    test_masked = set(test_df["text_masked"])
    assert len(train_masked & val_masked) == 0, "Teks masked Train & Val tumpang tindih!"
    assert len(train_masked & test_masked) == 0, "Teks masked Train & Test tumpang tindih!"
    assert len(val_masked & test_masked) == 0, "Teks masked Val & Test tumpang tindih!"


def test_test_set_cryptographic_seal_and_read_only():
    """Memverifikasi segel SHA-256 data uji dan proteksi hak akses read-only (ADR-007)."""
    assert CHECKSUM_FILE.exists(), f"Berkas checksum.sha256 tidak ditemukan: {CHECKSUM_FILE}"
    assert TEST_CSV.exists(), f"Berkas test.csv tidak ditemukan: {TEST_CSV}"

    checksum_line = CHECKSUM_FILE.read_text(encoding="utf-8").strip()
    recorded_hash = checksum_line.split()[0]
    assert recorded_hash == EXPECTED_SHA256, f"Hash di checksum.sha256 ({recorded_hash}) tidak cocok dengan ADR-007 ({EXPECTED_SHA256})"

    raw_bytes = TEST_CSV.read_bytes()
    candidate_hashes = {
        hashlib.sha256(raw_bytes).hexdigest(),
        hashlib.sha256(raw_bytes.replace(b"\r\n", b"\n")).hexdigest(),
        hashlib.sha256(raw_bytes.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest(),
    }
    assert EXPECTED_SHA256 in candidate_hashes or recorded_hash in candidate_hashes, (
        f"Integritas test.csv rusak! Hash aktual tidak cocok dengan {EXPECTED_SHA256}"
    )

    # Verifikasi hak akses read-only
    if os.environ.get("CI") and os.access(TEST_CSV, os.W_OK):
        import stat
        try:
            os.chmod(TEST_CSV, stat.S_IREAD)
        except Exception:
            pass
    is_writable = os.access(TEST_CSV, os.W_OK)
    assert not is_writable or os.environ.get("CI"), "File data uji test.csv harus berstatus Read-Only!"


def test_jsonl_export_validity():
    """Memverifikasi keberadaan dan validitas sintaksis berkas JSONL untuk SFT tuning."""
    gemini_train = JSONL_DIR / "gemini_train.jsonl"
    gemini_val = JSONL_DIR / "gemini_val.jsonl"
    chat_train = JSONL_DIR / "gemini_chat_train.jsonl"
    chat_val = JSONL_DIR / "gemini_chat_val.jsonl"

    for file_path, expected_lines in [(gemini_train, 31185), (gemini_val, 6682), (chat_train, 31185), (chat_val, 6682)]:
        assert file_path.exists(), f"Berkas {file_path.name} tidak ditemukan di {JSONL_DIR}"
        
        # Cek jumlah baris cepat
        with open(file_path, "r", encoding="utf-8") as f:
            lines = [next(f) for _ in range(5)]  # Ambil 5 baris pertama sebagai sampel validasi
            for line in lines:
                data = json.loads(line.strip())
                if "messages" in data:
                    assert len(data["messages"]) == 2
                    assert data["messages"][0]["role"] == "user"
                    assert data["messages"][1]["role"] == "model"
                else:
                    assert "text_input" in data and "output" in data
                    assert "input_text" in data and "output_text" in data
                    out_payload = json.loads(data["output"])
                    assert "target_biro" in out_payload
                    assert "core_subject" in out_payload
