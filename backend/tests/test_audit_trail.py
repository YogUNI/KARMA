"""Tes E-21: audit log dan akuntabilitas perubahan tiket.

Aturan yang dikunci:
1. Mengubah status/prioritas/sensitivitas WAJIB memberi alasan (>= 5 karakter).
2. Setiap perubahan tercatat di `overrides` dengan alasan yang sama.
3. Menurunkan `sensitive` (true -> false) hanya boleh super_admin.
4. Menaikkan `sensitive` (false -> true) boleh siapa pun yang berwenang, tetap beraudit.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.api.deps import get_current_admin  # noqa: E402
from app.db.models import Analysis, Complaint, Issue  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import app  # noqa: E402

API = "/api/admin/complaints"


def _admin(biro="BSP", role="petugas_biro"):
    from types import SimpleNamespace

    return SimpleNamespace(id=1, email=f"{biro.lower()}@karma.ac.id", role=role, biro=biro)


def _complaint(sensitive: bool = False, priority: str = "Sedang", status: str = "baru", biro: str = "BSP"):
    kategori = "KSJ" if biro == "PPKS" else "FAS"
    analysis = Analysis(
        provider="mock",
        model_name="mock",
        prompt_version="v2",
        result_json={"target_biro": biro},
        issues=[
            Issue(category=kategori, target_biro=biro, detail="AC mati", evidence_span="AC mati", evidence_ok=True)
        ],
    )
    c = Complaint(
        ticket_code="ABCD1234",
        text_masked="AC di kelas mati",
        status=status,
        priority=priority,
        sensitive=sensitive,
        needs_human_review=sensitive,
        is_anonymous=True,
        created_at=datetime.now(timezone.utc),
        analyses=[analysis],
    )
    c.id = 1
    analysis.id = 1
    analysis.issues[0].id = 1
    return c


@pytest.fixture
def client_and_db():
    complaint = _complaint()
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = complaint

    app.dependency_overrides[get_db] = lambda: (yield db)
    app.dependency_overrides[get_current_admin] = lambda: _admin()
    try:
        yield complaint, db
    finally:
        app.dependency_overrides.clear()


def _added(db, cls):
    return [call.args[0] for call in db.add.call_args_list if isinstance(call.args[0], cls)]


def test_ubah_status_tanpa_alasan_ditolak(client_and_db):
    _, db = client_and_db
    with TestClient(app) as c:
        r = c.patch(f"{API}/1", json={"status": "diproses"})
    assert r.status_code == 422, r.text[:200]
    assert "alasan" in r.json()["detail"].lower()
    assert not _added(db, __import__("app.db.models", fromlist=["AuditLog"]).AuditLog)


def test_ubah_prioritas_dengan_alasan_tercatat(client_and_db):
    complaint, db = client_and_db
    with TestClient(app) as c:
        r = c.patch(f"{API}/1", json={"priority": "Tinggi", "reason": "dosen mengabarkan kelas darurat"})
    assert r.status_code == 200, r.text[:300]
    from app.db.models import Override

    overrides = _added(db, Override)
    assert overrides, "Perubahan prioritas harus tercatat di overrides"
    assert overrides[0].field == "priority"
    assert overrides[0].old_value == "Sedang"
    assert overrides[0].new_value == "Tinggi"
    assert overrides[0].reason == "dosen mengabarkan kelas darurat"
    assert complaint.sla_due_at is not None, "Tenggat SLA harus dihitung ulang"


def test_ubah_status_dengan_alasan_menulis_audit_log(client_and_db):
    _, db = client_and_db
    with TestClient(app) as c:
        r = c.patch(f"{API}/1", json={"status": "diproses", "reason": "sudah diteruskan ke teknisi"})
    assert r.status_code == 200, r.text[:300]
    from app.db.models import AuditLog

    logs = [log for log in _added(db, AuditLog) if log.action == "UPDATE_STATUS"]
    assert logs, "Perubahan status harus masuk audit log"
    assert logs[0].payload["reason"] == "sudah diteruskan ke teknisi"


def test_menurunkan_sensitive_ditolak_untuk_petugas():
    # Petugas PPKS boleh MEMBUKA tiket sensitif, tetapi tetap tidak boleh
    # menurunkan tanda sensitifnya (hanya super_admin).
    complaint = _complaint(sensitive=True, biro="PPKS")
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = complaint
    app.dependency_overrides[get_db] = lambda: (yield db)
    app.dependency_overrides[get_current_admin] = lambda: _admin(biro="PPKS", role="petugas_biro")
    try:
        with TestClient(app) as c:
            r = c.patch(f"{API}/1", json={"sensitive": False, "reason": "hasil verifikasi ulang petugas"})
        assert r.status_code == 403, r.text[:200]
        assert "super_admin" in r.json()["detail"]
    finally:
        app.dependency_overrides.clear()


def test_super_admin_boleh_menurunkan_sensitive_dengan_alasan():
    complaint = _complaint(sensitive=True)
    db = MagicMock()
    db.execute.return_value.scalar_one_or_none.return_value = complaint
    app.dependency_overrides[get_db] = lambda: (yield db)
    app.dependency_overrides[get_current_admin] = lambda: _admin(role="super_admin", biro="ALL")
    try:
        with TestClient(app) as c:
            r = c.patch(f"{API}/1", json={"sensitive": False, "reason": "klarifikasi: bukan kasus KSJ"})
        assert r.status_code == 200, r.text[:300]
        from app.db.models import AuditLog, Override

        assert any(o.field == "sensitive" for o in _added(db, Override))
        assert any(log.action == "UPDATE_SENSITIVE" for log in _added(db, AuditLog))
    finally:
        app.dependency_overrides.clear()


def test_menaikkan_sensitive_boleh_petugas_berwenang(client_and_db):
    _, db = client_and_db
    with TestClient(app) as c:
        r = c.patch(f"{API}/1", json={"sensitive": True, "reason": "laporan menyebut ancaman fisik"})
    assert r.status_code == 200, r.text[:300]
    from app.db.models import AuditLog

    assert any(log.action == "UPDATE_SENSITIVE" for log in _added(db, AuditLog))


def test_tanpa_perubahan_tidak_perlu_alasan(client_and_db):
    with TestClient(app) as c:
        r = c.patch(f"{API}/1", json={"status": "baru"})
    assert r.status_code == 200, r.text[:200]


def test_alasan_terlalu_pendek_ditolak(client_and_db):
    with TestClient(app) as c:
        r = c.patch(f"{API}/1", json={"priority": "Tinggi", "reason": "ok"})
    assert r.status_code == 422