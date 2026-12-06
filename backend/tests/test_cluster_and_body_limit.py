"""Tes E-30: isolasi klaster, batas body chunked, dan kebocoran log.

Temuan audit 2026-11-30:
1. `/admin/clusters` mengembalikan `ticket_code` + `summary` lintas biro.
2. Batas 1 MB bisa dilewati `Transfer-Encoding: chunked` (tanpa Content-Length).
3. `db/session.py` memakai `echo=True` di development -> parameter query (teks
   keluhan) tercetak ke log.
4. `chat.py` mencatat isi komentar bebas mahasiswa ke log.
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


# ---------------------------------------------------------------- 1. Klaster
def _admin(biro="BSP", role="petugas_biro", admin_id=1):
    from types import SimpleNamespace

    return SimpleNamespace(id=admin_id, email=f"{biro.lower()}@karma.ac.id", role=role, biro=biro)


def _issue(target_biro):
    from app.db.models import Issue
    from app.services.access_control import BIRO_TO_CATEGORY

    kategori = (BIRO_TO_CATEGORY.get(target_biro) or [target_biro])[0]
    i = Issue(
        category=kategori,
        target_biro=target_biro,
        detail="d",
        evidence_span="e",
        evidence_ok=True,
    )
    return i


# Counter id agar mock Complaint dianggap sudah punya PK.
_NEXT_ID = [1000]


def _complaint(ticket, biro, sensitive=False, summary="ringkasan rahasia"):
    from datetime import datetime, timezone

    from app.db.models import Analysis, Complaint

    a = Analysis(
        provider="mock",
        model_name="mock",
        prompt_version="v2",
        summary=summary,
        result_json={"target_biro": biro},
        issues=[_issue(biro)],
    )
    c = Complaint(
        ticket_code=ticket,
        text_masked=f"teks {ticket}",
        status="baru",
        sensitive=sensitive,
        needs_human_review=sensitive,
        is_anonymous=True,
        created_at=datetime.now(timezone.utc),
        analyses=[a],
    )
    c.id = _NEXT_ID[0]
    _NEXT_ID[0] += 1
    return c


def _cluster(cid, members_with_similarity):
    from app.db.models import Cluster, ClusterMember

    cl = Cluster(id=cid, label=f"Klaster {cid}", category="GEN")
    cl.members = [
        ClusterMember(cluster_id=cid, complaint_id=c.id, similarity=s, complaint=c)
        for c, s in members_with_similarity
    ]
    return cl


def _client_klaster(admin, clusters):
    from app.api.deps import get_current_admin
    from app.db.session import get_db
    from app.main import app

    db = MagicMock()
    db.execute.return_value.scalars.return_value.all.return_value = clusters

    app.dependency_overrides[get_db] = lambda: (yield db)
    app.dependency_overrides[get_current_admin] = lambda: admin
    return app


def _ambil_klaster(admin, clusters):
    app = _client_klaster(admin, clusters)
    try:
        with TestClient(app) as c:
            r = c.get("/api/admin/clusters")
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_klaster_tidak_membocorkan_tiket_biro_lain():
    c_bsp = _complaint("BSP00001", "BSP")
    c_bak = _complaint("BAK00001", "BAK")
    klaster = [_cluster(1, [(c_bsp, 0.9), (c_bak, 0.8)])]

    data = _ambil_klaster(_admin(biro="BSP"), klaster)
    kode = [m["ticket_code"] for cl in data for m in cl["members"]]
    assert "BSP00001" in kode
    assert "BAK00001" not in kode, "Tiket biro lain tidak boleh tampil di klaster BSP"


def test_klaster_super_admin_melihat_semua():
    c_bsp = _complaint("BSP00002", "BSP")
    c_bak = _complaint("BAK00002", "BAK")
    klaster = [_cluster(2, [(c_bsp, 0.9), (c_bak, 0.8)])]

    data = _ambil_klaster(_admin(biro="ALL", role="super_admin"), klaster)
    kode = [m["ticket_code"] for cl in data for m in cl["members"]]
    assert {"BSP00002", "BAK00002"} <= set(kode)


def test_klaster_tidak_menampilkan_tiket_ksj_di_unit_lain():
    """Tiket KSJ (PPKS) tidak boleh muncul sama sekali di klaster unit lain."""
    c_ksj = _complaint("KSJ00001", "PPKS", sensitive=True, summary="laporan korban")
    c_bsp = _complaint("BSP00003", "BSP")
    klaster = [_cluster(5, [(c_ksj, 0.95), (c_bsp, 0.8)])]

    data = _ambil_klaster(_admin(biro="BSP"), klaster)
    kode = [m["ticket_code"] for cl in data for m in cl["members"]]
    assert "BSP00003" in kode
    assert "KSJ00001" not in kode


def test_klaster_menyembunyikan_ringkasan_sensitif_untuk_non_ppks():
    """Tiket sensitif yang MASIH dalam wewenang aktor tetap disamarkan isinya."""
    c = _complaint("SEN00001", "BSP", sensitive=True, summary="korban pelecehan di gedung X")
    klaster = [_cluster(3, [(c, 0.9)])]

    data = _ambil_klaster(_admin(biro="BSP"), klaster)
    assert data, "Tiket sensitif dalam wewenang tetap tampil (sebagai penanda)"
    anggota = data[0]["members"][0]
    assert anggota["sensitive"] is True
    assert "pelecehan" not in anggota["summary"].lower(), "Ringkasan sensitif tidak boleh bocor"
    assert anggota["ticket_code"] == "••••••••", "Kode tiket sensitif harus disamarkan"


def test_klaster_ppks_melihat_ringkasan_sensitif():
    c = _complaint("SEN00002", "PPKS", sensitive=True, summary="laporan prosedural alur PPKS")
    klaster = [_cluster(4, [(c, 0.9)])]

    data = _ambil_klaster(_admin(biro="PPKS"), klaster)
    anggota = data[0]["members"][0]
    assert anggota["summary"] == "laporan prosedural alur PPKS"
    assert anggota["ticket_code"] == "SEN00002"


# ---------------------------------------------------------------- 2. Body limit
def test_body_limit_tetap_menolak_content_length_besar():
    from app.main import app

    with TestClient(app) as c:
        r = c.post(
            "/api/chat/feedback",
            content=b"x" * 10,
            headers={"Content-Length": str(2 * 1024 * 1024), "Content-Type": "application/json"},
        )
    assert r.status_code == 413
    assert r.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


def test_body_limit_menolak_chunked_tanpa_content_length():
    """Dulu bisa dilewati: tanpa Content-Length, batas tidak pernah diperiksa."""
    from app.main import app

    potongan = [b"x" * (256 * 1024)] * 6  # total 1,5 MB > 1 MB, tanpa header panjang

    def generator():
        yield from potongan

    with TestClient(app) as c:
        r = c.post(
            "/api/chat/feedback",
            content=generator(),
            headers={"Transfer-Encoding": "chunked", "Content-Type": "application/json"},
        )
    assert r.status_code == 413, f"Chunked >1MB harus 413, dapat {r.status_code}"
    assert r.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


def test_body_limit_meloloskan_body_kecil():
    from app.main import app

    with TestClient(app) as c:
        r = c.post("/api/chat/feedback", json={"session_id": "s1", "message_index": 1, "rating": 1})
    assert r.status_code != 413


# ---------------------------------------------------------------- 3. DB_ECHO
def test_db_echo_default_mati():
    from app.core.config import Settings

    s = Settings(_env_file=None, JWT_SECRET="x" * 40, CONTACT_ENCRYPTION_KEY=None)
    assert s.DB_ECHO is False, "echo SQL harus opt-in, bukan otomatis di development"


def test_session_memakai_db_echo_bukan_environment():
    teks = (ROOT / "backend" / "app" / "db" / "session.py").read_text(encoding="utf-8")
    assert 'ENVIRONMENT == "development"' not in teks, (
        "echo tidak boleh bergantung pada ENVIRONMENT (mencetak teks keluhan ke log)"
    )
    assert "DB_ECHO" in teks


# ---------------------------------------------------------------- 4. Log chat
def test_log_feedback_tidak_memuat_isi_komentar(caplog):
    from app.api import chat as chat_module
    from app.main import app

    rahasia = "NIM 41521010045 nama Budi Santoso"
    with caplog.at_level("INFO", logger=chat_module.logger.name):
        with TestClient(app) as c:
            r = c.post(
                "/api/chat/feedback",
                json={"session_id": "s-uji", "message_index": 2, "rating": -1, "comment": rahasia},
            )
    assert r.status_code == 200
    gabungan = " ".join(rec.getMessage() for rec in caplog.records)
    assert "Budi Santoso" not in gabungan, "Isi komentar tidak boleh masuk log"
    assert "41521010045" not in gabungan
    assert "comment_present=True" in gabungan, "Metadata tetap dicatat untuk telemetri"
