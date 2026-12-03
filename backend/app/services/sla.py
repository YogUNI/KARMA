"""Tenggat SLA tiket (E-19).

Satu sumber aturan tenggat: dipakai saat tiket dibuat, saat prioritas diubah,
dan saat UI menghitung sisa waktu. Menyimpan `sla_due_at` di database penting
agar tenggat tidak berubah hanya karena jam mesin penampil berbeda.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional

# Hari kerja kalender (bukan jam kerja) — cukup untuk demo kampus dan mudah diuji.
SLA_DAYS = {
    "Tinggi": 1,
    "Sedang": 3,
    "Rendah": 7,
}

DEFAULT_PRIORITY = "Sedang"


def compute_sla_due(created_at: Optional[datetime], priority: Optional[str]) -> datetime:
    """Tenggat = waktu masuk + durasi sesuai prioritas.

    Bila prioritas tidak dikenal/kosong, dipakai `Sedang` (perilaku konservatif).
    `created_at` tanpa zona waktu dianggap UTC.
    """
    base = created_at or datetime.now(timezone.utc)
    if base.tzinfo is None:
        base = base.replace(tzinfo=timezone.utc)
    days = SLA_DAYS.get(str(priority or "").strip().title(), SLA_DAYS[DEFAULT_PRIORITY])
    return base + timedelta(days=days)


def is_overdue(due_at: Optional[datetime], now: Optional[datetime] = None) -> bool:
    """True bila tenggat sudah lewat. `None` berarti tidak ada tenggat."""
    if due_at is None:
        return False
    current = now or datetime.now(timezone.utc)
    if due_at.tzinfo is None:
        due_at = due_at.replace(tzinfo=timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    return current > due_at


def sla_status(due_at: Optional[datetime], now: Optional[datetime] = None) -> str:
    """Ringkasan status tenggat untuk UI: `tanpa_tenggat|aman|mendesak|terlambat`."""
    if due_at is None:
        return "tanpa_tenggat"
    current = now or datetime.now(timezone.utc)
    if due_at.tzinfo is None:
        due_at = due_at.replace(tzinfo=timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    if current > due_at:
        return "terlambat"
    if due_at - current <= timedelta(hours=6):
        return "mendesak"
    return "aman"
