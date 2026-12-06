"""Tes E-16 (registri model): artefak terdaftar dengan hash & status jujur.

Mengunci:
1. `ml/registry.json` ada dan memuat artefak dengan sha256.
2. Model yang di-deploy tercatat `production`; model yang kalah di data manusia
   tercatat `rejected` — bukan diam-diam dipakai.
3. `--check` memverifikasi hash terhadap disk (deteksi bobot berubah).
4. Hash direktori tidak berubah karena urutan traversal (deterministik).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.register_models import REGISTRY, periksa, sha256_path  # noqa: E402

PYTHON = sys.executable


def test_registry_ada():
    assert REGISTRY.exists(), "ml/registry.json wajib ada (E-16)"


def test_semua_entri_punya_hash():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    assert data["_provenance"]["status"] == "VALID"
    assert data["model"], "Registri tidak boleh kosong"
    for e in data["model"]:
        assert set(e) >= {"id", "jalur", "status", "alasan_status", "metrik"}
        if e.get("sha256") is not None:
            assert len(e["sha256"]) == 64


def test_model_produksi_dan_rejected_tercatat_jujur():
    """Model yang kalah pada data manusia TIDAK boleh berstatus production."""
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    per_id = {e["id"]: e for e in data["model"]}

    assert per_id["indobert-best-model"]["status"] == "production"
    assert per_id["indobert-grouped-v1"]["status"] == "rejected", (
        "grouped_v1 kalah pada holdout manusia (64% vs 72%) -> wajib 'rejected'"
    )
    assert "64%" in per_id["indobert-grouped-v1"]["alasan_status"] or "0.64" in str(
        per_id["indobert-grouped-v1"]["metrik"]
    )


def test_hash_cocok_dengan_disk():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    masalah = periksa(data)
    assert not masalah, "Hash registri tidak cocok dengan disk: " + "; ".join(masalah)


def test_check_mode_lewat_subprocess():
    hasil = subprocess.run(
        [PYTHON, "ml/register_models.py", "--check"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert hasil.returncode == 0, hasil.stdout + hasil.stderr
    assert "terverifikasi" in hasil.stdout


def test_hash_deterministik():
    path = ROOT / "ml" / "baseline" / "saved_models"
    if not path.exists():
        return
    d1, n1 = sha256_path(path)
    d2, n2 = sha256_path(path)
    assert d1 == d2 and n1 == n2
