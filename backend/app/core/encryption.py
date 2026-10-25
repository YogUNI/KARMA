"""
Modul Enkripsi Simetris Privasi Kontak Mahasiswa (backend/app/core/encryption.py)
Mengimplementasikan tugas T-67 (docs/14_ROADMAP_TASKS.md & docs/10_SECURITY_PRIVACY_ETHICS.md §2).

Menggunakan algoritma Fernet (AES-128-CBC + PKCS7 + HMAC-SHA256 authenticated encryption)
dari library resmi cryptography==50.0.2 (docs/20_TECH_STACK.md §2).

Aturan Kritis:
1. Data kontak opsional (No HP WhatsApp atau Email) yang diinput mahasiswa dienkripsi sebelum disimpan ke DB.
2. Tanpa CONTACT_ENCRYPTION_KEY yang valid, sistem MENOLAK menyimpan kontak (raise RuntimeError).
3. Data kontak tidak pernah dikembalikan ke publik (GET /api/complaints/{ticket}/status menjamin zero contact leak).
4. Hanya didekripsi saat admin biro yang berwenang membuka detail keluhan (GET /api/admin/complaints/{id}).
"""

import logging
from typing import Optional
from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings

logger = logging.getLogger(__name__)


def generate_encryption_key() -> str:
    """Menghasilkan kunci Fernet baru 32-byte URL-safe base64 valid."""
    return Fernet.generate_key().decode("utf-8")


def get_fernet_instance(key_override: Optional[str] = None) -> Fernet:
    """
    Menginisialisasi instance Fernet dari settings atau key_override.
    Jika kunci tidak tersedia/kosong, menolak memproses (raise RuntimeError).
    """
    key = key_override if key_override is not None else settings.CONTACT_ENCRYPTION_KEY
    if not key or not str(key).strip():
        raise RuntimeError(
            "CONTACT_ENCRYPTION_KEY belum dikonfigurasi. Sistem menolak memproses kontak mahasiswa tanpa proteksi kriptografis (T-67)."
        )
    try:
        return Fernet(key.strip().encode("utf-8") if isinstance(key, str) else key)
    except Exception as exc:
        raise ValueError(f"Format CONTACT_ENCRYPTION_KEY tidak valid: {exc}")


def encrypt_contact(contact: Optional[str], key_override: Optional[str] = None) -> Optional[str]:
    """
    Mengenkripsi nomor kontak/email mahasiswa menjadi ciphertext Fernet.
    Jika contact None atau kosong, mengembalikan None.
    Jika kunci tidak tersedia, menolak menyimpan kontak (raise RuntimeError).
    """
    if not contact or not contact.strip():
        return None

    clean_contact = contact.strip()
    fernet = get_fernet_instance(key_override=key_override)
    encrypted_bytes = fernet.encrypt(clean_contact.encode("utf-8"))
    return encrypted_bytes.decode("utf-8")


def decrypt_contact(ciphertext: Optional[str], key_override: Optional[str] = None) -> Optional[str]:
    """
    Mendekripsi ciphertext kontak mahasiswa menjadi plaintext.
    Jika ciphertext None atau kosong, mengembalikan None.
    Jika token tidak valid (kunci salah / tamper), mengembalikan None dengan log warning.
    """
    if not ciphertext or not ciphertext.strip():
        return None

    try:
        fernet = get_fernet_instance(key_override=key_override)
        decrypted_bytes = fernet.decrypt(ciphertext.strip().encode("utf-8"))
        return decrypted_bytes.decode("utf-8")
    except InvalidToken:
        logger.warning("Gagal mendekripsi kontak mahasiswa: InvalidToken (kunci berbeda atau ciphertext korup).")
        return None
    except Exception as exc:
        logger.error(f"Error saat dekripsi kontak mahasiswa: {exc}")
        return None
