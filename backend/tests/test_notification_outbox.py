"""Tes E-20: notifikasi tiket lewat outbox, tanpa teks keluhan.

Mengunci:
1. Notifikasi TIDAK PERNAH memuat teks keluhan (hanya kode tiket/biro/kategori/
   prioritas/tenggat) — AGENTS.md aturan 4.
2. Default MATI: tidak ada yang dikirim kecuali `NOTIFICATION_ENABLED=true`.
3. Kanal `log` mengirim tanpa SMTP; kanal tak dikenal tidak melempar.
4. SMTP tanpa host tidak melempar ke pemanggil (dikembalikan sebagai status).
5. `bangun_notifikasi` membaca atribut dari complaint, bukan teksnya.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services import notification as notif_mod  # noqa: E402
from app.services.notification import NotifikasiTiket, bangun_notifikasi, kirim  # noqa: E402

TEKS_RAHASIA = "AC di kelas D-202 mati, NIM saya 41521010045, nama Budi Santoso"


def _complaint():
    return SimpleNamespace(
        ticket_code="ABCD1234",
        target_biro="BSP",
        priority="Sedang",
        sla_due_at=datetime(2026, 12, 7, 5, 0, tzinfo=timezone.utc),
        text_masked=TEKS_RAHASIA,
        text_raw=TEKS_RAHASIA,
    )


def test_notifikasi_tidak_memuat_teks_keluhan():
    notif = bangun_notifikasi(_complaint(), kategori="FAS")
    isi = notif.isi()
    subjek = notif.subjek()
    for terlarang in ("D-202", "41521010045", "Budi Santoso", TEKS_RAHASIA):
        assert terlarang not in isi, f"Teks keluhan bocor ke isi notifikasi: {terlarang}"
        assert terlarang not in subjek
    assert "ABCD1234" in isi
    assert "BSP" in isi
    assert "FAS" in subjek


def test_isi_menjelaskan_kebijakan_privasi():
    isi = bangun_notifikasi(_complaint(), kategori="FAS").isi()
    assert "TIDAK disertakan" in isi or "privasi" in isi.lower()


def test_default_mati_tidak_mengirim():
    with patch.object(notif_mod.settings, "NOTIFICATION_ENABLED", False):
        hasil = kirim(NotifikasiTiket("X1", "BSP", "FAS", "Sedang"))
    assert hasil["terkirim"] is False
    assert "dimatikan" in hasil["alasan"]


def test_kanal_log_mengirim(caplog):
    with patch.object(notif_mod.settings, "NOTIFICATION_ENABLED", True):
        with patch.object(notif_mod.settings, "NOTIFICATION_CHANNEL", "log"):
            with caplog.at_level("INFO", logger="karma.notification"):
                hasil = kirim(NotifikasiTiket("Y1", "BSP", "FAS", "Tinggi"))
    assert hasil["terkirim"] is True and hasil["kanal"] == "log"
    gabungan = " ".join(r.getMessage() for r in caplog.records)
    assert "Y1" in gabungan
    assert "Budi Santoso" not in gabungan


def test_kanal_tidak_dikenal_tidak_melempar():
    with patch.object(notif_mod.settings, "NOTIFICATION_ENABLED", True):
        with patch.object(notif_mod.settings, "NOTIFICATION_CHANNEL", "telegram"):
            hasil = kirim(NotifikasiTiket("Z1", "BSP", "FAS", "Sedang"))
    assert hasil["terkirim"] is False
    assert "tidak dikenal" in hasil["alasan"]


def test_smtp_tanpa_host_tidak_melempar():
    with patch.object(notif_mod.settings, "NOTIFICATION_ENABLED", True):
        with patch.object(notif_mod.settings, "NOTIFICATION_CHANNEL", "smtp"):
            with patch.object(notif_mod.settings, "SMTP_HOST", None):
                hasil = kirim(NotifikasiTiket("S1", "BSP", "FAS", "Sedang", penerima="a@b.c"))
    assert hasil["terkirim"] is False
    assert "SMTP_HOST" in hasil["alasan"]


def test_smtp_tanpa_penerima_dilewati():
    with patch.object(notif_mod.settings, "NOTIFICATION_ENABLED", True):
        with patch.object(notif_mod.settings, "NOTIFICATION_CHANNEL", "smtp"):
            hasil = kirim(NotifikasiTiket("S2", "BSP", "FAS", "Sedang", penerima=None))
    assert hasil["terkirim"] is False
    assert "penerima" in hasil["alasan"]


def test_model_outbox_ada_di_db():
    from app.db.models import NotificationOutbox

    kolom = set(NotificationOutbox.__table__.columns.keys())
    assert {"ticket_code", "payload", "status", "percobaan", "sent_at"} <= kolom
    # payload tidak boleh menyimpan teks mentah sebagai kolom tersendiri
    assert "text_raw" not in kolom and "text_masked" not in kolom


def test_worker_tidak_mengirim_saat_mati():
    from app.services.notification_worker import main

    with patch.object(notif_mod.settings, "NOTIFICATION_ENABLED", False):
        kode = main(["--dry-run", "--limit", "1"])
    assert kode == 0