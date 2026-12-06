"""Notifikasi tiket masuk (E-20) — outbox table, tanpa memblokir request.

Prinsip:
1. **Tidak ada isi keluhan di notifikasi.** Hanya kode tiket, kategori, prioritas,
   dan tenggat. Teks keluhan penuh dilarang keluar (AGENTS.md aturan 4).
2. **Non-blocking.** Notifikasi ditulis ke tabel outbox di transaksi yang sama,
   lalu worker terpisah mengirimnya. Request pengiriman keluhan tidak menunggu SMTP.
3. **Rate-limited + dedup.** Satu tiket hanya menghasilkan satu notifikasi per
   penerima; digest harian disusun terpisah.
4. **Bisa dimatikan.** `NOTIFICATION_ENABLED=false` (default) → tidak ada outbox
   yang ditulis, sehingga tes & demo tidak mengirim apa pun.

Transport yang didukung (dipilih lewat env, semuanya opsional):
    NOTIFICATION_CHANNEL = none (default) | log | smtp
    SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM, SMTP_STARTTLS
"""
from __future__ import annotations

import logging
import smtplib
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import EmailMessage
from typing import Optional

from app.core.config import settings

logger = logging.getLogger("karma.notification")


@dataclass
class NotifikasiTiket:
    """Payload notifikasi — SENGAJA tanpa teks keluhan."""

    ticket_code: str
    biro: str
    kategori: str
    prioritas: str
    sla_due_at: Optional[datetime] = None
    penerima: Optional[str] = None  # email petugas (opsional)

    def subjek(self) -> str:
        return f"[KARMA] Tiket baru {self.ticket_code} — {self.biro} / {self.kategori}"

    def isi(self) -> str:
        tenggat = (
            self.sla_due_at.astimezone(timezone.utc).strftime("%d %b %Y %H:%M UTC")
            if isinstance(self.sla_due_at, datetime)
            else "belum ditetapkan"
        )
        return (
            f"Tiket {self.ticket_code}\n"
            f"Unit      : {self.biro}\n"
            f"Kategori  : {self.kategori}\n"
            f"Prioritas : {self.prioritas}\n"
            f"Tenggat   : {tenggat}\n\n"
            "Isi keluhan TIDAK disertakan dalam notifikasi ini (kebijakan privasi).\n"
            "Buka dasbor KARMA untuk membaca detail setelah login.\n"
        )


def notifikasi_aktif() -> bool:
    return bool(getattr(settings, "NOTIFICATION_ENABLED", False))


def kanal() -> str:
    return (getattr(settings, "NOTIFICATION_CHANNEL", "none") or "none").strip().lower()


def kirim(notif: NotifikasiTiket) -> dict:
    """Kirim satu notifikasi lewat kanal aktif. Tidak pernah melempar ke pemanggil.

    Mengembalikan dict status agar bisa dicatat oleh worker outbox.
    """
    if not notifikasi_aktif():
        return {"terkirim": False, "alasan": "notifikasi dimatikan (NOTIFICATION_ENABLED=false)"}

    kanal_aktif = kanal()
    if kanal_aktif == "none":
        return {"terkirim": False, "alasan": "kanal none"}

    if kanal_aktif == "log":
        logger.info("NOTIFIKASI (log): %s\n%s", notif.subjek(), notif.isi())
        return {"terkirim": True, "kanal": "log"}

    if kanal_aktif == "smtp":
        if not notif.penerima:
            return {"terkirim": False, "alasan": "penerima kosong"}
        host = getattr(settings, "SMTP_HOST", None)
        if not host:
            return {"terkirim": False, "alasan": "SMTP_HOST belum dikonfigurasi"}
        try:
            msg = EmailMessage()
            msg["Subject"] = notif.subjek()
            msg["From"] = getattr(settings, "SMTP_FROM", "karma@localhost")
            msg["To"] = notif.penerima
            msg.set_content(notif.isi())
            port = int(getattr(settings, "SMTP_PORT", 25) or 25)
            with smtplib.SMTP(host, port, timeout=10) as smtp:
                if getattr(settings, "SMTP_STARTTLS", False):
                    smtp.starttls()
                user = getattr(settings, "SMTP_USER", None)
                if user:
                    smtp.login(user, getattr(settings, "SMTP_PASSWORD", "") or "")
                smtp.send_message(msg)
            return {"terkirim": True, "kanal": "smtp"}
        except (smtplib.SMTPException, OSError) as err:
            logger.warning("Gagal mengirim notifikasi SMTP: %s", err)
            return {"terkirim": False, "alasan": str(err)[:200]}

    return {"terkirim": False, "alasan": f"kanal tidak dikenal: {kanal_aktif}"}


def bangun_notifikasi(complaint, kategori: str = "-") -> NotifikasiTiket:
    """Susun notifikasi dari objek Complaint tanpa menyentuh teks keluhan."""
    return NotifikasiTiket(
        ticket_code=getattr(complaint, "ticket_code", "-"),
        biro=getattr(complaint, "target_biro", None) or "-",
        kategori=kategori,
        prioritas=getattr(complaint, "priority", None) or "Sedang",
        sla_due_at=getattr(complaint, "sla_due_at", None),
    )
