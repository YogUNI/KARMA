"""Tes E-27: masking hardening (nama tanpa pemicu, NIK, rekening) dan riwayat chat.

Audit 2026-11-30 menemukan:
- `saya Budi Santoso nim 41521010045` -> nama lolos (pola lama hanya "nama saya")
- `nama: budi santoso, NIK 3171234567890001` -> nama + NIK lolos
- `pak ahmad` (huruf kecil) -> lolos
- `chat_service` meneruskan `request.history` ke LLM TANPA masking
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.masking import mask_complaint  # noqa: E402

NAMA_CONTOH = ["Budi Santoso", "Siti Aminah", "Ahmad Fauzi"]
NIK_CONTOH = "3171234567890001"


def _masked(text: str) -> str:
    return mask_complaint(text).text_masked


@pytest.mark.parametrize("nama", NAMA_CONTOH)
def test_nama_setelah_kata_saya(nama):
    hasil = _masked(f"saya {nama} nim 41521010045 tolong bantu")
    assert nama not in hasil, f"Nama masih lolos: {hasil}"
    assert "41521010045" not in hasil, f"NIM masih lolos: {hasil}"


def test_nama_dengan_label_nama():
    hasil = _masked("nama: budi santoso, NIK 3171234567890001, tolong dicek")
    assert "budi santoso" not in hasil.lower(), f"Nama masih lolos: {hasil}"
    assert NIK_CONTOH not in hasil, f"NIK masih lolos: {hasil}"


def test_nik_16_digit_disamarkan_sebagai_nik():
    hasil = _masked(f"nomor NIK saya {NIK_CONTOH} dipakai orang lain")
    assert NIK_CONTOH not in hasil
    assert "[NIK]" in hasil, f"NIK harus jadi token [NIK], dapat: {hasil}"


def test_nomor_rekening():
    hasil = _masked("tolong kirim ke rekening 1234567890 a.n. budi santoso")
    assert "1234567890" not in hasil
    assert "[REKENING]" in hasil, hasil


def test_sapaan_huruf_kecil():
    hasil = _masked("pak ahmad tolong bantu urusan krs saya")
    assert "ahmad" not in hasil.lower(), f"Sapaan + nama masih lolos: {hasil}"


def test_gelar_dosen_tetap_dipertahankan():
    hasil = _masked("Dr. Siti Aminah belum mengisi nilai")
    assert "Dr." in hasil
    assert "Siti Aminah" not in hasil


def test_teks_tanpa_pii_tidak_berubah_berlebihan():
    teks = "AC di ruang D-202 mati total sejak kemarin, kelas jadi panas"
    hasil = _masked(teks)
    assert "AC" in hasil and "D-202" in hasil


def test_mapping_tidak_menyimpan_teks_penuh():
    res = mask_complaint("saya Budi Santoso nim 41521010045")
    assert res.text_masked != "saya Budi Santoso nim 41521010045"
    assert all(len(k) < 60 for k in res.mapping)


def test_riwayat_chat_disamarkan_dan_dibatasi():
    """Prompt yang dikirim ke LLM tidak boleh memuat PII dari riwayat chat."""
    from app.services.chat_service import ChatService

    service = ChatService.__new__(ChatService)  # hindari inisialisasi provider
    from app.schemas.chat import ChatMessage

    history = [
        ChatMessage(role="user", content=f"saya Budi Santoso nim 41521010045, pesan {i}")
        for i in range(10)
    ]
    ctx = service._format_conversation_context(
        current_message="tolong bantu KRS saya", history=history, max_history=6
    )

    assert "Budi Santoso" not in ctx, "Nama dari riwayat lolos ke prompt"
    assert "41521010045" not in ctx, "NIM dari riwayat lolos ke prompt"
    assert len(ctx) <= 4500, f"Konteks riwayat terlalu panjang: {len(ctx)} karakter"
