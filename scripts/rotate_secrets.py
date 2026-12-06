"""Rotasi kunci rahasia KARMA (E-28).

Membuat `JWT_SECRET` dan `CONTACT_ENCRYPTION_KEY` baru yang aman, lalu menulisnya
ke `.env` (menimpa baris lama bila ada). Tidak pernah mencetak nilai kunci utuh.

Pemakaian:
    python scripts/rotate_secrets.py            # tulis ke .env
    python scripts/rotate_secrets.py --dry-run  # hanya tampilkan status, tidak menulis

Catatan:
- `JWT_SECRET` baru membuat semua token login lama tidak valid (pengguna harus
  login ulang). Ini konsekuensi yang diterima saat rotasi.
- `CONTACT_ENCRYPTION_KEY` baru membuat kontak pengadu yang tersimpan dengan kunci
  lama TIDAK bisa didekripsi. Jalankan `python scripts/reencrypt_contacts.py`
  SETELAH rotasi bila ada data kontak nyata di database.
"""
from __future__ import annotations

import argparse
import re
import secrets
import shutil
from datetime import datetime
from pathlib import Path

from cryptography.fernet import Fernet

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
CONTOH_PATH = ROOT / ".env.example"


def _baca(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _set(nama: str, nilai: str, teks: str) -> tuple[str, bool]:
    """Ganti `NAMA=...` bila ada, tambahkan di akhir bila tidak ada."""
    pola = re.compile(rf"^{re.escape(nama)}=.*$", re.MULTILINE)
    if pola.search(teks):
        return pola.sub(f"{nama}={nilai}", teks, count=1), True
    akhir = "" if teks.endswith("\n") or not teks else "\n"
    return f"{teks}{akhir}{nama}={nilai}\n", False


def _cetak(label: str, nilai: str | None) -> None:
    """Tampilkan status tanpa membocorkan nilai utuh."""
    if not nilai:
        print(f"  {label:26} : (kosong)")
        return
    print(f"  {label:26} : terisi, {len(nilai)} karakter (…{nilai[-4:]})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Rotasi kunci rahasia KARMA.")
    parser.add_argument("--dry-run", action="store_true", help="Jangan menulis apa pun")
    args = parser.parse_args()

    if not ENV_PATH.exists():
        print(f"[GAGAL] {ENV_PATH} tidak ditemukan.")
        if CONTOH_PATH.exists():
            print("        Salin dulu: cp .env.example .env  (lalu isi DATABASE_URL)")
        return 1

    lama = _baca(ENV_PATH)
    jwt_lama = re.search(r"^JWT_SECRET=(.*)$", lama, re.MULTILINE)
    key_lama = re.search(r"^CONTACT_ENCRYPTION_KEY=(.*)$", lama, re.MULTILINE)

    print("Status kunci saat ini:")
    _cetak("JWT_SECRET", (jwt_lama.group(1).strip() if jwt_lama else "") or None)
    _cetak("CONTACT_ENCRYPTION_KEY", (key_lama.group(1).strip() if key_lama else "") or None)

    jwt_baru = secrets.token_urlsafe(48)
    key_baru = Fernet.generate_key().decode()

    print("\nKunci baru yang akan dipasang:")
    _cetak("JWT_SECRET", jwt_baru)
    _cetak("CONTACT_ENCRYPTION_KEY", key_baru)

    if args.dry_run:
        print("\n[dry-run] Tidak ada file yang diubah.")
        return 0

    cadangan = ENV_PATH.with_name(f".env.backup-{datetime.now():%Y%m%d-%H%M%S}")
    shutil.copy2(ENV_PATH, cadangan)
    print(f"\nCadangan .env ditulis ke: {cadangan.name} (jangan di-commit)")

    baru, _ = _set("JWT_SECRET", jwt_baru, lama)
    baru, _ = _set("CONTACT_ENCRYPTION_KEY", key_baru, baru)
    ENV_PATH.write_text(baru, encoding="utf-8")
    print("Selesai. .env diperbarui dengan kunci baru.")
    print("Konsekuensi: semua sesi login lama tidak valid; kontak lama perlu re-enkripsi.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
