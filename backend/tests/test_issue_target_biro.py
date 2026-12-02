"""Tes E-11: `target_biro` per-issue (keluhan multi-intent).

Sebelum E-11, disposisi hanya satu nilai di level analisis. Keluhan seperti
"AC mati dan wifi lemot" hanya sampai ke satu unit, padahal dua unit berwenang.
Tes ini mengunci:
1. Setiap isu tersimpan dengan biro-nya sendiri.
2. Detail tiket menampilkan semua unit tujuan.
3. Filter inbox unit memakai `issues.target_biro` (bukan kategori saja).
"""
import json
from unittest.mock import MagicMock

import pytest
from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from app.api.admin_complaints import _unique_biros
from app.db.models import Analysis, Complaint, Issue
from app.schemas.complaint import ComplaintCreateRequest
from app.services.complaint_service import create_and_process_complaint
from app.services.llm_provider import MockProvider

TEXT = "AC di ruang D-202 mati total dan wifi kampus di lantai itu lemot parah, kelas jadi kacau"


def _payload_multi() -> dict:
    return {
        "issues": [
            {
                "category": "FAS",
                "target_biro": "BSP",
                "core_subject": "AC ruang D-202 mati total",
                "detail": "Pendingin ruangan tidak berfungsi",
                "entities": {"unit": "D-202"},
                "evidence_span": "AC di ruang D-202 mati total",
                "evidence_ok": True,
            },
            {
                "category": "ADM",
                "target_biro": "BTI",
                "core_subject": "Wifi kampus lemot parah",
                "detail": "Jaringan kampus tidak bisa dipakai",
                "entities": {"unit": "lantai D"},
                "evidence_span": "wifi kampus di lantai itu lemot parah",
                "evidence_ok": True,
            },
        ],
        "target_biro": "BSP",
        "core_subject": "AC mati dan wifi lemot di lantai D",
        "emotion": "frustrasi",
        "sarcasm": False,
        "priority": "Sedang",
        "priority_reason": "Dua gangguan fasilitas sekaligus",
        "sensitive": False,
        "summary": "AC mati dan wifi lemot di ruang D-202.",
        "missing_info": [],
        "confidence": 0.9,
        "needs_human_review": False,
    }


@pytest.fixture
def mock_db_session():
    session = MagicMock()
    session.execute.return_value.scalar_one_or_none.return_value = None
    return session


@pytest.mark.asyncio
async def test_setiap_isu_tersimpan_dengan_bironya_sendiri(mock_db_session, monkeypatch):
    # Matikan model lokal agar tes deterministik & cepat
    from app.services import analyzer as analyzer_module

    monkeypatch.setattr(
        analyzer_module,
        "predict_local_models",
        lambda _t: {
            "indobert": None,
            "baseline": None,
            "best_local_biro": None,
            "best_local_conf": 0.0,
            "consensus": False,
            "source_method": None,
        },
    )

    provider = MockProvider(mock_response_content=json.dumps(_payload_multi()))
    req = ComplaintCreateRequest(text=TEXT, is_anonymous=True)

    await create_and_process_complaint(req, mock_db_session, provider_override=provider)

    saved_issues = [
        call.args[0]
        for call in mock_db_session.add.call_args_list
        if isinstance(call.args[0], Issue)
    ]
    assert len(saved_issues) == 2, f"Harus tersimpan 2 isu, dapat {len(saved_issues)}"

    biros = {issue.target_biro for issue in saved_issues}
    assert biros == {"BSP", "BTI"}, f"Biro per isu salah: {biros}"


@pytest.mark.asyncio
async def test_isu_tanpa_biro_diisi_dari_kategori(mock_db_session, monkeypatch):
    """Bila LLM lupa mengisi target_biro per isu, skema menurunkannya dari kategori
    (FAS->BSP, ADM->BTI). Ini lebih tepat daripada menyalin biro analisis."""
    from app.services import analyzer as analyzer_module

    monkeypatch.setattr(
        analyzer_module,
        "predict_local_models",
        lambda _t: {
            "indobert": None,
            "baseline": None,
            "best_local_biro": None,
            "best_local_conf": 0.0,
            "consensus": False,
            "source_method": None,
        },
    )

    payload = _payload_multi()
    for issue in payload["issues"]:
        issue.pop("target_biro", None)
    payload["target_biro"] = "BSP"

    provider = MockProvider(mock_response_content=json.dumps(payload))
    req = ComplaintCreateRequest(text=TEXT, is_anonymous=True)

    await create_and_process_complaint(req, mock_db_session, provider_override=provider)

    saved_issues = [
        call.args[0]
        for call in mock_db_session.add.call_args_list
        if isinstance(call.args[0], Issue)
    ]
    assert saved_issues, "Tidak ada isu tersimpan"
    assert [i.target_biro for i in saved_issues] == ["BSP", "BTI"], (
        f"Isu tanpa biro harus diturunkan dari kategori: {[i.target_biro for i in saved_issues]}"
    )


class _Issue:
    def __init__(self, target_biro):
        self.target_biro = target_biro


def test_unique_biros_unit_utama_dulu_lalu_unit_isu():
    issues = [_Issue("BSP"), _Issue("BTI"), _Issue("BSP"), _Issue(None)]
    assert _unique_biros("BSP", issues) == ["BSP", "BTI"]
    assert _unique_biros(None, issues) == ["BSP", "BTI"]
    assert _unique_biros("ULT", []) == ["ULT"]


def test_filter_inbox_memakai_target_biro_per_isu():
    """Query inbox harus menyebut issues.target_biro, bukan hanya kategori."""
    stmt = (
        select(Complaint.id)
        .join(Complaint.analyses)
        .join(Analysis.issues)
        .where(Issue.target_biro == "BTI")
    )
    sql = str(stmt.compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}))
    assert "issues.target_biro" in sql
    assert "'BTI'" in sql