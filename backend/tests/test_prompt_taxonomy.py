"""Tes kontrak taksonomi prompt (E-02).

Mengunci 3 invariant yang sebelumnya rusak:
1. Skema JSON prompt hanya mengenal 7 biro + LNN -> ULT, PERPUS, BKP, HUMAS
   tidak mungkin dihasilkan LLM.
2. Few-shot hanya 7 contoh (1 per biro) dan tidak punya contoh disambiguasi.
3. Prompt mengizinkan `emotion: "takut"` yang tidak ada di EmotionEnum,
   sehingga keluaran LLM bisa gagal validasi Pydantic.
"""
import json
import re
from collections import Counter

import pytest

from app.schemas.analysis import EmotionEnum
from app.services.analyzer import PROMPT_DIR, build_analysis_prompt

OFFICIAL_BIROS = ["BSP", "BAP", "BPM", "BTI", "BAK", "BIMA", "ULT", "PERPUS", "HUMAS", "BKP", "PPKS"]

PROMPT_FILE = PROMPT_DIR / "analyze_v2.txt"
FEWSHOT_FILE = PROMPT_DIR / "fewshot_v2.json"
KNOWLEDGE_FILE = PROMPT_DIR / "knowledge" / "umb_biro_knowledge.json"


def _prompt_text() -> str:
    return PROMPT_FILE.read_text(encoding="utf-8")


def _fewshot() -> dict:
    return json.loads(FEWSHOT_FILE.read_text(encoding="utf-8"))


def test_skema_target_biro_mencakup_11_unit():
    enums = re.findall(r'"target_biro":\s*"([^"]+)"', _prompt_text())
    assert len(enums) >= 2, "Skema harus punya enum target_biro di level issue dan level hasil"
    for enum in enums:
        codes = enum.split("|")
        assert "LNN" in codes, f"LNN wajib ada sebagai fallback: {enum}"
        missing = [b for b in OFFICIAL_BIROS if b not in codes]
        assert not missing, f"Enum target_biro tidak memuat unit: {missing}"


def test_nilai_emotion_prompt_valid_dan_lengkap():
    match = re.search(r'"emotion":\s*"([^"]+)"', _prompt_text())
    assert match, "Enum emotion tidak ditemukan pada prompt"
    values = match.group(1).split("|")
    valid = {e.value for e in EmotionEnum}
    invalid = [v for v in values if v not in valid]
    assert not invalid, f"Prompt menawarkan nilai emotion di luar EmotionEnum: {invalid}"
    assert set(values) == valid, f"Enum emotion prompt tidak lengkap: {set(valid) - set(values)}"


def test_fewshot_minimal_dua_contoh_per_unit():
    data = _fewshot()
    examples = data.get("examples", [])
    counts = Counter(e["output"]["target_biro"] for e in examples)
    kurang = {b: counts.get(b, 0) for b in OFFICIAL_BIROS if counts.get(b, 0) < 2}
    assert not kurang, f"Few-shot kurang dari 2 contoh per unit: {kurang}"


def test_fewshot_evidence_span_valid_substring():
    for ex in _fewshot()["examples"]:
        for issue in ex["output"]["issues"]:
            span = issue["evidence_span"]
            assert span, f"evidence_span kosong pada contoh: {ex['input'][:40]}"
            assert span in ex["input"], (
                f"evidence_span bukan substring teks keluhan.\nspan: {span}\ninput: {ex['input']}"
            )


def test_fewshot_enum_emotion_valid():
    valid = {e.value for e in EmotionEnum}
    for ex in _fewshot()["examples"]:
        assert ex["output"]["emotion"] in valid, (
            f"Contoh few-shot memakai emotion tidak valid: {ex['output']['emotion']}"
        )


def test_katalog_pengetahuan_memuat_11_unit():
    catalog = json.loads(KNOWLEDGE_FILE.read_text(encoding="utf-8"))["bureaus"]
    missing = [b for b in OFFICIAL_BIROS if b not in catalog]
    assert not missing, f"Katalog biro knowledge tidak memuat: {missing}"


def test_prompt_ter_render_tanpa_placeholder():
    rendered = build_analysis_prompt("AC di ruang D-202 mati total", "v2", True)
    assert "{{" not in rendered and "}}" not in rendered, "Masih ada placeholder yang tidak terisi"
    for biro in OFFICIAL_BIROS:
        assert biro in rendered, f"Unit {biro} tidak muncul pada prompt ter-render"
    assert rendered.count("Contoh ") >= 22, "Few-shot ter-render kurang dari 22 contoh"


def test_aturan_disambiguasi_ada_di_prompt():
    text = _prompt_text()
    for frasa in ["ATURAN DISAMBIGUASI", "BTI", "ULT", "BPM", "BKP"]:
        assert frasa in text, f"Bagian disambiguasi kehilangan penanda: {frasa}"
    assert "bukan BAP" in text, "Aturan 'dosen -> BPM, bukan BAP' hilang"


@pytest.mark.parametrize("biro", OFFICIAL_BIROS)
def test_setiap_unit_punya_kata_kunci_katalog(biro):
    catalog = json.loads(KNOWLEDGE_FILE.read_text(encoding="utf-8"))["bureaus"]
    entry = catalog[biro]
    assert entry.get("keywords"), f"Unit {biro} belum punya kata kunci"
    assert entry.get("responsibilities"), f"Unit {biro} belum punya daftar tanggung jawab"