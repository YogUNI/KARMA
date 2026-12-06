"""Worker outbox notifikasi (E-20).

Mengirim notifikasi yang tertunda di tabel `notification_outbox`, dengan retry
terbatas, tanpa pernah menyentuh teks keluhan.

Pemakaian:
    python -m app.services.notification_worker --limit 50
    python -m app.services.notification_worker --dry-run
"""
from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timezone

from sqlalchemy import select

from app.core.config import settings
from app.db.models import NotificationOutbox
from app.db.session import SessionLocal
from app.services.notification import NotifikasiTiket, kanal, kirim

logger = logging.getLogger("karma.notification.worker")
MAX_PERCOBAAN = 3


def proses(limit: int = 50, dry_run: bool = False) -> dict:
    """Kirim notifikasi `pending`. Mengembalikan ringkasan hasil."""
    ringkas = {"diproses": 0, "terkirim": 0, "gagal": 0, "dilewati": 0}

    db = SessionLocal()
    try:
        baris = (
            db.execute(
                select(NotificationOutbox)
                .where(NotificationOutbox.status == "pending")
                .order_by(NotificationOutbox.created_at)
                .limit(limit)
            )
            .scalars()
            .all()
        )
        for b in baris:
            ringkas["diproses"] += 1
            if b.percobaan >= MAX_PERCOBAAN:
                ringkas["dilewati"] += 1
                continue

            payload = b.payload or {}
            notif = NotifikasiTiket(
                ticket_code=b.ticket_code,
                biro=payload.get("biro", "-"),
                kategori=payload.get("kategori", "-"),
                prioritas=payload.get("prioritas", "-"),
                sla_due_at=None,
                penerima=b.penerima,
            )

            if dry_run:
                ringkas["dilewati"] += 1
                continue

            hasil = kirim(notif)
            b.percobaan = (b.percobaan or 0) + 1
            if hasil.get("terkirim"):
                b.status = "sent"
                b.sent_at = datetime.now(timezone.utc)
                ringkas["terkirim"] += 1
            else:
                b.error = str(hasil.get("alasan", ""))[:500]
                if b.percobaan >= MAX_PERCOBAAN:
                    b.status = "failed"
                ringkas["gagal"] += 1

        if not dry_run:
            db.commit()
    finally:
        db.close()
    return ringkas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Worker outbox notifikasi KARMA (E-20)")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    if not getattr(settings, "NOTIFICATION_ENABLED", False):
        print("NOTIFICATION_ENABLED=false — tidak ada yang dikirim. Set true bila ingin aktif.")
        return 0
    print(f"Kanal: {kanal()}")
    hasil = proses(limit=args.limit, dry_run=args.dry_run)
    print(
        f"diproses={hasil['diproses']} terkirim={hasil['terkirim']} "
        f"gagal={hasil['gagal']} dilewati={hasil['dilewati']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
