"""Tes E-22: ekspor CSV & aksi massal (alat kerja biro).

Mengunci:
1. CSV hanya memuat `text_masked` — TIDAK PERNAH `text_raw`/kontak.
2. Formula injection (=, +, -, @) diberi prefiks agar Excel tidak mengeksekusi.
3. Ekspor menghormati wewenang biro (tak ada tiket unit lain).
4. Aksi massal: alasan wajib, maksimal 100 tiket, menulis audit per tiket,
   dan MELEWATI tiket sensitif di luar wewenang PPKS.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.db.models import Analysis, Complaint, Issue  # noqa: E402
from app.services.admin_tools import (  # noqa: E402
    KOLOM_EKSPOR,
    _aman_csv,
    aksi_massal,
    buat_csv,
    tiket_ke_baris,
)


def _complaint(tid, ticket, biro="BSP", sensitive=False, text="AC mati di kelas"):
    a = Analysis(
        provider="mock",
        model_name="mock",
        prompt_version="v2",
        summary=f"Ringkasan {ticket}",
        result_json={"target_biro": biro},
        issues=[Issue(category="FAS" if biro == "BSP" else "KSJ", target_biro=biro,
                      detail="d", evidence_span="e", evidence_ok=True)],
    )
    c = Complaint(
        ticket_code=ticket,
        text_masked=text,
        status="baru",
        priority="Sedang",
        sensitive=sensitive,
        needs_human_review=sensitive,
        is_anonymous=True,
        created_at=datetime.now(timezone.utc),
        analyses=[a],
    )
    c.id = tid
    a.id = tid
    return c


def _admin(biro="BSP", role="petugas_biro", admin_id=7):
    from types import SimpleNamespace

    return SimpleNamespace(id=admin_id, email=f"{biro.lower()}@karma.ac.id", role=role, biro=biro)


# ------------------------------------------------------------------ CSV
def test_csv_hanya_teks_tersamar():
    c = _complaint(1, "T1", text="AC mati, NIM 41521010045")
    c.contact_encrypted = "gAAAA-token-terenkripsi"
    isi = buat_csv([c])
    header = isi.splitlines()[0].lstrip("\ufeff")

    assert "text_masked" in header
    assert "text_raw" not in header, "CSV tidak boleh memuat teks mentah"
    assert "contact" not in header, "Kontak pengadu tidak boleh diekspor"
    assert "ada_kontak" in header
    assert "gAAAA-token-terenkripsi" not in isi, "Nilai kontak terenkripsi tidak boleh ikut"


def test_kolom_ekspor_tetap():
    c = _complaint(2, "T2")
    baris = tiket_ke_baris(c)
    assert set(baris) == set(KOLOM_EKSPOR)


def test_formula_injection_dinetralkan():
    for bahaya in ("=SUM(A1:A9)", "+1+1", "-2", "@cmd"):
        hasil = _aman_csv(bahaya)
        assert hasil.startswith("'"), f"{bahaya} tidak dinetralkan"


def test_csv_menetralkan_formula_dari_teks():
    c = _complaint(3, "T3", text="=HYPERLINK(\"http://jahat\",\"klik\")")
    isi = buat_csv([c])
    assert "\n'=HYPERLINK" in isi or "'=HYPERLINK" in isi


def test_csv_utf8_bom_untuk_excel():
    isi = buat_csv([_complaint(4, "T4")])
    assert isi.startswith("\ufeff"), "BOM diperlukan agar Excel membaca UTF-8 dengan benar"


# ------------------------------------------------------ aksi massal
def test_aksi_massal_alasan_wajib():
    db = MagicMock()
    hasil = aksi_massal(db, _admin(), ids=[1, 2], status="diproses", reason="ok")
    assert hasil["diubah"] == 0
    assert "alasan" in hasil["alasan"]


def test_aksi_massal_maksimal_100():
    db = MagicMock()
    hasil = aksi_massal(db, _admin(), ids=list(range(1, 102)), status="diproses", reason="bersih-bersih")
    assert hasil["diubah"] == 0
    assert "100" in hasil["alasan"]


def test_aksi_massal_menulis_audit_per_tiket():
    c1, c2 = _complaint(11, "T11"), _complaint(12, "T12")
    db = MagicMock()
    db.execute.return_value.scalars.return_value.all.return_value = [c1, c2]

    hasil = aksi_massal(db, _admin(), ids=[11, 12], status="diproses", reason="antrean diteruskan")

    assert hasil["diubah"] == 2
    from app.db.models import AuditLog, Override

    ditambah = [call.args[0] for call in db.add.call_args_list]
    audit = [o for o in ditambah if isinstance(o, AuditLog)]
    override = [o for o in ditambah if isinstance(o, Override)]
    assert len(audit) == 2, "Setiap tiket harus punya audit log"
    assert len(override) == 2, "Setiap perubahan harus tercatat di overrides"
    assert all("antrean diteruskan" in (o.reason or "") for o in override)
    assert c1.status == c2.status == "diproses"


def test_aksi_massal_melewati_tiket_sensitif_di_luar_ppks():
    aman = _complaint(21, "T21", biro="BSP")
    sensitif = _complaint(22, "T22", biro="BSP", sensitive=True)
    db = MagicMock()
    db.execute.return_value.scalars.return_value.all.return_value = [aman, sensitif]

    hasil = aksi_massal(db, _admin(biro="BSP"), ids=[21, 22], status="diproses", reason="coba massal")

    assert hasil["diubah"] == 1
    assert hasil["dilewati"] >= 1
    assert sensitif.status == "baru", "Tiket sensitif tidak boleh diubah unit lain"


def test_aksi_massal_prioritas_menghitung_ulang_sla():
    c = _complaint(31, "T31")
    db = MagicMock()
    db.execute.return_value.scalars.return_value.all.return_value = [c]
    aksi_massal(db, _admin(), ids=[31], priority="Tinggi", reason="dosen melapor darurat")
    assert c.priority == "Tinggi"
    assert c.sla_due_at is not None


def test_aksi_massal_tanpa_perubahan_dilewati():
    c = _complaint(41, "T41")  # status sudah "baru"
    db = MagicMock()
    db.execute.return_value.scalars.return_value.all.return_value = [c]
    hasil = aksi_massal(db, _admin(), ids=[41], status="baru", reason="tidak berubah")
    assert hasil["diubah"] == 0
    assert hasil["dilewati"] >= 1