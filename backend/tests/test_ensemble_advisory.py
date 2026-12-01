"""Tes E-03: ensemble model lokal bersifat PENASIAT, bukan penimpa.

Konteks: pada 55 keluhan mahasiswa asli, model lokal menimpa 9 disposisi LLM yang
benar (akurasi 100% -> 83,6%). Default sekarang `ENSEMBLE_MODE=advisory`:
keputusan disposisi tetap milik LLM, ketidaksepakatan hanya dicatat pada
`ml_predictions` dan menandai `needs_human_review`.
"""
import json

import pytest

from app.core.config import settings
from app.schemas.analysis import (
    AnalysisResult,
    BiroEnum,
    CategoryEnum,
    EmotionEnum,
    EntitiesSchema,
    IssueItem,
    PriorityEnum,
)
from app.services import analyzer as analyzer_module
from app.services.analyzer import analyze_complaint
from app.services.llm_provider import LLMResponse

TEXT = "AC di ruang D-202 mati total sejak kemarin, kelas jadi panas dan tidak fokus"


def _llm_payload(biro: str, sensitive: bool = False, confidence: float = 0.92) -> str:
    category = CategoryEnum.KSJ if sensitive else {
        "BSP": CategoryEnum.FAS, "BAP": CategoryEnum.AKD, "BPM": CategoryEnum.DSN,
        "BTI": CategoryEnum.ADM, "BAK": CategoryEnum.KEU, "BIMA": CategoryEnum.KMH,
        "ULT": CategoryEnum.ADM, "PERPUS": CategoryEnum.ADM, "HUMAS": CategoryEnum.LNN,
        "BKP": CategoryEnum.LNN, "PPKS": CategoryEnum.KSJ, "LNN": CategoryEnum.LNN,
    }.get(biro, CategoryEnum.LNN)
    result = AnalysisResult(
        issues=[
            IssueItem(
                category=category,
                target_biro=BiroEnum(biro),
                core_subject="AC ruang D-202 mati total",
                detail="Pendingin ruangan tidak berfungsi sehingga kelas terganggu",
                entities=EntitiesSchema(),
                evidence_span="AC di ruang D-202 mati total",
                evidence_ok=True,
            )
        ],
        target_biro=BiroEnum(biro),
        core_subject="AC ruang D-202 mati total",
        emotion=EmotionEnum.KECEWA,
        sarcasm=False,
        priority=PriorityEnum.TINGGI if sensitive else PriorityEnum.SEDANG,
        priority_reason="Gangguan fasilitas ruang kuliah",
        sensitive=sensitive,
        summary="AC ruang D-202 mati total dan mengganggu perkuliahan.",
        missing_info=[],
        confidence=confidence,
        needs_human_review=sensitive,
        valid=True,
        error=None,
        raw_response="stub",
    )
    return json.dumps(result.model_dump(mode="json"), ensure_ascii=False)


class StubProvider:
    def __init__(self, payload: str):
        self.payload = payload
        self.provider_name = "stub"
        self.model_name = "stub"

    async def generate(self, **kwargs):
        return LLMResponse(content=self.payload, provider="stub", model_name="stub", latency_ms=1)


def _fake_local(biro: str, conf: float = 0.99, consensus: bool = True):
    def _inner(_text):
        return {
            "indobert": {"target_biro": biro, "confidence": conf},
            "baseline": {"target_biro": biro, "confidence": conf},
            "best_local_biro": biro,
            "best_local_conf": conf,
            "consensus": consensus,
            "source_method": "stub-local",
        }

    return _inner


@pytest.fixture(autouse=True)
def _default_mode(monkeypatch):
    monkeypatch.setattr(settings, "ENSEMBLE_MODE", "advisory")
    monkeypatch.setattr(settings, "ENSEMBLE_REVIEW_ON_DISAGREEMENT", True)


@pytest.mark.asyncio
async def test_advisory_mempertahankan_keputusan_llm(monkeypatch):
    monkeypatch.setattr(analyzer_module, "predict_local_models", _fake_local("BAK", 0.99))
    result = await analyze_complaint(
        TEXT, provider=StubProvider(_llm_payload("BSP")), use_cache=False
    )

    assert result.target_biro == BiroEnum.BSP, "Mode advisory tidak boleh mengubah disposisi LLM"
    assert result.needs_human_review is True, "Ketidaksepakatan wajib ditandai untuk tinjauan manusia"
    assert result.ml_predictions["mode"] == "advisory"
    assert result.ml_predictions["applied"] == "advisory"
    assert result.ml_predictions["agreement"] is False
    assert result.ml_predictions["llm_target_biro"] == "BSP"
    assert result.ml_predictions["best_local_biro"] == "BAK"


@pytest.mark.asyncio
async def test_advisory_tanpa_ketidaksepakatan_tidak_menambah_review(monkeypatch):
    monkeypatch.setattr(analyzer_module, "predict_local_models", _fake_local("BSP", 0.99))
    result = await analyze_complaint(
        TEXT, provider=StubProvider(_llm_payload("BSP")), use_cache=False
    )

    assert result.target_biro == BiroEnum.BSP
    assert result.needs_human_review is False
    assert result.ml_predictions["agreement"] is True


@pytest.mark.asyncio
async def test_mode_override_mengembalikan_perilaku_lama(monkeypatch):
    monkeypatch.setattr(settings, "ENSEMBLE_MODE", "override")
    monkeypatch.setattr(analyzer_module, "predict_local_models", _fake_local("BAK", 0.99))
    result = await analyze_complaint(
        TEXT, provider=StubProvider(_llm_payload("BSP")), use_cache=False
    )

    assert result.target_biro == BiroEnum.BAK, "Mode override harus menimpa seperti perilaku lama"
    assert result.ml_predictions["applied"] == "override"
    assert result.issues[0].target_biro == BiroEnum.BAK


@pytest.mark.asyncio
async def test_kasus_sensitif_tidak_pernah_ditimpa(monkeypatch):
    monkeypatch.setattr(settings, "ENSEMBLE_MODE", "override")
    monkeypatch.setattr(analyzer_module, "predict_local_models", _fake_local("BSP", 0.99))
    result = await analyze_complaint(
        TEXT, provider=StubProvider(_llm_payload("PPKS", sensitive=True)), use_cache=False
    )

    assert result.target_biro == BiroEnum.PPKS
    assert result.sensitive is True
    assert result.needs_human_review is True


@pytest.mark.asyncio
async def test_mode_tidak_dikenal_jatuh_ke_advisory(monkeypatch):
    monkeypatch.setattr(settings, "ENSEMBLE_MODE", "ngawur")
    monkeypatch.setattr(analyzer_module, "predict_local_models", _fake_local("BAK", 0.99))
    result = await analyze_complaint(
        TEXT, provider=StubProvider(_llm_payload("BSP")), use_cache=False
    )

    assert result.target_biro == BiroEnum.BSP
    assert result.ml_predictions["mode"] == "advisory"


@pytest.mark.asyncio
async def test_review_flag_bisa_dimatikan(monkeypatch):
    monkeypatch.setattr(settings, "ENSEMBLE_REVIEW_ON_DISAGREEMENT", False)
    monkeypatch.setattr(analyzer_module, "predict_local_models", _fake_local("BAK", 0.99))
    result = await analyze_complaint(
        TEXT, provider=StubProvider(_llm_payload("BSP")), use_cache=False
    )

    assert result.target_biro == BiroEnum.BSP
    assert result.needs_human_review is False, "Flag review harus mengikuti konfigurasi"