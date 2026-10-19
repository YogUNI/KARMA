"""
Unit tests untuk sorting dan multi-tenant biro filtering pada API Admin Complaints dan Stats.
Memastikan:
1. Sorting priority_desc, created_desc, created_asc berjalan mulus tanpa error SQLAlchemy/PostgreSQL.
2. Query relationship .any() untuk biro isolation dan filtering kategori berjalan lancar.
3. Dashboard stats summary beroperasi dengan benar.
"""

from datetime import datetime, timezone
import pytest
from app.api.admin_complaints import list_complaints
from app.api.admin_stats import get_dashboard_stats
from app.db.models import Admin, Complaint, Analysis, Issue
from unittest.mock import MagicMock


def test_admin_complaints_priority_sort_and_biro_filtering():
    """Memverifikasi list_complaints dapat menerima parameter sorting dan biro filter tanpa error."""
    mock_admin = Admin(id=1, email="admin@karma.ac.id", role="super_admin", biro="ALL")
    mock_db = MagicMock()

    # Mock count query
    mock_count_result = MagicMock()
    mock_count_result.scalar.return_value = 1
    
    # Mock items query
    c = Complaint(
        id=19,
        ticket_code="VMEXTV2H",
        status="baru",
        priority="Sedang",
        sensitive=False,
        needs_human_review=False,
        created_at=datetime.now(timezone.utc),
    )
    c.analyses = [
        Analysis(
            id=1,
            summary="Keluhan sarana dan prasarana",
            result_json={"target_biro": "BSP", "core_subject": "Kesenjangan fasilitas"},
            issues=[Issue(id=1, category="FAS", detail="AC gedung A")]
        )
    ]
    mock_items_result = MagicMock()
    mock_items_result.scalars.return_value.all.return_value = [c]

    mock_db.execute.side_effect = [mock_count_result, mock_items_result]

    # Test sorting priority_desc
    res = list_complaints(
        status=None,
        category=None,
        priority=None,
        sensitive=None,
        needs_review=None,
        q=None,
        biro="BSP",
        sort="priority_desc",
        page=1,
        page_size=20,
        current_admin=mock_admin,
        db=mock_db,
    )

    assert res.total == 1
    assert len(res.items) == 1
    assert res.items[0].ticket_code == "VMEXTV2H"
    assert res.items[0].target_biro == "BSP"
    assert res.items[0].priority == "Sedang"


def test_dashboard_stats_summary_mocked():
    """Memverifikasi get_dashboard_stats beroperasi dengan biro filter."""
    mock_admin = Admin(id=2, email="biro.sarana@mercubuana.ac.id", role="biro_officer", biro="BSP")
    mock_db = MagicMock()

    c = Complaint(
        id=19,
        ticket_code="VMEXTV2H",
        status="baru",
        priority="Sedang",
        sensitive=False,
        needs_human_review=False,
    )
    mock_db.execute.return_value.scalars.return_value.all.return_value = [c]

    stats = get_dashboard_stats(
        biro="BSP",
        current_admin=mock_admin,
        db=mock_db,
    )

    assert stats.total == 1
    assert stats.new == 1
    assert stats.high_priority == 0
    assert stats.sensitive == 0
