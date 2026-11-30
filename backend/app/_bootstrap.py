"""Bootstrap path repositori untuk paket `ml/` (E-01).

Latar belakang
--------------
Backend KARMA dijalankan dengan `uvicorn app.main:app` dari direktori `backend/`
(lihat docs/13_ENV_AND_SETUP.md). Pada konteks itu, root repositori TIDAK ada di
`sys.path`, sehingga `from ml.indobert.predict import ...` di
`app/services/analyzer.py` gagal dengan `No module named 'ml'`.
Akibatnya model IndoBERT & baseline TF-IDF tidak pernah termuat dan kegagalannya
tertutup sebagai log DEBUG — routing hanya memakai LLM atau leksikon heuristik.

Modul ini dipanggil saat `app.services.analyzer` diimpor, sehingga berlaku untuk
semua entrypoint (uvicorn, skrip CLI, worker, tes), bukan hanya `app.main`.

Aman dipanggil berulang (idempoten) dan tidak mengubah path yang sudah ada.
"""
import sys
from pathlib import Path

# backend/app/_bootstrap.py -> parents[0]=app, [1]=backend, [2]=root repo
REPO_ROOT = Path(__file__).resolve().parents[2]


def ensure_repo_root_on_path() -> Path:
    """Pastikan root repositori ada di `sys.path` (posisi pertama bila belum ada)."""
    if REPO_ROOT.is_dir() and str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    return REPO_ROOT


ensure_repo_root_on_path()
