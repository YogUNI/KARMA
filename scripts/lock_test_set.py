import hashlib
import os
import stat
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# SCRIPT PENYEGELAN KRIPTOGRAFIS SHA-256 DATA UJI & PROTEKSI READ-ONLY (STEP 15C)
# Sesuai Aturan WAJIB #1 AGENTS.md & ADR-016 (Single-Task Deep Focus Protocol)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_DIR = PROJECT_ROOT / "data" / "splits" / "test_locked"
TEST_CSV = TEST_DIR / "test.csv"
CHECKSUM_FILE = TEST_DIR / "checksum.sha256"


def lock_test_dataset():
    print("=" * 80)
    print("[START] STEP 15C: PENYEGELAN KRIPTOGRAFIS SHA-256 DATA UJI")
    print("=" * 80)

    assert TEST_CSV.exists(), f"Berkas data uji tidak ditemukan di: {TEST_CSV}"

    # 1. Hitung SHA-256 dari berkas test.csv
    print(f"-> Menghitung sidik jari kriptografis SHA-256 untuk: {TEST_CSV}")
    data = TEST_CSV.read_bytes()
    sha256_hash = hashlib.sha256(data).hexdigest()
    print(f"-> [HASH COMPUTED] SHA-256: {sha256_hash}")

    # 2. Simpan Checksum ke checksum.sha256 (format standar GNU sha256sum)
    checksum_content = f"{sha256_hash}  test.csv\n"
    # Pastikan jika berkas checksum sebelumnya read-only, dibuka sementara
    if CHECKSUM_FILE.exists():
        try:
            os.chmod(CHECKSUM_FILE, stat.S_IWRITE | stat.S_IREAD)
        except Exception:
            pass

    CHECKSUM_FILE.write_text(checksum_content, encoding="utf-8")
    print(f"-> [CHECKSUM WRITTEN] Checksum tersimpan di: {CHECKSUM_FILE}")

    # 3. Kunci Hak Akses Menjadi READ-ONLY
    print("-> Mengunci hak akses berkas test.csv dan checksum.sha256 menjadi READ-ONLY...")
    try:
        os.chmod(TEST_CSV, stat.S_IREAD)
        os.chmod(CHECKSUM_FILE, stat.S_IREAD)
    except Exception as e:
        print(f" -> Catatan chmod python: {e}")

    # Di Windows, gunakan attrib +r untuk proteksi file system level OS
    if sys.platform == "win32":
        try:
            subprocess.run(["attrib", "+r", str(TEST_CSV)], check=True)
            subprocess.run(["attrib", "+r", str(CHECKSUM_FILE)], check=True)
            print(" -> [ATTRIB +R] Proteksi atribut file Read-Only OS Windows aktif.")
        except Exception as e:
            print(f" -> Gagal menjalankan attrib +r: {e}")

    # 4. Verifikasi Status Read-Only
    is_test_readonly = not os.access(TEST_CSV, os.W_OK)
    print(f"-> Status Izin Tulis test.csv (Write Access): {'TERKUNCI / READ-ONLY [OK]' if is_test_readonly else 'MASIH TERBUKA'}")

    print("\n" + "=" * 80)
    print("[DONE] PENYEGELAN KRIPTOGRAFIS STEP 15C SELESAI!")
    print(f"-> Test CSV File : {TEST_CSV}")
    print(f"-> SHA-256 Hash  : {sha256_hash}")
    print(f"-> Checksum File : {CHECKSUM_FILE}")
    print("=" * 80)
    return sha256_hash


if __name__ == "__main__":
    lock_test_dataset()
