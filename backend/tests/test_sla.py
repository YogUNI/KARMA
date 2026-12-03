"""Tes E-19: tenggat SLA tiket.

Aturan: Tinggi 1 hari, Sedang 3 hari, Rendah 7 hari, dihitung dari waktu masuk
tiket (bukan dari waktu admin mengubah prioritas), supaya SLA mengukur umur tiket.
"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.sla import SLA_DAYS, compute_sla_due, is_overdue, sla_status  # noqa: E402


def test_durasi_sesuai_prioritas():
    created = datetime(2026, 12, 1, 8, 0, tzinfo=timezone.utc)
    assert compute_sla_due(created, "Tinggi") == created + timedelta(days=1)
    assert compute_sla_due(created, "Sedang") == created + timedelta(days=3)
    assert compute_sla_due(created, "Rendah") == created + timedelta(days=7)


def test_prioritas_kosong_atau_aneh_memakai_sedang():
    created = datetime(2026, 12, 1, tzinfo=timezone.utc)
    assert compute_sla_due(created, None) == created + timedelta(days=SLA_DAYS["Sedang"])
    assert compute_sla_due(created, "Prioritas Entah") == created + timedelta(days=SLA_DAYS["Sedang"])


def test_huruf_besar_kecil_dinormalkan():
    created = datetime(2026, 12, 1, tzinfo=timezone.utc)
    assert compute_sla_due(created, "tinggi") == compute_sla_due(created, "Tinggi")


def test_created_at_tanpa_zona_dianggap_utc():
    naive = datetime(2026, 12, 1, 8, 0)
    due = compute_sla_due(naive, "Tinggi")
    assert due.tzinfo is not None
    assert due == naive.replace(tzinfo=timezone.utc) + timedelta(days=1)


def test_is_overdue():
    now = datetime(2026, 12, 5, tzinfo=timezone.utc)
    assert is_overdue(now - timedelta(hours=1), now) is True
    assert is_overdue(now + timedelta(hours=1), now) is False
    assert is_overdue(None, now) is False


def test_sla_status_empat_kondisi():
    now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
    assert sla_status(None, now) == "tanpa_tenggat"
    assert sla_status(now - timedelta(minutes=1), now) == "terlambat"
    assert sla_status(now + timedelta(hours=3), now) == "mendesak"
    assert sla_status(now + timedelta(days=2), now) == "aman"


def test_tiket_baru_selalu_aman():
    """Tiket yang baru masuk tidak boleh langsung berstatus terlambat."""
    due = compute_sla_due(datetime.now(timezone.utc), "Tinggi")
    assert sla_status(due) in ("aman", "mendesak")


@pytest.mark.parametrize("priority,hari", [("Tinggi", 1), ("Sedang", 3), ("Rendah", 7)])
def test_konsisten_dengan_konstanta(priority, hari):
    created = datetime(2026, 12, 1, tzinfo=timezone.utc)
    assert (compute_sla_due(created, priority) - created).days == hari