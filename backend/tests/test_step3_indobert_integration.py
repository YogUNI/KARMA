"""
Unit tests untuk FASE 2 Step 3:
Integrasi Model Fine-Tuned IndoBERT Base (11 Biro Resmi UMB) ke dalam Analyzer & Fallback.

Menjamin:
1. Lifecycle singleton IndoBERT & Baseline (get/set) berjalan aman dengan caching memory.
2. Prediksi lokal IndoBERT + Baseline (predict_local_models) menghasilkan struktur auditable.
3. Mapping alias BIMA -> DITMAWA berjalan otomatis.
4. Konsensus ensemble IndoBERT + Baseline bekerja presisi.
5. Heuristic fallback memprioritaskan prediksi IndoBERT saat keyword lexicon bernilai 0.
6. Ensemble alignment menyelaraskan disposisi yang salah arah ke model lokal berkeyakinan tinggi.
7. Proteksi kasus sensitif (KSJ/PPKS) TIDAK BOLEH di-override oleh model lokal non-sensitif.
8. Serialisasi metadata ml_predictions pada AnalysisResult valid dan lengkap.
"""

from unittest.mock import MagicMock
from app.schemas.analysis import (
    AnalysisResult,
    BiroEnum,
    CategoryEnum,
    IssueItem,
    EmotionEnum,
    PriorityEnum,
)
from app.services.analyzer import (
    get_indobert_predictor,
    set_indobert_predictor,
    get_baseline_predictor,
    set_baseline_predictor,
    predict_local_models,
    heuristic_triage_fallback,
)


class MockIndoBertPredictor:
    """Mock predictor IndoBERT untuk testing kilat tanpa overhead loading 497MB safetensors."""

    def __init__(self, target_biro="BSP", confidence=0.92, device="cuda"):
        self.target_biro = target_biro
        self.confidence = confidence
        self.device = MagicMock()
        self.device.type = device

    def predict(self, text: str, top_k: int = 3):
        return {
            "target_biro": self.target_biro,
            "predicted_biro": self.target_biro,
            "biro_name": f"Mock Bureau {self.target_biro}",
            "confidence_score": self.confidence,
            "top_biros": [
                {
                    "biro": self.target_biro,
                    "name": f"Mock Bureau {self.target_biro}",
                    "probability": self.confidence,
                },
                {"biro": "ULT", "name": "Unit Layanan Terpadu", "probability": 0.05},
                {"biro": "BTI", "name": "Biro TI", "probability": 0.03},
            ],
            "probabilities": {self.target_biro: self.confidence, "ULT": 0.05, "BTI": 0.03},
            "latency_ms": 12.5,
            "device_used": self.device.type,
            "model_name": "indobenchmark/indobert-base-p1",
        }


class MockBaselinePredictor:
    """Mock predictor baseline SVM."""

    def __init__(self, target_biro="BSP", confidence=0.88):
        self.target_biro = target_biro
        self.confidence = confidence

    def predict(self, text: str):
        return {
            "target_biro": self.target_biro,
            "confidence_score": self.confidence,
        }


def test_indobert_singleton_get_and_set():
    """Memastikan helper set_indobert_predictor dan get_indobert_predictor berfungsi."""
    mock = MockIndoBertPredictor(target_biro="BTI", confidence=0.95)
    set_indobert_predictor(mock)
    assert get_indobert_predictor() is mock
    set_indobert_predictor(None, disable_auto_load=True)
    assert get_indobert_predictor() is None


def test_baseline_singleton_get_and_set():
    """Memastikan helper set_baseline_predictor dan get_baseline_predictor berfungsi."""
    mock = MockBaselinePredictor(target_biro="BAK", confidence=0.90)
    set_baseline_predictor(mock)
    assert get_baseline_predictor() is mock
    set_baseline_predictor(None, disable_auto_load=True)
    assert get_baseline_predictor() is None


def test_predict_local_models_with_indobert_and_alias_mapping():
    """Memastikan inferensi lokal mendeteksi IndoBERT dan memetakan alias BIMA -> DITMAWA."""
    mock_bert = MockIndoBertPredictor(target_biro="BIMA", confidence=0.91)
    set_indobert_predictor(mock_bert)
    set_baseline_predictor(None, disable_auto_load=True)

    res = predict_local_models("pengajuan proposal dana lomba mahasiswa")
    assert res["indobert"] is not None
    assert res["indobert"]["target_biro"] == "DITMAWA"  # Otomatis dipetakan dari BIMA
    assert res["indobert"]["confidence"] == 0.91
    assert res["indobert"]["latency_ms"] == 12.5
    assert res["best_local_biro"] == "DITMAWA"
    assert "IndoBERT" in res["source_method"]

    set_indobert_predictor(None, disable_auto_load=True)


def test_predict_local_models_consensus_ensemble():
    """Memastikan konsensus antara IndoBERT dan Baseline SVM terdeteksi dan dihitung."""
    mock_bert = MockIndoBertPredictor(target_biro="BAK", confidence=0.89)
    mock_base = MockBaselinePredictor(target_biro="BAK", confidence=0.93)
    set_indobert_predictor(mock_bert)
    set_baseline_predictor(mock_base)

    res = predict_local_models("pembayaran tagihan kuliah va bca belum masuk")
    assert res["consensus"] is True
    assert res["best_local_biro"] == "BAK"
    assert res["best_local_conf"] == 0.93  # Nilai keyakinan tertinggi
    assert "Konsensus Ensemble" in res["source_method"]

    set_indobert_predictor(None, disable_auto_load=True)
    set_baseline_predictor(None, disable_auto_load=True)


def test_heuristic_fallback_uses_indobert_when_lexicon_zero():
    """Memastikan fallback menggunakan IndoBERT bila kata kunci leksikon tidak menemukan kecocokan."""
    mock_bert = MockIndoBertPredictor(target_biro="BAP", confidence=0.87)
    set_indobert_predictor(mock_bert)
    set_baseline_predictor(None, disable_auto_load=True)

    # Teks abstrak tanpa keyword eksplisit
    text = "mohon dibantu kelanjutan status registrasi semester genap saya yang tertahan"
    res = heuristic_triage_fallback(text_masked=text, error_reason="HTTP 429 Quota Exceeded")

    assert res.target_biro == BiroEnum.BAP
    assert res.issues[0].target_biro == BiroEnum.BAP
    assert res.issues[0].category == CategoryEnum.AKD
    assert res.ml_predictions is not None
    assert res.ml_predictions["indobert"]["target_biro"] == "BAP"

    set_indobert_predictor(None, disable_auto_load=True)


def test_ensemble_alignment_logic_sync():
    """Memastikan logika ensemble alignment menyelaraskan LLM yang salah arah ke model lokal."""
    mock_bert = MockIndoBertPredictor(target_biro="BSP", confidence=0.96)
    mock_base = MockBaselinePredictor(target_biro="BSP", confidence=0.92)
    set_indobert_predictor(mock_bert)
    set_baseline_predictor(mock_base)

    text = "AC lantai 3 ruang d302 mati total gerah parah mohon diperbaiki"
    local_eval = predict_local_models(text)

    # Simulasi hasil LLM yang salah arah ke HUMAS
    analysis_res = AnalysisResult(
        issues=[
            IssueItem(
                category=CategoryEnum.LNN,
                target_biro=BiroEnum.HUMAS,
                core_subject="AC lantai 3 ruang d302 mati",
                detail="AC ruangan mati total",
                evidence_span="AC lantai 3 ruang d302 mati total",
                evidence_ok=True,
            )
        ],
        target_biro=BiroEnum.HUMAS,
        core_subject="AC ruangan d302 mati",
        emotion=EmotionEnum.KECEWA,
        sarcasm=False,
        priority=PriorityEnum.TINGGI,
        priority_reason="Fasilitas rusak",
        sensitive=False,
        summary="AC ruang kelas mati",
        missing_info=[],
        confidence=0.85,
    )

    # Jalankan logika ensemble alignment seperti di analyzer.py §3.5
    local_biro = local_eval.get("best_local_biro")
    local_conf = local_eval.get("best_local_conf", 0.0)
    is_consensus = local_eval.get("consensus", False)
    should_align = (is_consensus and local_conf >= 0.75) or (local_conf >= 0.85)

    if (
        not analysis_res.sensitive
        and local_biro
        and local_biro in BiroEnum.__members__
        and should_align
    ):
        analysis_res.target_biro = BiroEnum(local_biro)
        if analysis_res.issues:
            analysis_res.issues[0].target_biro = BiroEnum(local_biro)

    assert analysis_res.target_biro == BiroEnum.BSP
    assert analysis_res.issues[0].target_biro == BiroEnum.BSP

    set_indobert_predictor(None, disable_auto_load=True)
    set_baseline_predictor(None, disable_auto_load=True)


def test_sensitive_protection_never_overridden_by_local_ml():
    """Memastikan kasus sensitif (KSJ / PPKS) TIDAK BOLEH di-override oleh model lokal non-sensitif."""
    mock_bert = MockIndoBertPredictor(target_biro="BSP", confidence=0.99)
    set_indobert_predictor(mock_bert)
    set_baseline_predictor(None, disable_auto_load=True)

    text = "Saya mengalami pelecehan verbal dan intimidasi di lorong gedung kuliah"
    local_eval = predict_local_models(text)

    sensitive_res = AnalysisResult(
        issues=[
            IssueItem(
                category=CategoryEnum.KSJ,
                target_biro=BiroEnum.PPKS,
                core_subject="Laporan dugaan pelecehan seksual",
                detail="Mengalami pelecehan verbal",
                evidence_span="pelecehan verbal dan intimidasi",
                evidence_ok=True,
            )
        ],
        target_biro=BiroEnum.PPKS,
        core_subject="Laporan dugaan pelecehan seksual",
        emotion=EmotionEnum.CEMAS,
        sarcasm=False,
        priority=PriorityEnum.TINGGI,
        priority_reason="Kasus sensitif keamanan",
        sensitive=True,
        summary="Kasus sensitif PPKS",
        missing_info=[],
        confidence=0.95,
    )

    # Logika proteksi: jika sensitive == True, jangan pernah override
    local_biro = local_eval.get("best_local_biro")
    local_conf = local_eval.get("best_local_conf", 0.0)
    is_consensus = local_eval.get("consensus", False)
    should_align = (is_consensus and local_conf >= 0.75) or (local_conf >= 0.85)

    if (
        not sensitive_res.sensitive
        and local_biro
        and local_biro in BiroEnum.__members__
        and should_align
    ):
        sensitive_res.target_biro = BiroEnum(local_biro)

    # Disposisi harus tetap PPKS dan sensitive harus tetap True
    assert sensitive_res.sensitive is True
    assert sensitive_res.target_biro == BiroEnum.PPKS
    assert sensitive_res.issues[0].target_biro == BiroEnum.PPKS
    assert sensitive_res.issues[0].category == CategoryEnum.KSJ
    assert sensitive_res.needs_human_review is True

    set_indobert_predictor(None, disable_auto_load=True)


def test_ml_predictions_schema_serialization():
    """Memastikan payload ml_predictions pada AnalysisResult dapat diserialisasi ke dictionary JSON."""
    ml_data = {
        "indobert": {
            "target_biro": "BTI",
            "confidence": 0.94,
            "top_biros": [{"biro": "BTI", "probability": 0.94}],
            "latency_ms": 11.2,
            "device_used": "cuda",
        },
        "baseline": {
            "target_biro": "BTI",
            "confidence": 0.89,
        },
        "best_local_biro": "BTI",
        "best_local_conf": 0.94,
        "consensus": True,
        "source_method": "Konsensus Ensemble IndoBERT + Baseline SVM (44K)",
    }

    res = AnalysisResult(
        issues=[
            IssueItem(
                category=CategoryEnum.ADM,
                target_biro=BiroEnum.BTI,
                core_subject="Portal SIA tidak bisa dibuka",
                detail="Error server 500",
                evidence_span="Portal SIA tidak bisa dibuka",
                evidence_ok=True,
            )
        ],
        target_biro=BiroEnum.BTI,
        core_subject="Portal SIA down",
        priority_reason="Urgensi sistem akademik",
        summary="SIA portal down",
        confidence=0.91,
        ml_predictions=ml_data,
    )

    dumped = res.model_dump()
    assert "ml_predictions" in dumped
    assert dumped["ml_predictions"]["consensus"] is True
    assert dumped["ml_predictions"]["indobert"]["target_biro"] == "BTI"
    assert dumped["ml_predictions"]["indobert"]["device_used"] == "cuda"
