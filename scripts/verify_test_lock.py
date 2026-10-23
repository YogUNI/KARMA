import hashlib
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# SCRIPT VERIFIKASI INTEGRITAS SEGEL KRIPTOGRAFIS DATA UJI (STEP 15C)
# Sesuai Aturan WAJIB #1 AGENTS.md & ADR-007
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_DIR = PROJECT_ROOT / "data" / "splits" / "test_locked"
TEST_CSV = TEST_DIR / "test.csv"
CHECKSUM_FILE = TEST_DIR / "checksum.sha256"

EXPECTED_SHA256 = "2febf653aa1b87c24d6dc6262f897630c69cc4f7d4587f87e8c76c8ce7aa01c9"


def verify_test_lock():
    print("=" * 80)
    print("[VERIFIKASI] MEMERIKSA INTEGRITAS SEGEL KRIPTOGRAFIS DATA UJI")
    print("=" * 80)

    # 1. Pastikan berkas ada
    assert TEST_CSV.exists(), f"Berkas data uji tidak ditemukan: {TEST_CSV}"
    assert CHECKSUM_FILE.exists(), f"Berkas checksum tidak ditemukan: {CHECKSUM_FILE}"

    # 2. Baca Checksum
    checksum_line = CHECKSUM_FILE.read_text(encoding="utf-8").strip()
    recorded_hash = checksum_line.split()[0]
    print(f"-> Hash tercatat di checksum.sha256 : {recorded_hash}")
    assert recorded_hash == EXPECTED_SHA256, f"Hash tercatat tidak cocok dengan ADR-007! Tercatat: {recorded_hash}"

    # 3. Hitung Ulang Hash Nyata dari test.csv
    actual_hash = hashlib.sha256(TEST_CSV.read_bytes()).hexdigest()
    print(f"-> Hash aktual dihitung dari disk   : {actual_hash}")
    assert actual_hash == recorded_hash, f"INTEGRITAS RUSAK! Hash aktual tidak cocok dengan checksum: {actual_hash} vs {recorded_hash}"

    # 4. Verifikasi Proteksi Read-Only
    is_writable = os.access(TEST_CSV, os.W_OK)
    print(f"-> Hak Akses Tulis (Write Permission): {'TERKUNCI READ-ONLY [OK]' if not is_writable else 'PERINGATAN: Berkas memiliki izin tulis'}")
    assert not is_writable, "File data uji test.csv harus berstatus Read-Only!"

    print("\n" + "=" * 80)
    print("[SUCCESS] 100% DATA UJI TERSEGEL UTUH & VALID SESUAI ATURAN WAJIB #1!")
    print(f"-> SHA-256 Ratified: {actual_hash}")
    print("=" * 80)
    return True


if __name__ == "__main__":
    verify_test_lock()
