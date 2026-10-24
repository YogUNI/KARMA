"""
Unit test untuk API Benchmark Riset NLP Admin:
1. GET /api/admin/benchmark/summary
2. POST /api/admin/benchmark/simulate
"""

import pytest
from unittest.mock import MagicMock
from app.db.models import Admin
from app.api.admin_stats import get_benchmark_summary, simulate_benchmark, BenchmarkSimulateRequest


def test_get_benchmark_summary():
    """Memverifikasi endpoint summary benchmark mengembalikan data 3 metode dan 11 kelas."""
    mock_admin = Admin(id=1, email="admin@karma.ac.id", role="super_admin", biro="ALL")
    res = get_benchmark_summary(current_admin=mock_admin)
    
    assert "metadata" in res
    assert res["metadata"]["total_samples"] == 6682
    assert "methods" in res
    assert "method_a" in res["methods"]
    assert "method_b" in res["methods"]
    assert "method_c" in res["methods"]


def test_simulate_benchmark_live():
    """Memverifikasi endpoint simulasi perbandingan 3 metode pada teks slang mahasiswa."""
    mock_admin = Admin(id=1, email="admin@karma.ac.id", role="super_admin", biro="ALL")
    
    payload = BenchmarkSimulateRequest(text="ac ruangan kelas 402 bocor dan panas banget pengap tolong bsp")
    res = simulate_benchmark(payload=payload, current_admin=mock_admin)
    
    assert res["text"] == "ac ruangan kelas 402 bocor dan panas banget pengap tolong bsp"
    assert "method_a" in res
    assert "method_b" in res
    assert "method_c" in res
    
    # IndoBERT harus memprediksi BSP dengan confidence tinggi
    assert res["method_b"]["target_biro"] == "BSP"
    assert res["method_b"]["confidence_score"] >= 0.85
    assert len(res["method_b"]["top_biros"]) > 0


def test_simulate_benchmark_empty():
    """Memverifikasi validasi input kosong pada endpoint simulasi."""
    mock_admin = Admin(id=1, email="admin@karma.ac.id", role="super_admin", biro="ALL")
    payload = BenchmarkSimulateRequest(text="   ")
    res = simulate_benchmark(payload=payload, current_admin=mock_admin)
    assert "error" in res
