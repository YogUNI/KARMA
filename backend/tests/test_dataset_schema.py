"""Tes skema kanonik E-13 (jsonschema).

Melengkapi `test_dataset_provenance.py` (yang memeriksa isi dataset nyata) dengan
pengujian *aturan skema* itu sendiri — supaya skema tidak bisa dilonggarkan
diam-diam dan label palsu tidak lolos.

Aturan yang dikunci:
1. Baris `template_generated` dengan `sarcasm` terisi DITOLAK (label ditebak).
2. Baris `template_generated` dengan `anotator_id` terisi DITOLAK.
3. Baris `source=real` WAJIB punya `anotator_id`.
4. `sensitive` harus boolean sejati, bukan string.
5. `kode_label` wajib `<BIRO>-<5 digit>`.
6. `target_biro` di luar 12 unit DITOLAK.
7. Berkas nyata di repo lolos validasi (sampel), dan `test_locked` tidak pernah dibaca.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from scripts.validate_dataset_schema import (  # noqa: E402
    CANONICAL_COLUMNS,
    bangun_skema,
    normalisasi,
    validasi_berkas,
)

jsonschema = pytest.importorskip("jsonschema", reason="jsonschema belum terpasang")


def _baris(**override):
    base = {
        "id": "BSP-00001",
        "text_raw": "AC di kelas D-202 mati total",
        "text_masked": "AC di kelas D-202 mati total",
        "target_biro": "BSP",
        "topic_category": "FAS",
        "core_subject": "AC mati di kelas",
        "entities_json": '{"biro": "BSP"}',
        "evidence_span": "AC mati",
        "priority": "Sedang",
        "emotion": "netral",
        "linguistic_style": "santun",
        "source": "template_generated",
        "sensitive": True,
        "sarcasm": None,
        "style_tags": "santun",
        "emotion_detail": "netral",
        "anotator_id": None,
        "kode_label": "BSP-00001",
    }
    base.update(override)
    return base


def _galat(**override):
    validator = jsonschema.Draft202012Validator(bangun_skema())
    return list(validator.iter_errors(_baris(**override)))


def test_baris_kanonik_valid():
    assert _galat() == []


def test_sarcasm_ditebak_pada_data_template_ditolak():
    """Menebak sarkasme = fabrikasi label. Harus ditolak."""
    galat = _galat(sarcasm=True)
    assert galat, "sarcasm terisi pada source non-real harus DITOLAK"


def test_anotator_pada_data_template_ditolak():
    galat = _galat(anotator_id="anotator-1")
    assert galat, "anotator_id terisi pada source non-real harus DITOLAK"


def test_source_real_wajib_punya_anotator():
    galat = _galat(source="real", anotator_id=None)
    assert galat, "source=real tanpa anotator_id harus DITOLAK"


def test_source_real_dengan_anotator_diterima():
    assert _galat(source="real", anotator_id="haikal") == []


def test_sensitive_harus_boolean_bukan_string():
    galat = _galat(sensitive="True")
    assert galat, "sensitive berupa string harus DITOLAK (filter DB jadi salah)"


def test_kode_label_format_salah_ditolak():
    assert _galat(kode_label="BSP1") != []
    assert _galat(kode_label="bsp-00001") != []
    assert _galat(kode_label="BSP-00001") == []


def test_target_biro_di_luar_daftar_ditolak():
    galat = _galat(target_biro="XXX")
    assert galat, "target_biro di luar 12 unit harus DITOLAK"


def test_priority_di_luar_enum_ditolak():
    assert _galat(priority="Urgent") != []


def test_text_kosong_ditolak():
    assert _galat(text_raw="") != []
    assert _galat(text_masked="") != []


def test_normalisasi_string_boolean():
    hasil = normalisasi(
        {"id": "x", "sensitive": "True", "sarcasm": "", "anotator_id": "nan", "style_tags": "nan"}
    )
    assert hasil["sensitive"] is True
    assert hasil["sarcasm"] is None
    assert hasil["anotator_id"] is None
    assert hasil["style_tags"] is None


def test_skema_tersimpan_di_repo():
    """Skema harus ikut repo agar pembaca dataset bisa memvalidasi sendiri."""
    path = ROOT / "data" / "schema" / "dataset_internal.schema.json"
    assert path.exists(), "data/schema/dataset_internal.schema.json wajib ada"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert set(CANONICAL_COLUMNS) <= set(data["required"])


def test_dataset_nyata_lolos_validasi_sampel():
    """Sampel 100 baris tiap berkas biro harus lolos skema apa adanya."""
    for path in sorted((ROOT / "data" / "biro").glob("*.csv")):
        laporan = validasi_berkas(path, batas=100)
        assert laporan["valid"], f"{path.name} tidak valid: {laporan['contoh_galat'][:2]}"


def test_test_locked_tidak_pernah_dibaca():
    """Validator tidak boleh menyentuh data uji terkunci (Aturan Wajib #1)."""
    sumber = (ROOT / "scripts" / "validate_dataset_schema.py").read_text(encoding="utf-8")
    # Nama folder boleh disebut di komentar sebagai penegasan, tetapi tidak boleh
    # dipakai membangun path yang dibaca.
    assert 'glob("test_locked' not in sumber
    assert '"test_locked" / ' not in sumber
