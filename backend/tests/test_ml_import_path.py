"""Tes regresi E-01: root repo harus dapat diimpor dari konteks backend.

Latar belakang: backend dijalankan dengan `uvicorn app.main:app` dari direktori
`backend/` (docs/13). Tanpa bootstrap `sys.path` di `app/main.py`, paket `ml/`
(IndoBERT + baseline TF-IDF) tidak dapat diimpor, sehingga `analyzer.py` gagal
memuat model dan kegagalannya tertutup sebagai log DEBUG.

Tes di bawah menjalankan subprocess dengan cwd=backend untuk mereproduksi
kondisi produksi secara jujur (bukan kondisi pytest yang berjalan dari root).
"""
import subprocess
import sys
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

BACKEND_DIR = Path(__file__).resolve().parents[1]

_PROBE = (
    "import importlib.util, app.services.analyzer; "
    "print('ML_IMPORTABLE=' + str(importlib.util.find_spec('ml') is not None)); "
    "print('REPO_ROOT_ON_PATH=' + str(any(p.endswith('KARMA') for p in __import__('sys').path)))"
)


def test_backend_cwd_can_import_ml_package():
    """Dari cwd=backend, `import ml` harus berhasil (regresi E-01)."""
    result = subprocess.run(
        [sys.executable, "-c", _PROBE],
        cwd=str(BACKEND_DIR),
        capture_output=True,
        text=True,
        timeout=240,
    )
    assert result.returncode == 0, f"Subprocess gagal:\nSTDOUT:{result.stdout}\nSTDERR:{result.stderr}"
    assert "ML_IMPORTABLE=True" in result.stdout, (
        "Paket `ml` tidak dapat diimpor dari cwd backend — model IndoBERT/baseline akan "
        f"diam-diam tidak termuat.\nSTDOUT:{result.stdout}\nSTDERR:{result.stderr}"
    )


@pytest.mark.asyncio
async def test_health_reports_local_model_status():
    """`/api/health` harus melaporkan status model lokal tanpa memicu pemuatan."""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")

    assert response.status_code == 200
    data = response.json()
    assert "models" in data and data["models"] is not None
    assert data["models"]["ml_package_importable"] is True
    # Status pemuatan bersifat informatif: tidak boleh memaksa model dimuat saat health check.
    assert "indobert_loaded" in data["models"]
    assert "baseline_loaded" in data["models"]
